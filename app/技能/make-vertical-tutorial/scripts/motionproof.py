"""把实际渲染代码导出的曲线和视频、源文件绑定，标注速度变化供人工核实。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import argparse,math,statistics,json,hashlib,subprocess,sys
from fractions import Fraction
from pathlib import Path
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def need(ok,msg):
    if not ok: raise ValueError(msg)
def read(p):return json.loads(p.read_text("utf-8-sig"))
def probe(p):
    r=subprocess.run(["ffprobe","-v","error","-protocol_whitelist","file,pipe","-select_streams","v:0","-show_entries","stream=nb_frames,avg_frame_rate,width,height,duration","-of","json",str(p)],check=True,capture_output=True)
    s=json.loads(r.stdout)['streams'][0]
    fps=float(Fraction(s['avg_frame_rate']))
    n=int(s['nb_frames']) if str(s.get('nb_frames','')).isdigit() else round(fps*float(s['duration']))
    return fps,n
def metrics(row,fps,n):
    a,b,p=row['start'],row['end'],row['points']
    need(type(a)==type(b)==int and 0<=a<b<n and b-a>=2 and len(p)==b-a+1,'轨迹缺帧或越界，按零起始闭区间导出')
    need(isinstance(row.get('name'),str) and row['name'].strip() and isinstance(row.get('why'),str) and row['why'].strip(),'要标明对象及镜头意图')
    need(all(isinstance(point,list) and 1<=len(point)==len(p[0])<=4 and all(type(v) in (float,int) and math.isfinite(v) for v in point) for point in p),'逐帧数值维度不一致或非有限')
    s=[math.dist(x,y)*fps for x,y in zip(p,p[1:])]
    need(all(math.isfinite(x) for x in s),'非有限速度')
    peak=max(s);avg=statistics.mean(s)
    need(peak>1e-10,'轨迹没有运动')
    i=s.index(peak)
    accel=max(abs(v-w) for v,w in zip(s,s[1:]))
    length=sum(s)/fps
    notes=[]
    if min(s)>=.98*peak:notes.append('近乎匀速，核实是否有意保持匀速')
    if max(s[0],s[-1])>.72*peak:notes.append('段边速度仍高，核接手方向或遮挡')
    if accel/peak>.48:notes.append('速度突变，逐帧检查碰撞或跳点')
    if peak>avg*7:notes.append('变化集中，核查停滞与跳变')
    return dict(对象=row["name"],意图=row["why"],区间=[a,b],单位=row.get('unit','源参数')+'/秒',首速=s[0],峰速=peak,峰帧=a+i+1,峰秒=round((a+i+1)/fps,4),尾速=s[-1],峰均比=round(peak/avg,4),路程=length,端点距离=math.dist(p[0],p[-1]),复看=notes)
def calculate(clip,trace):
    x=read(trace)
    fps,n=probe(clip)
    need(abs(fps-x['fps'])<.001 and n==x["frames"],"曲线与本版视频帧数或帧率不一致")
    bind={}
    for tool in ('Remotion','HyperFrames'):
        paths=x['source'][tool]
        need(isinstance(paths,list) and len(paths)>0,tool+' 缺实际工程文件')
        for filename in paths:
            f=(trace.parent/filename).resolve()
            need(f.is_file() and f.stat().st_size>0 and f.suffix.lower() in ('.mjs','.js','.jsx','.ts','.tsx','.html','.htm','.css','.vue','.json','.glsl','.cjs','.svelte'),tool+' 来源无效')
            bind.setdefault(tool,{})[str(f)]=sha(f)
    tracks=[metrics(r,fps,n) for r in x["tracks"]]
    need(tracks and any(t['峰均比']>1.015 for t in tracks),'全部轨迹等速或无有效轨迹，导出实际变速、动量交接或关键属性曲线')
    return {'版本':1,'视频':str(clip),'视频SHA256':sha(clip),'轨迹':str(trace),'轨迹SHA256':sha(trace),'源文件':bind,'帧率':fps,'帧数':n,'轨道':tracks}
def distance_profile(track,slices=40):
    """用分段位移占全部路程的比例比较快慢。适用于变时长、反向与变尺寸。"""
    pts=track['points']
    steps=[math.dist(a,b) for a,b in zip(pts,pts[1:])]
    if len(steps)<8:return None
    length=sum(steps)
    if not length or not math.isfinite(length):return None
    total=[0.]
    for s in steps:total.append(total[-1]+s/length)
    def interp(k):
        i,rem=divmod(k*len(steps),slices)
        return total[i]+(steps[i]/length)*(rem/slices) if rem else total[i]
    samples=[interp(k) for k in range(slices+1)]
    return [b-a for a,b in zip(samples,samples[1:])]

def repetition(tracks):
    """只标记不同时间发生的相似动作。相同形状可能有必要，须回看实际画面。"""
    blocks=[]
    for row in sorted(tracks,key=lambda x:x['start']):
        profile=distance_profile(row)
        if not profile:continue
        for base,cluster in blocks:
            # 总变差小于4%，仅为定位回查的经验阈值。
            if sum(abs(i-j) for i,j in zip(profile,base))<=.08:
                if row['start']>=cluster[-1]['end']:cluster.append(row)
                break
        else:blocks.append((profile,[row]))
    items=[]
    for _,cluster in blocks:
        if len(cluster)<2:continue
        def location(row):return '%s F%d–%d'%(row['name'],row['start'],row['end'])
        for start in range(1,len(cluster),5):
            targets=[cluster[0],*cluster[start:start+5]]
            items.append('动作快慢接近 · '+'、'.join(location(row) for row in targets)+'。静音遮字连看，是否换内容又重复弹出？写明保留理由或修正同类镜头。')
    return items

def evidence(d,stage,clip):
    report=d/('动效-'+stage+'.json')
    need(report.is_file(),'缺少本版动效实测，请按 references/动效实作.md 运行 motionproof.py')
    content=read(report)
    try:current=calculate(clip,Path(content['轨迹']))
    except (KeyError,IndexError,TypeError,ZeroDivisionError,OverflowError,subprocess.SubprocessError) as err:
        raise ValueError('动效记录格式错误或视频读取失败，核输入后重新导出。') from err
    need(current==content,'动效证据与当前工程、轨迹或送审片不一致，先复核再生成')
    items=[f"{r['对象']} · {r['区间']} 峰值{r['峰秒']}秒 · {w}" for r in content['轨道'] for w in r['复看']]
    items.extend(repetition(read(Path(content['轨迹']))['tracks']))
    items.append('查工程实际调用及渲染结果。按峰帧回看起步、刹车、前后镜的接手，留意焦点和遮挡。')
    return dict(文件=str(report),摘要=sha(report),轨道数=len(content['轨道'])),items
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('clip',type=Path);p.add_argument('trace',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args()
    try:
        need(a.out.suffix=='.json' and a.out.resolve() not in (a.trace.resolve(),a.clip.resolve()),'输出须为独立 JSON')
        data=calculate(a.clip.resolve(),a.trace.resolve())
        for t in data['轨道']:print(t['对象'],t['区间'],'峰帧',t['峰帧'],'峰秒',t['峰秒'],'峰均比',t['峰均比'],*t['复看'])
        for hint in repetition(read(a.trace)['tracks']):print(hint)
        a.out.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False),'utf8')
        print('仅检查轨迹及文件一致性，曲线是否真正作用于该画面仍须开工程、对照视频核实。')
    except (KeyError,IndexError,TypeError,ValueError,OSError,subprocess.SubprocessError) as e:sys.exit('未通过动效实测。'+str(e))
