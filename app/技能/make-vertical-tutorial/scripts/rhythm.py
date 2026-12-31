"""只读分析粗剪或逐镜预览。圈出构图和动作可疑复用的区段，结论由剪辑者对照内容复查。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import sys, re, subprocess, json, argparse
from pathlib import Path
import cv2 as cv
import numpy as np
import supervision as review

cv.setNumThreads(1)
W,H,RATE=144,192,8


def norm(v):
    x=np.asarray(v,np.float32).ravel()
    return x/max(float(np.linalg.norm(x)),1e-6)


def layout(frame):
    x=cv.cvtColor(frame,cv.COLOR_BGR2GRAY).astype(np.float32)
    blur=cv.GaussianBlur(x,(5,5),.7)
    edge=cv.magnitude(cv.Sobel(blur,-1,1,0),cv.Sobel(blur,-1,0,1))
    def reduce(y):
        return norm(cv.resize(y,(18,24),interpolation=cv.INTER_AREA))
    return np.concatenate([reduce(x-x.mean())*np.sqrt(.50), reduce(edge)*np.sqrt(.30),
                           reduce(abs(x-np.median(x)))*np.sqrt(.20)])


def movement(clip):
    # 比较相对时间、变化区域和运动方向。无明显动作就不判重复动作。
    if len(clip)<4:
        return None
    g=[cv.cvtColor(x,cv.COLOR_BGR2GRAY) for x in clip]
    change,orientation=[],[]
    for a,b in zip(g,g[1:]):
        delta=np.maximum(cv.absdiff(a,b).astype(np.float32)-7,0)
        change.append(cv.resize(delta,(6,8),interpolation=cv.INTER_AREA))
        flow=cv.calcOpticalFlowFarneback(a,b,None,.5,3,15,3,5,1.2,0)
        ang=(np.arctan2(flow[...,1],flow[...,0])/(np.pi*2))%1
        mag=np.minimum(np.linalg.norm(flow,axis=2),18)
        # 对微小噪声和切镜保持保守，极少运动的画面只查构图。
        weight=np.maximum(mag-.35,0)*np.minimum(delta/16,1)
        hist=np.histogram(ang,bins=8,range=(0,1),weights=weight)[0]
        orientation.append(hist)
    if np.mean(change)<.55 or np.mean(orientation)<1:
        return None
    # 不同长度的镜头先归一化相对时间，短镜头与长镜头得到同长的描述向量。
    def temporal(values):
        a=np.asarray(values,np.float32).reshape(len(values),-1)
        return norm(cv.resize(a,(a.shape[1],9),interpolation=cv.INTER_LINEAR))
    return np.concatenate([temporal(change)*np.sqrt(.55),temporal(orientation)*np.sqrt(.45)])


def thumbnails(root,glob,first):
    def order(p):
        return [float(k) for k in re.findall(r"\d+(?:\.\d+)?",p.stem)]
    files=sorted((p for p in root.glob(glob) if p.is_file() and p.suffix.lower() in
                 {".png",".jpg",".jpeg",".webp",".bmp"}),key=lambda p:(order(p),p.name))
    used=set()
    for p in files:
        nums=order(p)
        if first and nums:
            if nums[0] in used:
                continue
            used.add(nums[0])
        im=cv.imdecode(np.fromfile(str(p),np.uint8),cv.IMREAD_COLOR)
        if im is None:
            raise ValueError("无法解码预览 "+p.name)
        yield p.name,cv.resize(im,(W,H),interpolation=cv.INTER_AREA),None


def samples(film):
    if not film.is_file():
        raise ValueError("未找到视频 "+str(film))
    cmd=["ffmpeg","-hide_banner","-loglevel","error","-nostdin","-i",str(film.resolve()),
         "-map","0:v:0","-vf",f"fps={RATE},scale={W}:{H}:flags=area","-an","-pix_fmt","bgr24","-f","rawvideo","-"]
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as p:
        while True:
            b=p.stdout.read(W*H*3)
            if not b:
                break
            if len(b)!=W*H*3:
                raise ValueError("解码未完成")
            yield np.frombuffer(b,np.uint8).reshape(H,W,3)
        if p.wait():
            raise ValueError("视频解码失败，请检查粗剪文件。")


def sequences(film,notes,windows=None):
    if notes:
        data=json.loads(notes.read_text(encoding="utf-8-sig"))
        shots=data["镜头"] if isinstance(data,dict) else data
        cuts=[(float(x["起秒"]),float(x["止秒"])) for x in shots]
        if not cuts:
            raise ValueError("请先提供镜头表。")
        review.timeline(shots)
    else:
        cuts=None
    # 按镜头逐段取样，临时内存不随全片原始像素数增长。
    def block(clip,a,b):
        idx=np.linspace(0,len(clip)-1,min(10,len(clip))).round().astype(int)
        return f"{a:.2f}–{b:.2f}s",clip[len(clip)//2],movement([clip[i] for i in idx])
    i,n,clip=0,0,[]
    fragment=[]
    a,b=cuts[0] if cuts else (0,2)
    for frame in samples(film):
        t=(n+.5)/RATE
        n+=1
        if windows is not None:
            fragment.append(frame)
            if len(fragment)==2*RATE:
                windows.append(block(fragment,n/RATE-2,n/RATE))
                fragment=[]
        if cuts and i>=len(cuts):
            continue
        while t>=b:
            if clip:
                yield block(clip,a,b)
            else:
                yield f"{a:.3f}–{b:.3f}s",None,None
            i+=1
            clip=[]
            if cuts and i>=len(cuts):
                break
            a,b=cuts[i] if cuts else (b,b+2)
        if a<=t<b:
            clip.append(frame)
    if fragment:
        windows.append(block(fragment,(n-len(fragment))/RATE,n/RATE))
    if clip:
        yield block(clip,a,min(b,n/RATE))
        i+=1
    if cuts and i<len(cuts):
        for start,end in cuts[i:]:
            yield f"{start:.3f}–{end:.3f}s",None,None
    if cuts and abs(n/RATE-cuts[-1][1])>1/RATE:
        raise ValueError("粗剪时长和镜头表不一致，请更新实际时间码后重跑。")


def detect(values,limit):
    valid=[v for v in values if v is not None]
    if not valid:
        return None
    matrix=np.stack([x if x is not None else np.zeros_like(valid[0]) for x in values])
    sim=matrix@matrix.T
    near,groups,periods=[],[],[]
    for i in range(len(sim)-1):
        if sim[i,i+1]>=limit:
            near.append([i+1,i+2])
    for a,b in near:
        if groups and groups[-1][-1]==a:
            groups[-1].append(b)
        else:
            groups.append([a,b])
    for p in (2,3,4):
        for start in range(len(sim)-p*2+1):
            if start and sim[start-1,start-1+p]>=limit:
                continue
            if all(sim[k,k+p]>=limit for k in range(start,start+p)) and any(
                    sim[k,k+1]<limit for k in range(start,start+p-1)):
                periods.append([start+1,start+p*2,p])
    # 记录所有达到阈值的重复组，不只选择最常见的布局。
    groups_all=[]
    assigned=set()
    for pos in np.argsort(-(sim>=limit).sum(1),kind="stable"):
        if pos in assigned:
            continue
        members=np.flatnonzero(sim[pos]>=limit)
        if len(members)>=3:
            groups_all.append((members+1).tolist())
            assigned.update(members.tolist())
    center=int(np.argmax((sim>=limit).sum(1)))
    same=(np.flatnonzero(sim[center]>=limit)+1).tolist()
    return {"可比数量":len(valid),"相邻相似对数":len(near),"连续相似段":[[g[0],g[-1]] for g in groups if len(g)>=3],
            "可能循环_首末及周期":periods,"相似组":groups_all,"与同一示例相似的编号":same if len(same)>=3 else [],
            "示例编号":center+1 if len(same)>=3 else None}


def sheet(rows,out):
    for start in range(0,len(rows),24):
        page=rows[start:start+24]
        grid=np.full((((len(page)+5)//6)*(H+24),6*(W+5),3),242,np.uint8)
        for i,(name,im,_) in enumerate(page):
            x,y=(i%6)*(W+5),(i//6)*(H+24)
            if im is not None:
                grid[y:y+H,x:x+W]=im
            else:
                cv.putText(grid,"CHECK",(x+13,y+H//2),cv.FONT_HERSHEY_SIMPLEX,.55,(20,20,180),1,cv.LINE_AA)
            tag=f"{start+i+1:02}" + (("  "+name.split("–")[0]+"s") if "–" in name else "")
            cv.putText(grid,tag,(x+3,y+H+16),cv.FONT_HERSHEY_SIMPLEX,.40,(20,20,20),1,cv.LINE_AA)
        cv.imencode(".jpg",grid,[cv.IMWRITE_JPEG_QUALITY,89])[1].tofile(str(out/f"overview-{1+start//24:02}.jpg"))


def signals(rows,prefix,include_unseen=True):
    descriptions=[]
    values={"构图":detect([layout(x[1]) if x[1] is not None else None for x in rows],.82),
            "动作":detect([x[2] for x in rows],.84)}
    for name,m in values.items():
        if not m:
            continue
        for a,b in m["连续相似段"]:
            descriptions.append(f"{prefix}{name}连续重复候选 {a}–{b}")
        for a,b,p in m["可能循环_首末及周期"]:
            descriptions.append(f"{prefix}{name}循环候选 {a}–{b}，周期 {p}")
        for group in m["相似组"]:
            if group[-1]-group[0]+1!=len(group):
                descriptions.append(f"{prefix}{name}分散复用候选 "+",".join(map(str,group)))
    if include_unseen:
        for n,(tag,img,vec) in enumerate(rows,1):
            if img is None or vec is None:
                descriptions.append(f"{prefix}{n} {tag} "+("短于采样间隔，须逐帧查原片" if img is None else "运动不足或过短，须看原片判定留白或停滞"))
    return values,descriptions


def main():
    p=argparse.ArgumentParser(description=__doc__)
    source=p.add_mutually_exclusive_group(required=True)
    source.add_argument("--video",type=Path)
    source.add_argument("--frames",type=Path)
    p.add_argument("--glob",default="*")
    p.add_argument("--first-per-number",action="store_true",help="按文件名首个数字分镜，只取每镜第一张")
    p.add_argument("--notes",type=Path,help="本期核对.json 或以起秒、止秒标注的镜头列表")
    p.add_argument("--out",type=Path,required=True,help="本次检查专用的新目录")
    args=p.parse_args()
    if args.frames and args.notes:
        p.error("静帧检查无需 --notes")
    if args.out.exists() and (not args.out.is_dir() or any(args.out.iterdir())):
        p.error("请使用新的结果目录，以保留之前的检查记录")
    windows=[] if args.video and args.notes else None
    before=review.digest(args.video) if args.video else None
    note_hash=review.digest(args.notes) if args.notes else None
    rows=list(thumbnails(args.frames,args.glob,args.first_per_number) if args.frames else sequences(args.video,args.notes,windows))
    if not rows or (len(rows)<2 and args.frames):
        raise ValueError("至少需要两张逐镜预览或一段动态视频")
    kind="逐镜预览，仅比较构图" if args.frames else ("按镜头起止分析" if args.notes else "按 2 秒窗口初筛，窗口不等于镜头")
    values,flags=signals(rows,"镜头 ",bool(args.video))
    checks={"范围":kind,"编号对应文件或秒数":{str(i+1):e[0] for i,e in enumerate(rows)},
            **values,"复看位置":flags}
    if args.video:
        if before!=review.digest(args.video):
            raise ValueError("视频在检查期间改变，请重新运行。")
        checks["视频SHA256"]=before
    if args.notes:
        if note_hash!=review.digest(args.notes):
            raise ValueError("镜头表已在检查期间变动，请重跑。")
        data=review.read(args.notes)
        track=data["镜头"] if isinstance(data,dict) else data
        checks["镜头起止"]=[[s["起秒"],s["止秒"]] for s in track]
        if len(track)!=len(rows):
            raise ValueError("取样与实际镜头数不符，请逐段核查。")
        checks["编号对应文件或秒数"]={str(i+1):f"{a:.3f}–{b:.3f}s" for i,(a,b) in enumerate(checks["镜头起止"])}
        checks["需人工确认运动"]=[i for i,(_,_,v) in enumerate(rows,1) if v is None]
    if windows and len(windows)>=3:
        detail,more=signals(windows,"连续两秒窗口 ",False)
        checks["连续窗口"]={**detail,"窗口时间":{str(i+1):x[0] for i,x in enumerate(windows)}}
        flags.extend(more)
    print(kind,len(rows))
    for label in ("构图","动作"):
        m=checks[label]
        if m:
            print(label,"· 相邻相似",m["相邻相似对数"],"对，连续相似段",m["连续相似段"][:12],
                  "，循环候选",m["可能循环_首末及周期"][:8],"，与同一示例相似的画面数（含示例）",len(m["与同一示例相似的编号"]))
        elif label=="动作":
            print("没有可比的运动片段。静态图只能比较构图。")
    args.out.mkdir(parents=True,exist_ok=True)
    checks["检查摘要"]=review.fingerprint(checks)
    (args.out/"复查位置.json").write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding="utf-8")
    sheet(rows,args.out)
    if args.video:
        print("须人工回看的疑点",len(flags),"处。见复查位置.json，包含过短、静止和循环候选。")
    print("仅定位回看位置。结合正常速度动作、实操反馈、旁白和声音判断，固定教学视角和刻意留白可以保留。")


if __name__=="__main__":
    try:
        main()
    except (ValueError,OSError,KeyError,TypeError,cv.error) as err:
        sys.exit("检查未完成。"+str(err))
