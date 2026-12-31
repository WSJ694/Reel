"""用逐帧缩小的实渲层和实际视频核对机身可见性，不保存用户画面，不代替人工审美复核。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
from pathlib import Path
from contextlib import ExitStack
from collections import defaultdict
import subprocess
import itertools
import math
import numpy as np
import cv2

class Reader:
    def __init__(self,path,w,h,rgba,end,skip=0):
        self.file=path
        self.shape=(h,w,4 if rgba else 3)
        self.size=math.prod(self.shape)
        self.i=skip-1
        self.frame=None
        cmd=["ffmpeg","-hide_banner","-loglevel","error","-nostdin","-threads","3",
             "-protocol_whitelist","file,pipe","-i",str(path),"-map","0:V:0","-an","-sn","-dn",
             "-filter_threads","2","-vf", (f"trim=start_frame={skip}," if skip else "")+f"scale={w}:{h}:flags=area",
             "-fps_mode","passthrough","-frames:v",str(end-skip),"-pix_fmt","rgba" if rgba else "rgb24",
             "-f","rawvideo","pipe:1"]
        self.proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    def take(self,i):
        if i<self.i:raise ValueError("核对帧顺序有误。")
        while self.i<i:
            data=self.proc.stdout.read(self.size)
            if len(data)!=self.size:raise ValueError(f"{self.file.name} 第 {self.i+2} 帧解码不完整，检查实际视频层。")
            self.i+=1
            self.frame=np.frombuffer(data,dtype=np.uint8).reshape(self.shape)
        return self.frame
    def close(self):
        if self.proc.stdout.closed:return
        self.proc.stdout.close()
        try:self.proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()

def active_size(st):
    w,h=st["width"],st["height"]
    if any(abs(int(x.get("rotation",0)))%180==90 for x in st.get("side_data_list",[])):w,h=h,w
    k=min(480/max(w,h),1)
    return max(2,round(w*k/2)*2),max(2,round(h*k/2)*2)

def feature(overlay,dest):
    """分别测机身轮廓和内侧。只在明显不符时拒绝，把遮挡、调色和弱证据交给监督员。"""
    rgb=overlay[:,:,:3]
    alpha=overlay[:,:,3]
    if np.max(alpha)<48:
        return "空层",0.,0.
    core=alpha>=192
    transparent=(alpha<60).sum()>0
    if transparent:
        pad=max(2,round(min(alpha.shape)/75))
        inside=cv2.erode((alpha>32).astype('uint8'),np.ones((2*pad+1,2*pad+1),np.uint8))!=0
        rim=core & ~inside
        face=core & inside
    else:
        # 不透明成片层：排除纯色背景，仅用结构和可辨认的细节；不能从它自动断定轮廓。
        lum=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY)
        detail=cv2.morphologyEx(lum,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))
        rim=detail>25
        face=core & (detail>10)
    n=int(rim.sum())
    m=int(face.sum())
    if n<16 or m<20:
        return "轮廓太少",0.,0.
    delta=cv2.absdiff(rgb,dest)
    same=cv2.inRange(delta,(0,0,0),(38,38,38))>0
    edge=float(np.count_nonzero(same & rim))/n
    body=float(np.count_nonzero(same & face))/m
    # 暗色 UI 和背景常常与无机框画面颜色相同。沿真实透明轮廓找金属倒角、
    # 圆角和按键的局部反差，容许转码及缩放造成的少量边缘漂移。
    if transparent:
        a=(alpha>67).astype("uint8")
        rim2=(cv2.erode(a,np.ones((5,5),np.uint8))==0)&(a>0)
        kernel=np.ones((3,3),np.uint8)
        g=cv2.morphologyEx(cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY),cv2.MORPH_GRADIENT,kernel)
        mask=rim2 & (g>27)
        if mask.sum()>=max(32,int(rim2.sum()*.22)):
            obs=cv2.morphologyEx(cv2.cvtColor(dest,cv2.COLOR_RGB2GRAY),cv2.MORPH_GRADIENT,kernel)
            near=cv2.dilate(obs,np.ones((13,13),np.uint8))
            strength=float(np.minimum(g[mask],near[mask]).sum()/g[mask].sum())
            if strength<.28:
                return "机身轮廓消失",strength,body
            if strength<.66:
                return "轮廓存疑",strength,body
    # 深色背景与深色边框可能接近。以两类证据交叉核对，模糊判断一律注明。
    if (body<.11 and edge<.26) or (body<.30 and edge<.075):
        return "画面脱离",edge,body
    if edge<.30 or body<.46:
        return "弱匹配",edge,body
    if not transparent:
        return "不透明层",edge,body
    return "相符",edge,body

def transform(raw,rect):
    if rect is None:return raw
    if not (isinstance(rect,list) and len(rect)==4 and all(type(v) in (int,float) and math.isfinite(v) for v in rect)
            and rect[2]>0 and rect[3]>0):
        raise ValueError("合成矩形为归一化 [左,上,宽,高]。")
    h,w=raw.shape[:2]
    mat=np.array([[rect[2],0,rect[0]*w],[0,rect[3],rect[1]*h]],dtype=np.float32)
    return cv2.warpAffine(raw,mat,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)

def ranges(ids):
    for _,items in itertools.groupby(enumerate(ids),lambda pair:pair[1]-pair[0]):
        seq=[i for n,i in items]
        yield seq[0],seq[-1]

def compare(clip,st,times,end,layers):
    w,h=active_size(st)
    first=min(x[0] for x in layers)
    last=max(x[1] for x in layers)
    starts=defaultdict(list)
    for k,layer in enumerate(layers):
        starts[layer[0]].append((k,layer))
    active={}
    found=defaultdict(list)
    stats=[]
    with ExitStack() as stack:
        movie=Reader(clip,w,h,False,last,first)
        stack.callback(movie.close)
        for i in range(first,last):
            for k,(lo,hi,j,path,idx,r) in starts[i]:
                src=Reader(path,w,h,True,idx[-1]+1,idx[0])
                active[k]=(lo,hi,j,src,idx,r)
                stack.callback(src.close)
            if not active:continue
            actual=movie.take(i)
            for k,(lo,hi,j,src,idx,r) in list(active.items()):
                q=idx[i-lo]
                ov=transform(src.take(q),r.get("合成矩形"))
                state,edge,face=feature(ov,actual)
                found[k,j,state].append(i)
                if i+1==hi:
                    src.close()
                    del active[k]
    problems=[]
    flags=[]
    for (k,j,state),ids in found.items():
        stats.append({"区间":k+1,"机号":j,"结论":state,"帧数":len(ids)})
        if state=="相符":continue
        for a,b in ranges(ids):
            until=times[b+1] if b+1<len(times) else end
            title=(f"第 {j} 台第 {a+1}–{b+1} 帧，{float(times[a]):.6f}–{float(until):.6f} 秒，{state}")
            if state in ("空层","画面脱离","机身轮廓消失"):
                problems.append(title)
            else:
                flags.append(title+"，独立复看机身、屏幕和遮挡，核明实际原因")
    if problems:
        raise ValueError("实际画面与三维层不符，检查裸录屏回退、遮挡、合成位置或源入点。"+
                         "。".join(problems[:8])+(f"。共 {len(problems)} 处。" if len(problems)>8 else ""))
    return flags,stats
