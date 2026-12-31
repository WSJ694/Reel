"""机身覆盖。时间轴、逐段渲染凭据和实际输出分开查，不用一条渲染记录推断整片。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
from pathlib import Path
from fractions import Fraction
from bisect import bisect_left, bisect_right
import json, re, subprocess
import supervision as sv

FLAT = "本期明确只用平面"
SUPPORTED = ("PhoneStudio","其他三维引擎")
EPS = Fraction(501,1000000)  # 支持三位小数秒的四舍五入，远小于一帧
def sec(x):
    if not sv.number(x) or not 0<=x<1e7:
        raise ValueError("时间码请填非负数字秒。")
    return Fraction(str(x))

def show(a,b):
    return f"{float(a):.6f}–{float(b):.6f} 秒"

def explicit(notes,body):
    if body.get("方式")!=FLAT:
        return False
    text=body.get("平面原话")
    if not sv.quoted(notes,text) or re.search(r"(?:不要|不得|不准|不能|拒绝|禁止|别)(?:再)?(?:只|改成|改用|全程|全片)",text) or not re.search(
        r"只(?:保留|用|要|做|放)(?:纯|裸|原始|原)?(?:录屏|平面|二维)|"
        r"(?:不用|不要|取消|去掉|移除)(?:真|真实)?(?:3d|三维|机框|手机模型)|"
        r"(?:改成|改用|全程|全片)(?:平面|纯录屏|裸录屏|二维)",re.sub(r"\s+","",text),re.I):
        raise ValueError("须有用户本期明确指定平面的原句。已有录屏、无需新录和看清小字均不能取消机身。")
    return True

def mobile_cue(s):
    """只发现文字与声明的矛盾，不用关键词代替题材判断。"""
    if not isinstance(s,str):return False
    return bool(re.search(r"手机|(?:双|多|两|三)机(?:同框|对比|展示|切换|分屏)|"
                          r"安卓|Android|iPhone|iPadn|(?<![A-Za-z])iOS(?![A-Za-z])",s,re.I))

def identities(s,n):
    """默认 1..N。A、B 共同出现后 A 先离开时，B 继续沿用 2。"""
    if "机号列表" not in s:
        return range(1,n+1)
    ids=s["机号列表"]
    if (not isinstance(ids,list) or len(ids)!=n or any(type(i)!=int or i<1 for i in ids)
        or len(set(ids))!=len(ids)):
        raise ValueError("机号列表须为不重复的正整数，数量应与同框手机数一致。")
    return tuple(ids)

def plan(notes,phase="plan"):
    """返回每段需核实的手机数。无关项目和用户明确指定平面的本期返回空列表。"""
    related=notes.get("涉及手机")
    if type(related) is not bool:
        raise ValueError("按整个选题、文案、演示与结果填写“涉及手机”真值，混合教程也算。")
    body=notes.get("手机机身") or {}
    shots=notes.get("镜头") or []
    if not isinstance(body,dict) or not isinstance(shots,list) or not all(isinstance(s,dict) for s in shots):
        raise ValueError("手机机身应为对象，镜头应为对象数组。")
    assets=any(body.get(k) for k in ("三维记录","三维拍法","工程文件","渲染素材","空间变化和成片时间码"))
    tables=any((notes.get(k) or {}).get("机身覆盖") for k in ("粗剪","成片"))
    if not related:
        if assets or tables or body.get("平面原话") or body.get("方式") or any(
                s.get("同框手机数",0)!=0 or s.get("机号列表") or s.get("手机画面") for s in shots):
            raise ValueError("标记为不涉及手机却记录了手机画面或机身。按实际内容修正，纯电脑项目不用手机。")
        cue=mobile_cue(notes.get("项目要求")) or any(mobile_cue(s.get("画面变化")) for s in shots)
        if cue and not sv.detail(notes.get("非手机依据")):
            raise ValueError("项目或镜头提及手机，不能直接标记为无关。确实只有电脑内容时写清非手机依据，交原监督员核实。")
        return []
    if phase=="study":
        return []
    if explicit(notes,body):
        if assets or tables:
            raise ValueError("本期全片平面指示和三维计划矛盾，核对用户原话。")
        return []
    if body.get("方式","PhoneStudio") not in SUPPORTED:
        raise ValueError("手机画面只用真实三维机身，方式填 PhoneStudio 或其他三维引擎。")
    if not sv.detail(body.get("三维拍法")):
        raise ValueError("先在“手机机身”中填“三维拍法”，规划每段手机的贴屏、运镜和交接。")
    sv.timeline(shots)
    amounts=[]
    for i,s in enumerate(shots,1):
        n=s.get("同框手机数",1)
        if type(n)!=int or n<0:
            raise ValueError(f"第 {i} 段的同框手机数必须为非负整数。")
        if n==0 and not sv.detail(s.get("非手机依据")):
            raise ValueError(f"第 {i} 段标为 0 台，请写明“非手机依据”，分屏、转场和操作特写仍要套机身。")
        if (n and s.get("非手机依据")) or ("手机画面" in s and s["手机画面"] is not bool(n)):
            raise ValueError(f"第 {i} 段手机数量和画面描述矛盾。")
        identities(s,n)
        amounts.append(n)
    if not any(amounts):
        raise ValueError("选题涉及手机，却没有任何手机画面。请核对分镜和每段同框手机数。")
    return amounts

def prompts(notes,phase):
    counts=plan(notes,phase)
    if not counts:
        if notes.get("涉及手机"):return ["对照本期原话核实平面要求是否适用于全片"]
        return ["对照需求与实际画面复核整期无手机内容的依据"] if notes.get("非手机依据") else []
    out=[]
    for i,(s,n) in enumerate(zip(notes["镜头"],counts),1):
        prefix=f"第 {i} 段 {show(s['起秒'],s['止秒'])}"
        if not n:
            out.append(prefix+" 复核非手机依据，排除转场残留、分屏和画中画")
        else:
            for j in identities(s,n):
                test="贴屏方案与相邻交接" if phase=="plan" else "实看连续贴屏、机身线索、首尾及过渡帧"
                out.append(f"{prefix} 第 {j} 台 {test}")
    return out

def spans(notes,phase):
    counts=plan(notes,phase)
    if not counts:
        return [],[]
    label=sv.LABEL[phase]
    table=notes.get(label,{}).get("机身覆盖",[])
    if not isinstance(table,list) or not table:
        raise ValueError(label+"缺少本版逐段“机身覆盖”。单独的三维记录清单不能证明全程覆盖。")
    if phase=="final" and not sv.detail(notes["手机机身"].get("空间变化和成片时间码")):
        raise ValueError("缺“空间变化和成片时间码”，写明成片中的实际透视、遮挡或反光如何帮助演示。")
    shots=notes["镜头"]
    rows=[]
    for i,item in enumerate(table,1):
        if not isinstance(item,dict):
            raise ValueError(f"{label}机身覆盖第 {i} 项应为对象。")
        a,b,t=sec(item.get("起秒")),sec(item.get("止秒")),sec(item.get("源起秒",0))
        j=item.get("机号",1)
        if type(j)!=int or j<1 or a>=b or b>sec(shots[-1]["止秒"])+EPS:
            raise ValueError(f"{label}机身覆盖第 {i} 项机号、时长或起止位置不符。")
        rows.append((a,b,j,t,item))
    rows.sort(key=lambda x:(x[0],x[2],x[1]))
    for i,(s,count) in enumerate(zip(shots,counts),1):
        start,end=sec(s["起秒"]),sec(s["止秒"])
        ids=identities(s,count)
        if any(j not in ids and min(end,b)-max(start,a)>EPS for a,b,j,t,r in rows):
            raise ValueError(f"{label}第 {i} 段覆盖表与同框手机数不符。核实混合镜头、交接及无手机声明。")
        for slot in ids:
            pos=start
            for a,b,j,_,_ in rows:
                if slot!=j or b<=pos or a>=end:continue
                if a>pos+EPS:break
                pos=max(pos,b)
                if pos>=end:break
            if pos+EPS<end:
                until=min([end]+[a for a,b,j,_,_ in rows if slot==j and a>pos+EPS])
                raise ValueError(f"{label}第 {i} 段第 {slot} 台机身漏段 {show(pos,until)}，须补齐实渲覆盖。")
    return counts,rows

def local(d,name,kind):
    if not isinstance(name,str) or not name.strip():
        raise ValueError(f"缺少{kind}。")
    path=(d/name).resolve()
    if not path.is_file() or path.stat().st_size==0:
        raise ValueError(f"{kind}不存在或为空。{path}")
    return path

def track(clip):
    """以视频流的实际显示顺序为准，忽略音频尾巴与文件复用时长。"""
    cmd=["ffprobe","-v","error","-protocol_whitelist","file,pipe","-select_streams","V:0",
         "-show_entries","stream=width,height,nb_frames,codec_name,time_base,duration_ts,avg_frame_rate,pix_fmt:stream_side_data=rotation:packet=pts,duration",
         "-of","json","-i",str(clip)]
    try:
        raw=json.loads(subprocess.run(cmd,check=True,capture_output=True,timeout=240).stdout)
        stream=raw["streams"][0]
        packets=sorted(raw["packets"],key=lambda q:int(q["pts"]))
        tick=Fraction(stream["time_base"])
        origin=int(packets[0]["pts"])
        times=[(int(q["pts"])-origin)*tick for q in packets]
        if len(times)!=int(stream.get("nb_frames",len(times))) or not all(q>p for p,q in zip(times,times[1:])):
            raise ValueError
        if "duration_ts" in stream:
            end=int(stream["duration_ts"])*tick
        elif packets[-1].get("duration"):
            end=times[-1]+int(packets[-1]["duration"])*tick
        else:
            end=times[-1]+1/Fraction(stream["avg_frame_rate"])
        if end<=times[-1] or tick<=0:raise ValueError
        return stream,times,end
    except (OSError,subprocess.SubprocessError,ValueError,IndexError,TypeError,KeyError,ZeroDivisionError):
        raise ValueError(f"无法核对视频层的实际帧序列和末帧。{clip}") from None

def source(d,r,mode,cache):
    def sign(path):
        if path not in cache["digests"]:
            cache["digests"][path]=sv.digest(path)
        return cache["digests"][path]
    record={}
    files={}
    if mode=="PhoneStudio":
        proof=local(d,r.get("三维记录"),"实渲 .3d.json")
        if not proof.name.endswith(".3d.json"):
            raise ValueError("三维记录须指向实际渲染器的 .3d.json。")
        record=sv.read(proof)
        base=proof.name[:-8]
        data=record["三维场景"]
        keys=record["实际机位"]
        n=data["frames"]
        if (not data["screen"] or not data["perspective"] or data["meshes"]<2 or data["minTris"]<=0
            or len(keys)!=n or len(data["angle"])!=n or len(keys)<1):
            raise ValueError(f"{proof.name} 缺网格、透视、独立屏幕或逐帧机位。")
        if not all(len(v)==3 and all(sv.number(x) for x in v) and .98<sum(x*x for x in v)<1.02 for v in data["angle"]):
            raise ValueError(f"{proof.name} 逐帧模型法线不完整。")
        if not record.get("屏幕") or record["屏幕"].startswith("内置演示屏"):
            raise ValueError("内置演示屏不可代替本期实际屏幕输入。")
        meta=record["成像"]
        matches=[proof.parent/(base+ext) for ext in (".mov",".mp4") if (proof.parent/(base+ext)).is_file()]
        # 旧项目会同时保存同名输入 MP4 与输出 MOV，按渲染器记录和实际输入区别。
        matches=[p for p in matches if p.name!=record["屏幕"] or record.get("渲染文件")==p.name]
        if record.get("渲染文件"):
            matches=[p for p in matches if p.name==record["渲染文件"]]
        if len(matches)!=1:raise ValueError(f"{proof.name} 没有唯一的同名实际渲染层，不能用截图或屏幕源顶替。")
        layer=matches[0]
        creds=local(proof.parent,base+".credits.txt","机身署名文件")
        model=local(proof.parent,record["模型"],"机身模型")
        token=sign(model)
        if token!=record["模型SHA256"]:
            raise ValueError("机身模型与渲染时的摘要不一致。")
        if "屏幕输入" in r:
            screen=local(d,r["屏幕输入"],"屏幕输入")
        else:
            screen=local(proof.parent,record.get("屏幕路径") or record["屏幕"],"屏幕输入")
        if not record.get("屏幕SHA256") and screen.name!=record["屏幕"]:
            raise ValueError("旧记录的屏幕源与实际文件名不一致。")
        files.update({"机身记录":sign(proof),"署名":sign(creds)})
        if record.get("屏幕SHA256",sign(screen))!=sign(screen) or record.get("机身SHA256",sign(layer))!=sign(layer):
            raise ValueError("屏幕源或实渲层已替换，请刷新本版渲染凭据。")
    else:
        project=local(d,r.get("工程文件"),"原生三维工程")
        if project.suffix.lower() in (".txt",".jpg",".jpeg",".png",".mp4",".mov",".webp",".md",".wav",".pdf"):
            raise ValueError("需原生三维工程，截图、说明文件及合成视频均无效。")
        files["工程"]=sign(project)
        layer=local(d,r.get("渲染素材"),"实渲视频层")
        screen=local(d,r.get("屏幕输入"),"屏幕输入")
        token=r.get("模型标识")
        if not sv.detail(token) or not sv.detail(r.get("空间变化")):
            raise ValueError("其他引擎请给出可复核的模型标识和实际空间变化，附工程、实渲层与屏幕源。")
    if sign(screen)==sign(layer):
        raise ValueError("直接拿屏幕源当作三维层，未核实独立机身。")
    files.update({"模型标识":token,"实渲层":sign(layer),"屏幕源":sign(screen)})
    if layer not in cache["tracks"]:cache["tracks"][layer]=track(layer)
    st,ts,end=cache["tracks"][layer]
    if record:
        if (len(ts)!=n or int(meta.get("nb_frames",n))!=n or any(meta[k]!=st[k] for k in ("width","height","codec_name"))
            or Fraction(meta["avg_frame_rate"])!=Fraction(st["avg_frame_rate"])
            or any(abs(sec(k["t"])-v)>EPS for k,v in zip(keys,ts))):
            raise ValueError(f"{layer.name} 实际尺寸、编码或各帧时间与渲染器记录不符。")
    return layer,record,files,ts,end

def prepare(d,notes,phase,clip):
    counts,rows=spans(notes,phase)
    if not counts:return None
    st,times,end=track(clip)
    shots=notes["镜头"]
    if end>sec(shots[-1]["止秒"])+EPS and times[-1]+EPS>=sec(shots[-1]["止秒"]):
        raise ValueError(f"{sv.LABEL[phase]}实际尾帧未包含在镜头表内。")
    if abs(end-sec(shots[-1]["止秒"]))>max(EPS,(end-times[-1])/2+EPS):
        raise ValueError("手机镜头表终点与视频流尾帧不一致。")
    cache={"tracks":{},"digests":{}}
    targets=[None]*len(times)
    prev=0
    def bounds(a,b):
        return bisect_left(times,sec(a)-EPS),bisect_left(times,sec(b)-EPS)
    for i,(s,n) in enumerate(zip(shots,counts),1):
        lo,hi=bounds(s["起秒"],s["止秒"])
        if lo==hi:
            raise ValueError(f"第 {i} 段在该版无实际显示帧，核实粗剪或成片时间轴。")
        if lo!=prev:
            first=min(lo,prev)
            raise ValueError(f"第 {i} 段与上一段交界有漏帧或重叠，第 {first+1} 帧，{float(times[first]):.6f} 秒。请对齐真实时间戳。")
        targets[lo:hi]=[identities(s,n)]*(hi-lo)
        prev=hi
    if prev!=len(times) or any(x is None for x in targets):
        raise ValueError("镜头表未逐帧覆盖到实际片尾。")
    mode=notes["手机机身"].get("方式","PhoneStudio")
    evidence=[]
    used={}
    slots={}
    layers=[]
    origins={}
    moved=False
    for a,b,j,t,r in rows:
        lo,hi=bisect_left(times,a-EPS),bisect_left(times,b-EPS)
        if lo>=hi:raise ValueError("机身区间没有实际播放帧。"+show(a,b))
        layer,record,files,ts,finish=source(d,r,mode,cache)
        if layer==clip:raise ValueError("不能把送审视频本身当作独立机身入证。")
        if slots.setdefault(j,files["模型标识"])!=files["模型标识"]:
            raise ValueError(f"第 {j} 台机身在 {float(a):.6f} 秒更换了模型，核实连续性。")
        if t+b-a>finish+EPS:
            raise ValueError(f"第 {j} 台 {layer.name} 实渲层不够长，{show(a+max(0,finish-t),b)} 无可用源帧。")
        parts=origins.setdefault(files["实渲层"],[])
        for lo0,hi0,u,v in parts:
            if max(lo0,lo)<min(hi0,hi):
                raise ValueError(f"第 {max(lo0,lo)+1} 帧重复登记同一份机身。双机各用独立实渲层，不能错开源入点充数。")
            if min(t+b-a,v)-max(t,u)>EPS:
                raise ValueError(f"{show(a,b)} 重复使用同一段实渲源区间，不能循环短层冒充连续覆盖。")
        parts.append((lo,hi,t,t+b-a))
        indices=[]
        for idx in range(lo,hi):
            at=t+times[idx]-a
            if at < -EPS or at>=finish:
                raise ValueError(f"{float(times[idx]):.6f} 秒第 {j} 台无可用源帧。")
            source_id=max(0,bisect_right(ts,at+EPS)-1)
            if j not in targets[idx]:
                raise ValueError(f"第 {idx+1} 帧的同框手机数与三维层不一致。")
            used[idx,j]=True
            indices.append(source_id)
        if record:
            first=record["三维场景"]["angle"][indices[0]]
            moved |= any(sum((x-y)**2 for x,y in zip(first,record["三维场景"]["angle"][k]))>3.046e-8 for k in indices)
        evidence.append({"机号":j,"首帧":lo+1,"末帧":hi,"首个源帧":indices[0]+1,"末个源帧":indices[-1]+1,**files})
        layers.append((lo,hi,j,layer,indices,r))
    total=0
    for i,ids in enumerate(targets):
        for j in ids:
            total+=1
            if (i,j) not in used:
                raise ValueError(f"{float(times[i]):.6f} 秒第 {i+1} 帧第 {j} 台缺少机身。")
    if not total:raise ValueError("涉及手机却没有实渲播放帧。")
    if mode=="PhoneStudio" and not moved:
        raise ValueError("实际被剪入的源区间内没有空间转向。二维缩放、单张贴图和未剪入的运动不算。")
    return st,times,end,layers,{"实渲层依据":evidence,"展示帧数":len(times),"需覆盖台帧数":total}

def verify(d,notes,phase,clip):
    """按当前版本复核。只读原素材，在内存中做画面比对。"""
    try:
        state=prepare(d,notes,phase,clip)
        if state is None:return {},[]
        st,times,end,layers,evidence=state
        from phone_pixels import compare
        flags,stats=compare(clip,st,times,end,layers)
        evidence["画面对照"]=stats
        print(f"{sv.LABEL[phase]}机身覆盖核对 {len(times)} 帧，手机累计 {evidence['需覆盖台帧数']} 台帧。仍需独立检查屏幕贴合、模型和画面疑点。")
        return evidence,prompts(notes,phase)+flags
    except (KeyError,TypeError,IndexError,AttributeError,ZeroDivisionError) as err:
        raise ValueError(f"机身覆盖记录缺少有效字段或时间数据。{err}") from None
