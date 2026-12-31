"""按原片内容检索手工动效观察，未双审的条目只显示进度。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
from pathlib import Path
import json,re,hashlib,html,os,sys,subprocess,uuid
from collections import Counter
import refbank as r
FIELDS=('名称','动画','转场','风格','改造')
def folder(k):
    r.check(re.fullmatch('[a-f0-9]{64}',k),'无效标识')
    return r.BASE/'motion'/k
def lookup(k):
    p=folder(k)/'motion.json'
    if not p.is_file():return {}
    d=r.read(p)
    ts=d['时刻']
    r.check(d['来源']==k and all(isinstance(d[t],str) and d[t].strip() for t in FIELDS)
        and len(ts)==10 and ts[0]>=0 and all(x<y for x,y in zip(ts,ts[1:])),'动效笔记不完整')
    img=p.parent/d['图']
    r.check(img.resolve().parent==p.parent.resolve() and r.sha(img)==d['图摘要'],'动作拆解图已改变')
    return {**d,'图':str(img)}
def compact(d):
    return {k:d[k] for k in FIELDS}|({'使用限制':d['使用限制']} if d.get('使用限制') else {})|{'用途':d.get('用途',[]),'秒':[d['时刻'][0],d['时刻'][-1]]} if d else {}
def gallery(idx):
    out=r.BASE/'动画与转场.html'
    data=[]; pending=[]
    for name,row in idx['已学'].items():
        k=row['学习引用']
        if name in idx.get('待补动效',{}):
            pending.append(name+' · '+idx['待补动效'][name])
            continue
        d=lookup(k)
        if not d:
            pending.append(name+' · 待补动作拆解')
            continue
        data.append(dict(compact(d),避免=row['避免'],原片=(r.av.LIB/name).as_uri(),路径=name,图=Path(d['图']).as_uri(),编号=k[:12],标题=row['片名']))
    for name,row in idx['待办'].items():
        pending.append(name+' · '+('已拆动作，待双审' if (folder(row['来源'])/'motion.json').exists() else '待核'))
    page=(Path(__file__).with_name('motion.html')).read_text('utf8')
    content=json.dumps(dict(items=data,todo=pending,time=idx['核查']),ensure_ascii=False).replace('<',r'\u003c')
    tmp=out.with_name(uuid.uuid4().hex+'.tmp')
    tmp.write_text(page.replace('__DATA__',content),'utf8')
    tmp.replace(out)
    print('动画与转场',len(data),'条可用，待补',len(pending),out)
def make(src,k,start,step):
    import av
    from PIL import Image,ImageDraw
    r.check(r.sha(src)==k and start>=0 and step>0,'原片或时间有误')
    target=folder(k)
    target.mkdir(parents=True,exist_ok=True)
    with av.open(str(src)) as c:
        s=c.streams.video[0]
        c.seek(int(start/s.time_base),stream=s,backward=True)
        times=[]
        for f in c.decode(s):
            if f.time+1e-6<start+step*len(times):continue
            w=180; h=round(w*f.height/f.width)
            if not times:
                sheet=Image.new('RGB',(w*10,h+20),'#111821')
                draw=ImageDraw.Draw(sheet)
            x=w*len(times)
            sheet.paste(f.reformat(width=w,height=h,format='rgb24').to_image(),(x,0))
            draw.text((x+3,h),f'{f.time:.3f}',fill='white')
            times.append(round(f.time,6))
            if len(times)==10:break
        r.check(len(times)==10,'时间太靠后，前移或缩短步长')
        tag=uuid.uuid4().hex[:12]
        sheet.save(target/(tag+'.jpg'),quality=94)
        r.put(target/(tag+'.json'),times)
        print(target/(tag+'.jpg'))
def mark(k,tag,n,a,b,c,d,*tags):
    r.check(re.fullmatch('[a-f0-9]{12}',tag) and all(z.strip() for z in [n,a,b,c,d]),'需要图编号和五项观察')
    f=folder(k)
    img=f/(tag+'.jpg')
    doc=dict(来源=k,名称=n,用途=list(dict.fromkeys(z.strip() for z in tags if z.strip())),时刻=r.read(f/(tag+'.json')),动画=a,转场=b,风格=c,改造=d,图=img.name,图摘要=r.sha(img))
    p=f/'motion.json'
    if p.exists():
        old=r.read(p)
        if old.get('使用限制'):doc['使用限制']=old['使用限制']
        r.put(f/(uuid.uuid4().hex+'.bak.json'),old)
    r.put(p,doc)
    print(compact(lookup(k)))
if __name__=='__main__':
    op,*args=sys.argv[1:]
    if op=='gallery':gallery(r.read(r.BASE/'参考索引.json'))
    elif op=='strip':
        name,start,step=args
        src=(r.av.LIB/name).resolve()
        r.check(src.is_relative_to(r.av.LIB.resolve()),'只用于桌面参考库')
        make(src,r.sha(src),float(start),float(step))
    elif op=='save':mark(*args)
    else:raise SystemExit('gallery | strip 相对片名 起秒 间隔 | save SHA 图编号 名称 动画 转场 风格 改造 [用途 ...]')
