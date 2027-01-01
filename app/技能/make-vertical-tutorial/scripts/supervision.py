"""按当期来源、镜头和实物生成待审单。只校验记录一致性，无授权或代签功能。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import hashlib
import avproof
import opening5
import json
import math
import re
import subprocess
from fractions import Fraction
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl

STAGES = ("study", "plan", "rough", "final")
LABEL = dict(zip(STAGES, ("参考学习", "分镜", "粗剪", "成片")))
ROOT = "独立监督"
SIZES = {"3:4":(2880,3840),"4:3":(3840,2880)}
ASK_RATIO = "请先问用户“这期用 3:4 竖版还是 4:3 横版？”并等明确答复，再用 --ratio 填写本期选择。"
# 只用于读取没有画幅字段的历史记录。
LEGACY_OUTPUT = {"宽":2880,"高":3840,"帧率":120}


def output_for(ratio):
    if not isinstance(ratio,str) or ratio not in SIZES:
        raise ValueError(ASK_RATIO)
    w,h=SIZES[ratio]
    return {"用户确认画幅":ratio,"宽":w,"高":h,"帧率":120}


EMPTY = {"", "-", "…", "无", "已看", "已完成", "完成", "已检查", "已学习",
         "通过", "看完", "已看完", "待查", "待补", "待看", "未核实", "待审核", "暂无", "未看", "不适用", "略", "todo", "ok"}


def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def save_new(p, obj):
    p.parent.mkdir(exist_ok=True, parents=True)
    with p.open("x", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def fingerprint(obj):
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def detail(t):
    if not isinstance(t, str):
        return False
    s = re.sub(r"[\W_\d]+", "", t.casefold())
    return len(s) > 1 and s not in EMPTY and not s.startswith(("待填写","未核实","占位","未观看","待复查","待确认"))


def number(x):
    return type(x) in (float, int) and math.isfinite(x)


def fresh_watch(seconds=None):
    return {"时长秒":seconds,"从秒":None,"看到秒":None,"声音":"","关键秒":None,"观察":""}


def initial(cfg):
    refs={}
    for k,v in cfg["本机视频"].items():
        refs[v["相同文件"][0]]={"待学":k}
    return {"项目要求":"","监督子代理":"","桌面参考":refs,"桌面应用":[],"选题原片":[],"苹果官网":[],
            "交付规格":output_for(cfg["用户确认画幅"]) if "用户确认画幅" in cfg else dict(LEGACY_OUTPUT),
            "本期取舍":{"桌面":"","苹果":""},"镜头":[],
            "制作分工":{"Python":"","Blender":"","Muse":""},"Muse素材":{},
            "粗剪":{"文件":"","动作报告":"","机身覆盖":[]},"成片":{"文件":"","动作报告":"","机身覆盖":[]},
            "复核":{"静音连看":"","配音与音效":"","重复段处理":"","导出通看和关键帧":"","方法复盘":""}}


def check_watch(r,length=None,sound=None):
    if not isinstance(r,dict) or not detail(r.get("观察")):
        return False
    t,a,b,pos=(r.get(k) for k in ("时长秒","从秒","看到秒","关键秒"))
    if not all(number(n) for n in (t,a,b,pos)) or not (t>0 and a==0 and 0<=pos<t and b>0):
        return False
    tolerance = min(.04,t*.01)
    if abs(b-t)>tolerance or (length is not None and abs(t-float(length))>tolerance):
        return False
    ok={"听完","无音轨"} if sound is None else ({"听完"} if sound else {"无音轨"})
    return r.get("声音") in ok


def apple_key(x):
    url=urlsplit(str(x).strip())
    host=(url.hostname or "").rstrip(".").lower()
    if url.scheme!="https" or not any(host==n or host.endswith("."+n) for n in ("apple.com","apple.com.cn")):
        return ""
    # URL 的跟踪参数、片段定位和语言区号不能把同一支影片变成多支。
    path=re.sub(r"^/(?:[a-z]{2}(?:[-_][a-z]{2,4}){0,2}/){1,2}","/",url.path.lower()).rstrip("/")
    path=re.sub(r"[-_.](?:\d{3,4}p|\d{3,4}x\d{3,4}|hd|sd|4k)(?=\.[a-z0-9]{2,5}$)","",path)
    ident=sorted((a,b) for a,b in parse_qsl(url.query) if a.lower() in ("id","film","video","v"))
    return (path,tuple(ident)) if path or ident else ""


def study(cfg,notes):
    issues=[]
    if "用户确认画幅" in cfg:
        try:
            fmt=notes.get("交付规格")
            if not isinstance(fmt,dict) or fmt.get("用户确认画幅")!=cfg["用户确认画幅"]:
                raise ValueError("交付规格与开工时的用户确认画幅不符，请核实本期原话。")
            target(notes)
        except ValueError as err:
            issues.append(str(err))
    if not detail(notes.get("项目要求")):
        issues.append("缺本期用户要求和制作范围。")
    agent=notes.get("监督子代理")
    if not isinstance(agent,str) or not agent.strip() or agent.strip().casefold() in EMPTY|{"root","/root","主代理","本人","self","主创"}:
        issues.append("尚未记录本期实际启动的独立监督子代理。")
    if not cfg["本机视频"]:
        issues.append("桌面参考目录没有可核实的视频。")
    refs=notes.get("桌面参考",{})
    if set(refs)!={v["相同文件"][0] for v in cfg["本机视频"].values()}:
        issues.append("桌面片记录与去重后的本期清单不符，请刷新后逐一核实。")
    observations=[]
    import refbank
    issues.extend(refbank.check_refs(cfg,notes))
    urls,titles=set(),set()
    for i,r in enumerate(notes.get("苹果官网",[]),1):
        if not isinstance(r,dict):
            issues.append(f"苹果第 {i} 条缺逐片记录。")
            continue
        key=apple_key(r.get("官网"))
        title=re.sub(r"[\W_]+","",str(r.get("片名","")).casefold())
        if not key or not title or key in urls or title in titles or not check_watch(r):
            issues.append(f"苹果第 {i} 条须核实官网来源、独立影片、时长和具体观察。")
        else:
            observations.append(r["观察"])
            urls.add(key)
            titles.add(title)
    if len(urls)<2:
        issues.append("缺少多支不同的苹果官网影片。相同网页内多支影片请使用各自的官方媒体链接。")
    seen=set()
    for text in observations:
        norm=re.sub(r"[\W_\d]+","",text.casefold())
        if norm in seen:
            issues.append("发现重复的参考观察。请复看原片，核对是否仅替换标题或序号。")
            break
        seen.add(norm)
    return issues


def rules(master):
    """提取桌面全文行号，按首次具备核实条件的阶段安排复查。"""
    sections={s:{} for s in STAGES}
    fence=False
    in_doc=False
    name=""
    phase="final"
    for i,raw in enumerate(master.read_text(encoding="utf-8-sig").splitlines(),1):
        t=raw.strip()
        if t.startswith(("\x60\x60\x60","~~~")):
            fence=not fence
            continue
        if not t or fence:
            continue
        if t.startswith("#"):
            in_doc=True
            name=t.strip("# ")
            phase="final"
            if re.search("参考片|参考库|固定参考|开工|新对话|独立监督|制作方法课|逆向拆解",name):
                phase="study"
            elif re.search("逐镜打磨|按内容选择|人物选图|场景先找|按需制作|场景选材|审美缺口|视觉预设|多方案试镜",name):
                phase="plan"
            elif re.search("手机|字幕|动作|音效|口播|混音|抠图|豆包|画面|网址|三维|景观|GitHub|Muse|自主审查|多角度复核",name):
                phase="rough"
            continue
        if in_doc:
            sections[phase][f"L{i} {name}"]=""
    return sections


def timeline(shots):
    last=0.0
    for i,x in enumerate(shots,1):
        a,b=x.get("起秒"),x.get("止秒")
        if not (number(a) and number(b) and abs(a-last)<.001 and a>=0 and a<b<1e7):
            raise ValueError(f"第 {i} 镜起止秒错误。镜头表必须从零连续覆盖，不能跳过重复段。")
        last=b
    return last


def plan_flags(shots):
    names=[re.sub(r"[\W_\d]+","",s.get("拍法","") or "") for s in shots]
    flags=[]
    for width in (1,2,3,4):
        total=3 if width==1 else 2
        size=width*total
        for start in range(len(names)-size+1):
            block=names[start:start+width]
            if len(set(block))!=width or not all(block) or block*total!=names[start:start+size]:
                continue
            if start and names[start-1]==block[-1]:
                continue
            end=start+size
            while end<len(names) and names[end]==names[end-width]:
                end+=1
            flags.append(f"分镜第 {start+1}–{end} 镜拍法重复")
    return flags


def quoted(notes, quote):
    """仅核对出处。原话是否在本期有效、是否适用于整片，仍须监督员判断。"""
    compact = lambda x: re.sub(r"\s+", "", x) if isinstance(x, str) else ""
    return bool(compact(quote)) and compact(quote) in compact(notes.get("项目要求"))


def target(notes):
    fmt = notes.get("交付规格", {})
    if not isinstance(fmt, dict):
        raise ValueError("交付规格需填写宽、高和帧率。")
    if "用户确认画幅" in fmt:
        expected=output_for(fmt["用户确认画幅"])
        if not all(k in fmt for k in ("宽","高","帧率")):
            raise ValueError("本期交付规格缺宽、高或帧率。")
    else:
        expected=LEGACY_OUTPUT
    w,h,rate = (fmt.get(k,expected[k]) for k in ("宽","高","帧率"))
    if any(type(n) is not int or n<=0 for n in (w,h)):
        raise ValueError("请按实际目标像素填写正整数宽高。")
    try:
        fps = None if rate=="可变" else Fraction(str(rate))
        if fps is not None and fps<=0:
            raise ValueError
    except (ValueError, ZeroDivisionError):
        raise ValueError("交付帧率需要正数或分数。") from None
    ew,eh=expected["宽"],expected["高"]
    if "用户确认画幅" in fmt and w*eh!=h*ew:
        raise ValueError("交付宽高与用户本期确认的画幅不符。")
    if (w,h,fps)!=(ew,eh,expected["帧率"]) and not quoted(notes,fmt.get("本期原话")):
        raise ValueError("交付规格偏离本期标准尺寸或帧率。仅按用户本期明确要求更改，在交付规格的“本期原话”保留项目要求中的对应原句。")
    return w,h,fps


def check_intervals(stream, packets, fps):
    """按播放顺序核对每个时间戳。允许时间基无法整除帧长时的整刻度舍入。"""
    try:
        tick = Fraction(stream["time_base"])
        pts = sorted(int(p["pts"]) for p in packets)
        count = int(stream.get("nb_frames", len(pts)))
    except (KeyError, ValueError, TypeError, ZeroDivisionError):
        raise ValueError("无法读出完整视频帧时间戳，请复查导出文件。") from None
    if count!=len(pts) or len(pts)<2 or tick<=0:
        raise ValueError("成片视频帧数或时间基异常，需核实原文件。")
    units = 1/(tick*fps)
    lo,hi = math.floor(units), math.ceil(units)
    for i in range(1,len(pts)):
        step = pts[i]-pts[i-1]
        err = abs((pts[i]-pts[0])*units.denominator-i*units.numerator)
        if step<=0 or step not in (lo,hi) or err>=units.denominator:
            raise ValueError(f"成片第 {i+1} 帧附近的时间间隔不符，目标为恒定 {fps} 帧/秒。请排查变帧率、漏帧或导出设置。")
    if "duration_ts" in stream and abs(int(stream["duration_ts"])-len(pts)*units)>=1:
        raise ValueError("成片视频总时长与帧数、目标帧率不符，检查末帧及导出设置。")
    return len(pts)


def delivery(clip,notes):
    w,h,fps = target(notes)
    # 只取视频流时间戳，不提取画面或声音。B 帧在文件里的先后不一定是播放顺序。
    args=["ffprobe","-v","error","-protocol_whitelist","file,pipe","-select_streams","V:0",
          "-show_entries","stream=width,height,nb_frames,time_base,duration_ts:stream_side_data=rotation:packet=pts",
          "-of","json","-i",str(clip)]
    try:
        result=subprocess.run(args,check=True,capture_output=True,timeout=240)
        data=json.loads(result.stdout)
        stream=data["streams"][0]
        width,height=stream["width"],stream["height"]
        if any(abs(int(x.get("rotation",0)))%180==90 for x in stream.get("side_data_list",[])):
            width,height=height,width
    except (OSError,subprocess.SubprocessError,ValueError,KeyError,IndexError,TypeError):
        raise ValueError("无法读取成片视频流规格，请核查文件与 ffprobe。") from None
    if (width,height)!=(w,h):
        raise ValueError(f"成片实际显示 {width}×{height}，本期目标 {w}×{h}。请核对画幅，避免把小样当成片。")
    if fps is not None:
        n=check_intervals(stream,data.get("packets",[]),fps)
        print(f"成片显示 {width}×{height}，核对 {n} 个播放时间戳，间隔符合 {fps} 帧/秒。仍须另查重复画面、源帧率与运动质感。")


def facts(d,stage,notes,probe):
    """只接受当前视频和对应的逐镜动态报告。提示交由监督员逐处确认，不从重复分数推断好坏。"""
    entry=notes.get(LABEL[stage],{})
    if not all(entry.get(k) for k in ("文件","动作报告")):
        raise ValueError(f"请把实际{LABEL[stage]}视频和本版动态复查位置.json 填入本期核对。")
    clip=(d/entry["文件"]).resolve()
    report=(d/entry["动作报告"]).resolve()
    if not clip.is_file() or not report.is_file():
        raise ValueError(f"{LABEL[stage]}视频或动作报告不存在。")
    info=probe(clip)
    if not info or not info.get("秒") or float(info["秒"])<=0:
        raise ValueError(f"无法确定{LABEL[stage]}视频时长，需核实原文件。")
    if stage=="final":
        delivery(clip,notes)
    raw=read(report)
    times=[[s["起秒"],s["止秒"]] for s in notes["镜头"]]
    if not times or raw.get("镜头起止")!=times or raw.get("范围")!="按镜头起止分析":
        raise ValueError(f"{LABEL[stage]}未按当前完整镜头表检查，静帧或旧版报告无效。")
    video_key=digest(clip)
    if raw.get("视频SHA256")!=video_key:
        raise ValueError(f"{LABEL[stage]}与动作报告对应的视频不同，必须复查新版。")
    if abs(float(info["秒"])-times[-1][1])>.05:
        raise ValueError(f"{LABEL[stage]}片长和镜头表不一致，不能遗漏结尾。")
    loc=raw.get("编号对应文件或秒数",{})
    if not isinstance(raw.get("复看位置"),list) or set(loc)!={str(i+1) for i in range(len(times))}:
        raise ValueError(f"{LABEL[stage]}缺少完整的逐镜筛查结果。")
    for i,(a,b) in enumerate(times,1):
        if loc[str(i)]!=f"{a:.3f}–{b:.3f}s":
            raise ValueError(f"{LABEL[stage]}报告中第 {i} 镜未对应真实起止位置。")
    if "构图" not in raw or "动作" not in raw or "需人工确认运动" not in raw:
        raise ValueError("动作或构图报告不完整，请用当前 rhythm.py 重查。")
    manual=raw["需人工确认运动"]
    if not isinstance(manual,list) or any(type(i) is not int or not 1<=i<=len(times) for i in manual):
        raise ValueError("报告中的人工复核镜头编号异常。")
    if len(set(manual))!=len(manual) or (raw.get("动作") or {}).get("可比数量",0)+len(manual)!=len(times):
        raise ValueError("有镜头没有经过运动初筛或人工标记。")
    if any(not any(f"镜头 {n} " in v for v in raw["复看位置"]) for n in manual):
        raise ValueError("缺失对过短或运动不足片段的复看要求。")
    if any(m is not None and not {"可比数量","连续相似段","相似组","可能循环_首末及周期"}.issubset(m)
           for m in (raw["构图"],raw["动作"])):
        raise ValueError("报告缺疑点范围，请重做动态检查。")
    if raw.get("检查摘要")!=fingerprint({k:v for k,v in raw.items() if k!="检查摘要"}):
        raise ValueError("报告在生成后被改动或版本不对，请从原视频重新检测。")
    resources={"视频":str(clip),"视频SHA256":video_key,"报告":str(report),"报告SHA256":digest(report),
               "参数":info}
    import phone_coverage as phone
    check,flags=phone.verify(d,notes,stage,clip)
    if check:
        resources["三维手机逐段核对"]=check
    elif notes.get("涉及手机") or notes.get("非手机依据"):
        flags=phone.prompts(notes,stage)
    import muse
    generated,review_flags=muse.facts(d,notes,stage)
    if generated:
        resources["Muse原片"]=generated
        flags.extend(review_flags)
    import lesson
    return resources,raw["复看位置"]+flags+list(lesson.holds(raw))


def fields_for(stage,notes):
    keys=["项目要求","涉及手机","监督子代理","桌面参考","桌面应用","苹果官网","本期取舍"]
    src={k:notes.get(k) for k in keys}
    if notes.get("非手机依据"):
        src["非手机依据"]=notes["非手机依据"]
    if stage!="study":
        import muse
        src["制作分工"]=notes.get("制作分工",{})
        src["Muse提示词"]=muse.plan_data(notes)
        src["镜头"]=notes.get("镜头")
        if "剪法" in notes:
            src["剪法"]={k:v for k,v in notes["剪法"].items() if (k!="下次验证" or stage=="final") and (k!="试剪取舍" or stage!="plan" or "曲线路径" not in notes["剪法"])}
        if "讲解" in notes:
            src["讲解"]=notes["讲解"]
            if stage in ("rough","final"):
                src["讲解核查"]=notes.get(LABEL[stage],{}).get("讲解核查")
        src["三维拍法"]=(notes.get("手机机身") or {}).get("三维拍法")
        if notes.get("涉及手机"):
            src["机身方式"]=(notes.get("手机机身") or {}).get("方式","PhoneStudio")
            if stage in ("rough","final"):
                src["机身覆盖"]=notes.get(LABEL[stage],{}).get("机身覆盖",[])
        if (notes.get("手机机身") or {}).get("平面原话"):
            src["平面原话"]=notes["手机机身"]["平面原话"]
    if stage=="final":
        src["手机机身"]=notes.get("手机机身")
        src["交付规格"]=notes.get("交付规格",dict(LEGACY_OUTPUT))
        src["复核"]=notes.get("复核")
    return src


def visual_review(d,cfg,notes,phase,resources):
    """旧项目没有四库入口时也执行同一份逐处交接检查，不改写历史记录。"""
    if phase not in ("plan","rough","final"):
        return
    if cfg.get("四库交付版本"):
        report = resources.get("四库与交付",{}).get("连续性与模板")
        if not report:
            raise ValueError("本阶段缺少逐处视觉交接检查，先按《锚点与模板》核实。")
    else:
        import continuity
        report = continuity.check(d,notes,phase)
        resources["连续性与模板"] = report
    # 复核所用手册更新时，旧的签字不应自动沿用到新的版本。
    resources["视觉锚点手册摘要"] = digest(Path(__file__).resolve().parents[1]/"references"/"锚点与模板.md")


def required_tests(stage):
    return {
        "study":["实际查阅范围和缺口","核对桌面全库双审档案和增量缺口，独立核查本期苹果及选题原片","桌面片的具体手法与本期创新取舍","按时码核对原片动画、转场、风格与剪辑动机"],
        "plan":["逐处确认上一画面已有的锚点、过渡帧的变化和新落点，含开场接正文和模板内部","动作循环及跨期雷同","原片秒数、首个动作和本期具体改法是否对应","两类参考怎样改变镜头","视觉方案与动态试镜取舍","审美缺口、实录与素材取得方式"],
        "rough":["连续静音复看","原速追视锚点，再逐帧核对粗剪每处分界与中间状态，记录跳断和返工位置","有声复看及口播留白","连续及分散的重复动作","对照试剪与改版，核查运动、视线交接和声画落点","同类问题返工复核","美术动画摄影与声画剪点的实际表现","观众能否看懂操作和结果","遮标题静音复述可见变化，再只听讲解检查有无新增判断依据"],
        "final":["实际交付文件及参数","按实际导出逐处静音原速连看、逐帧核实锚点和落点，检查模板内部、片头和片尾无硬切","原片全程有声检查","关键帧与前后镜头","回查适用条款及退回项","方法复盘与可迁移边界","按成片时码复证改法效果及下次待验证问题"],
    }[stage]


def validation_path(path,t):
    return path.parent/"结构检查"/(path.stem+"-"+fingerprint(t)[:20]+".json")


def validated(path,t):
    f=validation_path(path,t)
    return f.is_file() and read(f)=={"已检查审单摘要":fingerprint(t),"阶段":t["阶段"],"版本":t["版本"]}


def pending_from(paths):
    """跨过连续的待审、受阻和退回版本保留未关闭意见，直到本阶段确实通过。"""
    out={}
    for p in reversed(paths):
        t=read(p)
        if t.get("结论")=="通过" and t.get("问题")==[] and validated(p,t):
            break
        problems={x:"" for x in t.get("问题",[]) if isinstance(x,str) and x.strip()}
        if t.get("结论") in ("退回","受阻") and not problems:
            problems[f"复查第 {t.get('轮次','?')} 轮的退回或受阻原因"]=""
        out.update(problems)
    return out


def gate(d,cfg,notes,master,stage,submit,probe,*,readonly=False):
    """每阶段仅核对当前工单。主代理不能以脚本输出代替真实子代理的独立意见。"""
    if readonly and submit:
        raise ValueError("只读查看不能提交审单。")
    errors=[]
    sections=rules(master)
    if not cfg.get("项目ID"):
        return ["旧版项目缺少独立监督记录，请保留旧工作并以最新版核对本期。"]
    chained=cfg["项目ID"]
    for phase in STAGES[:STAGES.index(stage)+1]:
        flags=plan_flags(notes["镜头"]) if phase=="plan" else []
        if phase=="plan":
            import phone_coverage as phone
            import muse
            if cfg.get('剪法版本',0)>=3:
                flags.append("原片和本期关键动作原速对比。核实空间路径、速度峰值、制动、层次接力与内容改造。")
            flags+=muse.plan(notes)
            flags+=phone.prompts(notes,phase)
        resources={}
        if phase in ("rough","final"):
            resources,flags=facts(d,phase,notes,probe)
            if cfg.get('剪法版本',0)>=3:
                import motionproof
                resources['动效实测'],extra=motionproof.evidence(d,phase,Path(resources['视频']))
                flags.extend(extra)
        if phase=="study" and "用户确认画幅" in cfg:
            resources["用户确认画幅"]=cfg["用户确认画幅"]
            flags.append("核对用户本期确认画幅的原话、开工记录和交付规格，不能沿用上期或靠素材推断。")
        if cfg.get("MotionFace版本"):
            import motionface_use
            resources["MotionFace"],extra=motionface_use.evidence(d,notes,phase)
            flags.extend(extra)
        if cfg.get("四库交付版本"):
            import library_delivery
            resources["四库与交付"],extra=library_delivery.evidence(d,notes,phase,resources.get("视频"),resources.get("MotionFace"))
            flags.extend(extra)
        visual_review(d,cfg,notes,phase,resources)
        if cfg.get("参赛复核版本") and phase in ("plan","rough","final"):
            import cycles_review
            resources["参赛复核"],extra=cycles_review.evidence(d,notes,phase)
            flags.extend(extra)
        if cfg.get("七课应用版本") and phase=="plan":
            import production_logic
            resources["教学项目"]=notes.get("教学项目")
            resources["七课应用"]=production_logic.course(notes)
            flags.append("逐项核对用途和障碍、选择原因、真实解决与反馈。静音去标题看主体、接力、3D细节和字幕是否能看懂，再只听判断理由。")
        if cfg.get("七课应用版本") and phase in ("rough","final"):
            import voice_match
            sound=notes.get("口播设置",{})
            rr=sound.get(LABEL[phase],[])
            if isinstance(rr,str) and rr.strip():
                rr=voice_match.ranges((d/rr).resolve())
            import production_logic
            production_logic.voice(sound.get("有口播"),rr)
            resources["口播对照"],advice=voice_match.review_media(Path(resources["视频"]),rr,sound.get("有口播"))
            production_logic.voice(sound.get("有口播"),rr,resources["口播对照"])
            flags.extend(advice)
        if cfg.get('长期记忆版本'):
            import video_memory
            resources['长期记忆复查']=video_memory.evidence(notes,LABEL[phase],phase==stage,cfg=cfg)
            if phase==stage and phase in ('rough','final') and resources.get('视频SHA256'):
                video_memory.guard_rejected(video_memory.snapshot(),resources['视频SHA256'],cfg.get('项目ID',''),resources['长期记忆复查']['对应条目'])
            flags.append('先看本期相关视频纠错的逐轮修改前后实物，缺侧说明。核实为什么错、怎么改、同根因处是否一并修正。区分制作底线和真实纠错，逐条复查禁项、适用范围、不适用依据及本版的规避证据，核实旧错和本版实际结果。检查同根因镜头、相邻动作、共享资源与相关交付物。新反馈是否已留痕，旧办法失败后是否有新证据或换路。')
        checks=avproof.evidence(d,cfg,notes,phase)
        if checks:resources["音画覆盖"]=checks
        import lesson
        flags.extend(lesson.check(notes,phase))
        if cfg.get('思路树版本') or cfg.get('四库交付版本'):
            import production_logic
            resources['制作联查'],extra=production_logic.check(d,notes,phase)
            flags.extend(extra)
            flags.extend(production_logic.readable(notes,phase))
        tests=required_tests(phase)
        if phase!="study" and opening5.enabled(cfg,notes):
            resources[opening5.KEY]=opening5.evidence(notes,phase,resources)
            tests.extend(opening5.tests(phase))
        payload={"项目ID":cfg["项目ID"],"监督子代理":notes["监督子代理"],"阶段":phase,
                 "桌面版本":cfg["sha256"],"参考库版本":fingerprint(cfg["本机视频"]),"上阶段":chained,
                 "本阶段输入":fingerprint(fields_for(phase,notes)),"送审实物":resources}
        payload["版本"]=fingerprint(payload)
        name=LABEL[phase]
        folder=d/ROOT/phase
        existing=sorted(folder.glob("????-*.json"))
        older=read(existing[-1]) if existing else {}
        same=older.get("版本")==payload["版本"]
        if phase==stage and submit:
            if same and older.get("结论") not in ("受阻","退回"):
                print("已有本版审单。",existing[-1])
                return []
            if same and older.get("结论")=="退回":
                return ["同版已退回，先按具体问题修改对应实物或记录再提交，不能反复送审同一版。"]
            n=len(existing)+1
            pending=pending_from(existing)
            ticket={**payload,"轮次":n,"结论":"待复核","条款逐行依据":sections[phase],
                    "实查":{item:"" for item in tests},
                    "疑点逐处复看":{str(x):"" for x in flags},
                    "上次问题复查":pending,"问题":[]}
            path=folder/f"{n:04}-{payload['版本'][:12]}.json"
            if checks:
                ticket["独立音画"]={k:{"版本":m["版本"],"段落":[],"异常核实":""} for k,m in checks.items()}
            save_new(path,ticket)
            print("待审单已生成，尚未通过。交给本期独立监督子代理核对。",path)
            return []
        if not same:
            return [f"{name}尚未独立复核或版本已改变。处理缺项后重新 submit --stage {phase}。"]
        if any(older.get(k)!=v for k,v in payload.items()):
            return [f"{name}的项目、代理或版本与当前材料不匹配。"]
        if older.get("结论")!="通过" or older.get("问题")!=[]:
            return [f"{name}监督结论 {older.get('结论')}，不得进入下一阶段。{existing[-1]}  {str(older.get('问题',[]))[:350]}"]
        if checks:
            avproof.independent(d,phase,checks,older.get("独立音画"))
        expected=pending_from(existing[:-1])
        for field,keys in [("条款逐行依据",sections[phase]),("实查",tests),
                           ("疑点逐处复看",flags),("上次问题复查",expected)]:
            result=older.get(field)
            if not isinstance(result,dict) or set(result)!=set(keys):
                errors.append(f"{name} {field} 项目不完整或与本版不符。")
                continue
            absent=[k for k,v in result.items() if not detail(v)]
            if absent:
                errors.append(f"{name} {field} 缺少实查或复核依据。{'、'.join(absent[:6])}")
            filled=[v.strip() for v in result.values() if detail(v)]
            if (field!="条款逐行依据" and len(filled)!=len(set(filled))) or (
                field=="条款逐行依据" and len(filled)>1 and len(set(filled))==1):
                errors.append(f"{name} {field} 有完全相同的答复，需逐项核查。")
        if errors:
            return errors
        chained=fingerprint(older)
        if phase!=stage and not validated(existing[-1],older):
            return [f"{name}尚未执行成功的本版 check。请先联系原监督员并核实回信。"]
        if phase==stage and not submit and not validated(existing[-1],older):
            if readonly:
                return [f"{name}审单有结论，尚需联系原监督员，核实回信后执行 check --stage {phase}。"]
            # 这只表明对应版本的字段检查已完成，不是代理身份或观看证明。
            save_new(validation_path(existing[-1],older),{"已检查审单摘要":chained,"阶段":phase,"版本":older["版本"]})
    print("记录与当前材料相符。还须核对真实子代理的回信和实际成片，不能据此宣称看过。")
    return []
