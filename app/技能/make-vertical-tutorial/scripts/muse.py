"""Muse 英文提示词和原片验收。由助手通过本机客户端提交，脚本只在本地检查和归档。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
from pathlib import Path
from fractions import Fraction
import argparse, hashlib, json, math, re, shutil, subprocess, sys
import supervision as sv

LIB=FD.STATE/'个人参考/video-characters'
# 早于用户定角的连通性测试不能混入正式项目。核验和存档仍允许。
TRIAL=None

def catalog_data():
    try:
        data=sv.read(LIB/"角色索引.json")
        if not isinstance(data,dict) or not isinstance(data.get("角色"),dict) or data.get("默认") not in data["角色"] or not data.get("人物设定"):
            raise ValueError
    except (OSError,ValueError,TypeError):
        raise ValueError("请先恢复并核实角色索引及原图。"+str(LIB)) from None
    return data

def reference(name):
    """校验用户保留的原图和配套三视图。只读，绝不上传。"""
    catalog=catalog_data()
    entries=catalog["角色"]
    if not isinstance(name,str) or name not in entries or not name or Path(name).name!=name:
        raise ValueError("请按本期选用角色并登记黑长发或粉帽双辫。其他人物须核对本期明确要求。")
    entry=entries[name]
    files={}
    def take(p,sha):
        if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to(LIB.resolve()) or sv.digest(p)!=sha:
            raise ValueError("人物参考缺失或已改变，请重新打开并核实原图。"+str(p))
        files[str(p.relative_to(LIB))]=sha
    originals=entry.get("原图",{})
    if not originals:raise ValueError("角色缺少定脸原图。")
    for filename,sha in originals.items():
        if Path(filename).name!=filename:raise ValueError("定脸原图不在该角色目录中。")
        take(LIB/name/filename,sha)
    board=entry.get("配套三视图")
    if board:
        take(LIB/board["文件"],board["SHA256"])
    elif "三视图.jpg" not in originals:
        raise ValueError("没有当前角色的配套三视图。请根据其本人原图补齐，禁止借用另一角色的视角。")
    return {"角色":name,"设定":catalog["人物设定"],"参照":entry["依据"],"三视图位置":board["行"] if board else "单排","原图及三视图":files}

def refs(name=None):
    catalog=catalog_data()
    print("本机原图目录",LIB,"默认",catalog["默认"])
    for role in ([name] if name else catalog["角色"]):
        print(json.dumps(reference(role),ensure_ascii=False,indent=2))
    print("已核对文件。请实际打开所选人物的原图并对照对应视图。读取摘要不能代替看图。")

def casting(notes,item):
    kind=item.get("类型","人物")
    ex=item.get("人物例外原话")
    prompt=english(item.get("英文提示词"))
    if kind=="环境":
        if ex or item.get("角色") or re.search(r"\b(?:a|an|one|the)\s+(?:[\w-]+\s+){0,7}(?:woman|man|actress|actor)\b",prompt,re.I):
            raise ValueError("请区分无人环境与实际人物镜头，不能把演员登记为环境。")
        return {"类型":"环境"}
    if kind!="人物":raise ValueError("Muse 镜头类型应为人物或环境。")
    if ex:
        if not (sv.detail(ex) and sv.quoted(notes,ex)):raise ValueError("偏离默认角色须对照本期用户原话。")
        return {"类型":"人物","人物例外原话":ex}
    ref=reference(item.get("角色"))
    if not (re.search(r"\b(?:19|nineteen)[ -]+years?[ -]+old\b|\baged? +(?:19|nineteen)\b",prompt,re.I)
            and re.search(r"\b(?:woman|female)\b",prompt,re.I)):
        raise ValueError("英文提示词请明确本期默认人物为 19 岁成年女性。")
    if re.search(r"\b(?:thirties|forties|fifties|middle[- ]aged|short dark bob)\b",prompt,re.I):
        raise ValueError("不要沿用先前的中年或短发测试角色。")
    if ref["角色"]=="黑长发":
        ok=(re.search(r"\b(?:black|dark|raven|ebony)\b",prompt,re.I)
            and re.search(r"\b(?:barrette|hair[ -]?clip|pearl[ -]?clip|hairpin)\b",prompt,re.I))
    else:
        ok=(re.search(r"\bbraids?\b",prompt,re.I) and re.search(r"\b(?:hat|cap)\b",prompt,re.I)
            and re.search(r"\b(?:pink|blush|rose)\b",prompt,re.I))
    if not ok:raise ValueError("英文提示词要描述选定造型的辨识细节。请对照原图核实发色、珍珠发夹或粉帽双辫。")
    return {"类型":"人物",**ref}

def english(value):
    if not isinstance(value,str) or not re.search(r"[a-zA-Z]",value) or re.search(r"[\u3400-\u9fff]",value):
        raise ValueError("请在本机拟好 Muse 英文提示词。中文口播、界面文案和字幕留在后期。")
    if not sv.detail(value) or not re.search(r"[A-Za-z]+\s+[A-Za-z]+",value):
        raise ValueError("需要完整的英文镜头提示词。")
    return value.strip()

def read_prompt(p):
    return english(p.read_text(encoding="utf-8-sig"))

def check():
    if sys.platform=="win32":
        # 仅查询应用注册状态，不访问账号、会话、网络或应用数据。
        cmd="Get-AppxPackage -Name 'Facebook.Muse' | Select-Object Name,Version,Status | ConvertTo-Json -Compress"
        r=subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-Command",cmd],
                         capture_output=True,timeout=35)
        data=json.loads(r.stdout) if r.stdout.strip() and not r.returncode else {}
        if data.get("Name")=="Facebook.Muse":print("检测到本机客户端",data["Name"],data.get("Version"))
        else:print("未从当前用户的应用登记中找到 Facebook.Muse。请通过电脑操作核对实际安装。")
    else:print("当前环境非 Windows，需核对可用的 Muse 客户端。")
    print("本地媒体检查工具", {k:shutil.which(k) is not None for k in ("ffprobe","ffmpeg")})
    print("人物原图和三视图用 refs 按角色检查。")
    print("客户端存在不表示账号已登录或生成成功。由助手通过电脑操作查看“视频 → 创建视频”，不调用未公开接口。")

def probe(path):
    args=["ffprobe","-v","error","-protocol_whitelist","file,pipe",
          "-show_entries","format=duration:stream=index,width,height,codec_type,codec_name,duration,avg_frame_rate,nb_frames:stream_disposition=attached_pic:stream_side_data=rotation",
          "-of","json","-i",str(path)]
    try:
        raw=json.loads(subprocess.run(args,capture_output=True,check=True,timeout=80).stdout)
        streams=raw['streams']
        main=next(s for s in streams if s.get("codec_type")=="video" and not s.get("disposition",{}).get("attached_pic"))
        w,h=main["width"],main["height"]
        if any(abs(int(x.get("rotation",0)))%180==90 for x in main.get("side_data_list",[])):w,h=h,w
        dur=float(main.get("duration",raw.get("format",{}).get("duration")))
        fps=Fraction(main["avg_frame_rate"])
        if w<=0 or h<=0 or fps<=0 or dur<=0 or not math.isfinite(dur):raise ValueError
        return {"宽":w,"高":h,"画幅":str(Fraction(w,h)),"平均帧率":str(fps),"秒":dur,
                "编码":main["codec_name"],"有音轨":any(s.get("codec_type")=="audio" for s in streams)}
    except (OSError,subprocess.SubprocessError,StopIteration,TypeError,ValueError,KeyError,ZeroDivisionError):
        raise ValueError(f"无法读取有效视频流或源参数。{path.name}") from None

def decode(path):
    cmd=["ffmpeg","-hide_banner","-nostdin","-v","error","-xerror","-protocol_whitelist","file,pipe",
         "-i",str(path),"-map","0:V:0","-map","0:a?","-fps_mode","passthrough",
         "-progress","pipe:1","-nostats","-f","null","-"]
    try:
        result=subprocess.run(cmd,capture_output=True,check=True,timeout=600)
    except (OSError,subprocess.SubprocessError):
        raise ValueError("原片未能完整解码，请核实本次下载。") from None
    frames=re.findall(rb"(?m)^frame=\s*(\d+)",result.stdout)
    if not frames or int(frames[-1])<=1 or b"progress=end" not in result.stdout:
        raise ValueError("没有可核查的动态视频序列，不能只交封面、静帧或任务预览。")
    return int(frames[-1])

def ingest(src,prompt,out):
    src=src.resolve()
    out=out.resolve()
    if out.exists():raise ValueError("归档目录已存在，保留原有素材并选择新版本目录。")
    if not src.is_file() or src.suffix.lower() not in (".mp4",".mov",".m4v",".webm",".mkv",".avi"):
        raise ValueError("需要已下载完毕的本地视频文件。")
    text=read_prompt(prompt)
    start=sv.digest(src)
    params=probe(src)
    frames=decode(src)
    out.mkdir(parents=True,exist_ok=False)
    target=out/("原片"+src.suffix.lower())
    with src.open("rb") as f,target.open("xb") as w:shutil.copyfileobj(f,w)
    if sv.digest(target)!=start or sv.digest(src)!=start:raise ValueError("下载文件仍在变化，核对完毕后用新目录重试。")
    with (out/"prompt.txt").open("x",encoding="utf8") as f:f.write(text+"\n")
    record={"来源":"Muse","文件":target.name,"SHA256":start,"英文提示词":text,"源参数":params,"解码帧数":frames}
    sv.save_new(out/"素材.json",record)
    print("本地归档",out/"素材.json")
    print("实际视频",params,"完整解码",frames,"帧。仍需对照 Muse 中的任务和实际原片检查人物、画面与动作。")
    return record

def asset(path,expected):
    r=sv.read(path)
    if r.get("来源")!="Muse" or r.get("英文提示词")!=expected or read_prompt(path.parent/"prompt.txt")!=expected:
        raise ValueError("本期英文提示词、提交版本与下载记录不一致。")
    f=r.get("文件","")
    if not f or Path(f).name!=f:
        raise ValueError("请使用本次归档文件夹中的原片。")
    src=(path.parent/f).resolve()
    if not src.is_file() or src.parent!=path.parent.resolve() or sv.digest(src)!=r.get("SHA256"):
        raise ValueError("Muse 原片缺失或同名文件发生变化。")
    if r.get("源参数")!=probe(src) or type(r.get("解码帧数")) is not int or r["解码帧数"]<2:
        raise ValueError("Muse 原片参数不匹配，请对照实际视频重新核对。")
    return {"原片":str(src),"原片摘要":r["SHA256"],"记录摘要":sv.digest(path),"源参数":r["源参数"]}

def plan_data(notes):
    data=notes.get("Muse素材") or {}
    if not isinstance(data,dict):raise ValueError("Muse素材应按镜头编号登记。")
    if any(not isinstance(v,dict) for v in data.values()):raise ValueError("请按编号登记 Muse 素材对象。")
    return {k:{"英文提示词":english(v.get("英文提示词")),"角色依据":casting(notes,v),
               "人物编号":v.get("人物编号","主角")} for k,v in data.items()}

def plan(notes):
    """按本期项目记录检查，最终判断仍由独立监督员作出。"""
    roles=notes.get("制作分工",{})
    if not isinstance(roles,dict) or not all(sv.detail(roles.get(k)) for k in ("Python","Blender","Muse")):
        raise ValueError("请主创写明制作分工中 Python、Blender、Muse 的本期用途或无需使用的具体原因。")
    prompts=plan_data(notes)
    people={}
    seen=set()
    flags=[]
    for i,s in enumerate(notes.get("镜头",[]),1):
        code=s.get("Muse镜头")
        if not code:
            if s.get("人物来源") in ("Muse","生成","Muse生成") or re.search(
                r"人物(?:转头|走|出镜|侧脸|表演|微笑|抬眼|特写)|演员|女主角|男主角|(?:成年|年轻|中年)(?:男子|女子|男人|女人|男性|女性)|Muse(?:生成|人物)",
                str(s.get("画面变化",""))+" "+str(s.get("拍法","")),re.I):
                if not sv.detail(s.get("人物来源")):
                    raise ValueError(f"第 {i} 镜涉及人物，请登记实际 Muse镜头，使用既有素材时写清人物来源。")
                if s.get("人物来源") in ("Muse","生成","Muse生成"):
                    raise ValueError(f"第 {i} 镜缺 Muse镜头 编号。")
                flags.append(f"第 {i} 镜确认现有人物素材及授权来源")
            continue
        if not isinstance(code,str) or code not in prompts:
            raise ValueError(f"第 {i} 镜请先按编号登记 Muse素材 和英文提示词。")
        spec=prompts[code]["角色依据"]
        if "角色" in spec:
            person=prompts[code]["人物编号"]
            if not isinstance(person,str) or not person.strip():
                raise ValueError("请填写有效的人物编号。")
            if people.setdefault(person,spec["角色"])!=spec["角色"]:
                raise ValueError(f"第 {i} 镜同一人物混用了两套原图。请按角色分开核实。")
            flags.append(f"第 {i} 镜核查{person}所选的{spec['角色']}原图和三视图，逐一比对脸型、服装和视角。")
        elif spec.get("人物例外原话"):
            flags.append(f"第 {i} 镜核实用户本期指定的其他角色与所引原话。")
        if not sv.detail(s.get("合成衔接")):raise ValueError(f"第 {i} 镜需要说明人物视线、构图或生成素材如何接入前后画面。")
        seen.add(code)
        flags.append(f"第 {i} 镜 Muse {code} 核对英文提示词、合成留位和镜头用途")
    if not seen and re.search(r"(?:用|由|调|直接)\s*Muse\s*(?:生成|制作|拍)|Muse\s*人物",str(notes.get("项目要求","")),re.I):
        flags.append("用户提到 Muse，分镜却没有生成片段，须核对本期意图、实际素材和未使用原因")
    if set(prompts)-seen:raise ValueError("Muse素材中有未关联分镜的记录。候选方案单独保存，仅登记实际选用版本。")
    return flags

def facts(d,notes,phase):
    records={}
    flags=[]
    seen=set()
    for i,s in enumerate(notes.get("镜头",[]),1):
        name=s.get("Muse镜头")
        if not name:continue
        item=notes.get("Muse素材",{}).get(name,{})
        use=item.get("素材记录")
        if not isinstance(use,str) or not use.strip():
            raise ValueError(f"第 {i} 镜缺 Muse 下载原片与素材记录，不能仅凭提示词或预览送审。")
        if name not in records:
            path=(d/use).resolve()
            if not path.is_file():raise ValueError(f"第 {i} 镜的 Muse 素材记录不可用。")
            records[name]=asset(path,english(item.get("英文提示词")))
            if records[name]["原片摘要"]==TRIAL:raise ValueError("初次连通测试不是本期人物原片，不能用于成片。")
            src=casting(notes,item)
            records[name]["角色依据"]=src
            if src["类型"]=="人物":
                mode=item.get("参考方式")
                if mode not in ("本地对照","附图参考","参考首帧"):
                    raise ValueError("请如实登记人物参考方式。本地对照、附图参考或参考首帧。")
                actual=item.get("参考说明")
                if not sv.detail(actual):raise ValueError("请记录实际选图、传图情况及逐镜比对结果。")
                records[name].update({"参考方式":mode,"参考说明":actual})
                if mode=="本地对照":
                    flags.append(f"第 {i} 镜只作本地对照，不声称已上传参考或锁定身份，复核相貌是否可用。")
                else:
                    flags.append(f"第 {i} 镜核实参考图授权、实际使用方式与人物稳定性。")
        p=records[name]["源参数"]
        offset=s.get("Muse源起秒",0)
        if not sv.number(offset) or offset<0 or offset>=p["秒"]:
            raise ValueError(f"第 {i} 镜 Muse 源起秒不在下载片段内。")
        if s["止秒"]-s["起秒"]>p["秒"]-offset+.002 and not sv.detail(s.get("时间处理")):
            raise ValueError(f"第 {i} 镜比可用原片长，标清使用区间或实际时间处理并复看动作，不能用短循环补时长。")
        if records[name]["原片摘要"] in seen:
            flags.append(f"第 {i} 镜复用同一原片，核查是否无意重复动作或补时长")
        seen.add(records[name]["原片摘要"])
        flags.append(f"{sv.LABEL[phase]}第 {i} 镜 {s['起秒']}–{s['止秒']} 秒对照 Muse {name} 的表情、动作、遮挡与声画接续，区分原生帧率与输出")
    return records,flags

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="action",required=True)
    sub.add_parser("check",help="查看本机安装情况，不发送任何内容")
    who=sub.add_parser("refs",help="本地核对用户原图和三视图，不发送任何内容")
    who.add_argument("--role",help="黑长发或粉帽双辫")
    get=sub.add_parser("ingest",help="核对并复制原片和英文提示词，不替换旧文件")
    get.add_argument("--video",type=Path,required=True)
    get.add_argument("--prompt",type=Path,required=True)
    get.add_argument("--out",type=Path,required=True)
    inspect=sub.add_parser("verify",help="复核已下载素材")
    inspect.add_argument("record",type=Path)
    opts=parser.parse_args()
    if opts.action=="check":check()
    elif opts.action=="refs":refs(opts.role)
    elif opts.action=="ingest":ingest(opts.video,opts.prompt,opts.out)
    else:
        p=opts.record.resolve()
        print(asset(p,read_prompt(p.parent/"prompt.txt")))
if __name__=="__main__":
    try:main()
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as error:
        sys.exit("Muse 核对未完成。"+str(error))
