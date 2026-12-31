"""按已知台词区间测量。用 FFmpeg 处理本地音轨，不上传素材，不覆盖原件。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import argparse, json, re, statistics, subprocess, sys, tempfile, math, os
from pathlib import Path
TARGET=-9.4
TOL=0.8
PEAK=-1.0
def run(args):
    c=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-nostats','-xerror',*map(str,args)],capture_output=True)
    msg=c.stderr.decode('utf8','replace')
    if c.returncode:raise ValueError(msg[-720:])
    return msg
def seconds(t):
    h,m,s=t.replace(',','.').split(':')
    return int(h)*3600+int(m)*60+float(s)
def ranges(value=None):
    if value is None:return []
    if isinstance(value,(str,Path)):
        p=Path(value)
        a=p.read_text('utf-8-sig')
        if p.suffix.lower() in ('.srt','.vtt'):
            ts=r'\d{1,2}:\d{2}:\d{2}[,.]\d+'
            value=[[seconds(x),seconds(y)] for x,y in re.findall(f'({ts})\\s*-->\\s*({ts})',a)]
            if not value:raise ValueError('字幕没有可解析时间。使用带小时的 SRT 时间。')
        else:value=json.loads(a)
    if not isinstance(value,list):raise ValueError('区间格式为 [[开始秒,结束秒],…]。')
    points=[]
    for item in value:
        if not isinstance(item,(list,tuple)) or len(item)!=2:raise ValueError('每个区间恰好两项。')
        l,h=map(float,item)
        if not (0<=l<h and math.isfinite(h)):raise ValueError('区间无效。')
        points.append((l,h))
    a=[]
    for l,h in sorted(points):
        if a and l<=a[-1][1]+.25:a[-1][1]=max(h,a[-1][1])
        else:a.append([l,h])
    return a
def parse(log,regions=None):
    v=[(round(float(a),1),float(b),float(c)) for a,b,c in re.findall(r'\bt:\s*([\d.]+).*?\bM:\s*(-?[\d.]+|-?inf|-?nan)\s+S:\s*(-?[\d.]+|-?inf|-?nan)\s+I:',log,re.I)]
    if not v:raise ValueError('缺少可测音轨或时长过短。')
    summ=log.rsplit('Summary:',1)[-1]
    def metric(name):
        k=re.search(name+r':\s*([-.\d]+)\s+',summ)
        if not k:raise ValueError('音轨无声或无法测量 '+name)
        return float(k[1])
    rr=ranges(regions)
    if rr and rr[-1][1]>v[-1][0]+.26:raise ValueError('台词区间越过实际音轨末端，请核对时间基。')
    def collect(n,m):
        if not rr:return [p[m] for p in v if p[0]>=n and -55<p[m]<20]
        return [p[m] for p in v if -55<p[m]<20 and any(l+n-1e-5<=p[0]<=h+1e-5 for l,h in rr)]
    arr=collect(3,2)
    standard=bool(arr)
    if not arr:arr=collect(.4,1)
    if not arr:raise ValueError('指定范围没有可测的有效声音。')
    q=statistics.quantiles(arr,n=4,method='inclusive') if len(arr)>1 else arr*3
    summary={'范围':'已标口播段' if rr else '全轨有效声','指标':'S 3s' if standard else 'M 400ms 仅供短句参考',
      '中位LUFS':round(statistics.median(arr),2),'中间一半LUFS':[round(q[0],2),round(q[2],2)],'窗口数':len(arr),
      '整轨I':metric('I'),'整轨LRA':metric('LRA'),'整轨dBTP':metric('Peak'),'计量末秒':v[-1][0]}
    return summary
def measure(src,regions=None):
    return parse(run(['-i',src,'-map','0:a:0','-vn','-af','ebur128=peak=true:dualmono=true','-f','null','-']),regions)
def verify(report,target=TARGET):
    notes=[]
    if report['整轨dBTP']>PEAK:notes.append('真峰值过高，给有损编码预留更多余量后重测。')
    if report['指标']!='S 3s':notes.append('连续台词不足三秒，改听短句，不能按三秒目标签收。')
    elif abs(report['中位LUFS']-target)>TOL:notes.append('与口播参考相差超过 %.1f LU，核对轻声句和总线。'%TOL)
    return notes
def stereo(path):
    x=subprocess.run(['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=channels','-of','csv=p=0',str(path)],capture_output=True,check=True)
    n=int(x.stdout.strip())
    if n not in (1,2):raise ValueError('请先提供单声道或立体声分轨。')
    return ('pan=stereo|c0=c0|c1=c0,' if n==1 else '')+'aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,asetpts=PTS-STARTPTS'
def limiter(ceil):
    return ('aresample=192000,alimiter=limit=%.8f:attack=4:release=70:level=0:latency=1,aresample=48000'%(10**(ceil/20)))
def safeout(dst,suffixes):
    if dst.exists():raise ValueError('保留已有文件，换一个新输出路径。')
    if dst.suffix.lower() not in suffixes:raise ValueError('允许输出格式 '+','.join(suffixes))
    dst.parent.mkdir(parents=True,exist_ok=True)
def transfer(src,dst):
    import shutil
    with src.open('rb') as i,dst.open('xb') as o:shutil.copyfileobj(i,o)
def prepare(src,dst,regions=None,target=TARGET):
    safeout(dst,['.wav'])
    info=measure(src,regions);v=info['中位LUFS']
    if abs(target-v)>35:raise ValueError('电平异常，先确认麦克风、底噪和切点。')
    g=-13-v;post=target+13
    path=stereo(src)
    chain=path+f',volume={g:.5f}dB,acompressor=threshold=0.183:ratio=1.65:attack=8:release=105:knee=2.1:detection=rms:makeup=1'
    with tempfile.TemporaryDirectory(dir=dst.parent,prefix='口播-') as td:
        tmp=Path(td)/'试算.wav'
        for i in range(5):
            run(['-y','-loglevel','error','-i',src,'-map','0:a:0','-vn','-af',chain+f',volume={post:.5f}dB,'+limiter(-2.15),'-c:a','pcm_s24le',tmp])
            met=measure(tmp,regions)
            off=target-met['中位LUFS']
            if abs(off)<.13:break
            if i==4 or post+off>10:break
            post+=off
        transfer(tmp,dst)
    return {'原分轨':info,'处理后':met,'预增益dB':round(g,2),'后增益dB':round(post,2),'目标LUFS':target,'复听':verify(met,target)}
def combine(voice,dst,fx=None,music=None,fxgain=6,cap=-2.2,regions=None,target=TARGET):
    safeout(dst,['.wav','.m4a'])
    if not -9<=cap<=-1.2 or abs(fxgain)>15:raise ValueError('请检查总线峰值或音效增益。')
    args=['-loglevel','error','-i',voice];graph=['[0:a]'+stereo(voice)+'[v0]'];entries=['[v0]']
    for p,g,th,ratio,att,rel in [(fx,fxgain,.128,1.7,8,120),(music,0,.054,3,18,290)]:
        if not p:continue
        i=len(entries);args.extend(['-i',p])
        graph+=['[%s:a]%s,volume=%.4fdB[a%s]'%(i,stereo(p),g,i),
            '[a%d][side%d]sidechaincompress=threshold=%.4f:ratio=%.2f:attack=%d:release=%d:makeup=1[duck%d]'%(i,i,th,ratio,att,rel,i)]
        entries.append('[duck%d]'%i)
    if len(entries)>1:
        graph[0]=graph[0][:-4]+',asplit='+str(len(entries))+'[v0]'+''.join('[side%d]'%n for n in range(1,len(entries)))
        graph+=[''.join(entries)+'amix=inputs=%d:normalize=0:duration=first:dropout_transition=0,'%len(entries)+limiter(cap)+'[mix]']
    else:graph.append('[v0]'+limiter(cap)+'[mix]')
    enc=['-c:a','pcm_s24le'] if dst.suffix.lower()=='.wav' else ['-c:a','aac','-b:a','256k']
    with tempfile.TemporaryDirectory(dir=dst.parent,prefix='混音-') as td:
        tmp=Path(td)/('混音'+dst.suffix)
        run(['-n',*args,'-filter_complex',';'.join(graph),'-map','[mix]',*enc,tmp])
        met=measure(tmp,regions)
        transfer(tmp,dst)
    return {'合成后':met,'目标LUFS':target,'复听':verify(met,target)}
def review_media(file,intervals,enabled):
    if enabled is False:return {'口播':'本片无口播'},['核对确实无口播，按本期实际声音审听。']
    if not intervals:
        return {'口播':'未提供分段'},['用最终台词的起止秒或 SRT 标明口播区间。片尾音乐与无声段不参与人声比较，未标不得称已测口播。']
    data=measure(file,intervals)
    alerts=verify(data)
    return {'口播区间':ranges(intervals),'成片混音':data,'目标LUFS':TARGET,'留意':alerts},alerts+['同一播放音量比第 1、2、3、7 条与本片，听轻声尾音和密集处。配乐也会抬高混音读数，须单听人声。']
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mode',choices=['measure','check','prepare','mix']);ap.add_argument('src',type=Path)
    ap.add_argument('--out',type=Path);ap.add_argument('--windows',type=Path,help='JSON 秒段或中文 SRT')
    ap.add_argument('--target',type=float,default=TARGET);ap.add_argument('--fx',type=Path);ap.add_argument('--music',type=Path)
    ap.add_argument('--fx-gain',type=float,default=6,help='未处理轨默认 +6，已处理传 0');ap.add_argument('--ceiling',type=float,default=-2.2)
    ap.add_argument('--report',type=Path)
    a=ap.parse_args();r=ranges(a.windows)
    if not -24<=a.target<=-8:ap.error('目标范围 −24 到 −8 LUFS。')
    if a.mode in ('mix','prepare') and not a.out:ap.error('缺 --out')
    if a.mode=='check' and not r:ap.error('成片须用 --windows 标出台词，不能用整片响度替代。')
    if a.report:
        safeout(a.report,['.json'])
        if a.out and a.out.resolve()==a.report.resolve():ap.error('报告路径与音频路径重复。')
    if a.mode=='prepare':res=prepare(a.src,a.out,r,a.target)
    elif a.mode=='mix':res=combine(a.src,a.out,a.fx,a.music,a.fx_gain,a.ceiling,r,a.target)
    else:
        m=measure(a.src,r);res={'实测':m}
        if a.mode=='check':res.update({'目标LUFS':a.target,'复听':verify(m,a.target)})
    data=json.dumps(res,ensure_ascii=False,indent=2)
    if a.report:
        with a.report.open('x',encoding='utf8') as f:f.write(data+'\n')
    print(data)
    return 2 if a.mode=='check' and res.get('复听') else 0
if __name__=='__main__':
    try:sys.exit(main())
    except (ValueError,OSError,subprocess.CalledProcessError) as e:sys.exit(str(e))
