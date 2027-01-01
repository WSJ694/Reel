"""分段呈现桌面要求，生成当期工作记录。只在调用时运行，空记录绝不表示已看。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
from pathlib import Path
import sys, re, json, hashlib, argparse, subprocess, datetime, shutil, uuid
import time
sys.path.insert(0, str(Path(__file__).resolve().parent))
import supervision as review
import avproof
import refbank
import phone_coverage as phone
import reference_library as library
import opening5

MASTER=FD.MASTER
REFS=library.ROOT
ADB=Path(shutil.which('adb') or FD.EXT/'iDroid/platform-tools/adb.exe')
CFG, NOTES = "本期来源.json", "本期核对.json"
CHUNK = 2400


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def pages():
    raw = MASTER.read_bytes()
    lines = raw.decode("utf-8-sig").splitlines()
    if not lines:
        raise ValueError("桌面制作要求为空，请核查文件")
    parts = []
    x, end = 0, len(lines)
    while x < end:
        y, count, boundary = x, 0, None
        while y < end and (y == x or count+len(lines[y])+1 <= CHUNK):
            if lines[y].startswith(("## ", "### ", "#### ")) and count >= CHUNK * .56:
                boundary = y
            count += len(lines[y])+1
            y += 1
        if y < end and boundary:
            y = boundary
        title = next((t.strip("# ") for t in lines[x:y] if t.startswith(("## ", "### "))), "制作要求续")
        parts.append((x+1, y, title, "\n".join(lines[x:y])))
        x = y
    return hashlib.sha256(raw).hexdigest(), parts


def media(path):
    if not shutil.which("ffprobe"):
        raise FileNotFoundError("找不到 ffprobe，请先核查本机视频工具")
    # 新拷入的文件可能短暂占用。失败后只重试一次，不据此认定素材已删。
    first = probe_once(path)
    if first is not None or not path.is_file():
        return first
    time.sleep(.25)
    return probe_once(path)


def probe_once(path):
    try:
        proc = subprocess.run(["ffprobe", "-v", "error", "-protocol_whitelist", "file,pipe",
            "-show_entries", "format=duration:stream=codec_type,codec_name,width,height,avg_frame_rate,r_frame_rate:stream_disposition=attached_pic",
            "-of", "json", "-i", str(path.resolve())], capture_output=True, timeout=35)
        data = json.loads(proc.stdout)
        streams = data.get("streams", [])
        track = next((s for s in streams if s.get("codec_type") == "video"
                      and not s.get("disposition", {}).get("attached_pic")), None)
        if proc.returncode or not track:
            return None
        return {"秒":data.get("format",{}).get("duration"), "有音轨":any(s["codec_type"]=="audio" for s in streams),
                "宽":track.get("width"), "高":track.get("height"), "编码":track.get("codec_name"),
                "平均帧率":track.get("avg_frame_rate"), "标称帧率":track.get("r_frame_rate")}
    except (ValueError, subprocess.TimeoutExpired, OSError):
        return None


def scan():
    matched, unverified, images = {}, [], []
    for f in library.files(REFS):
        name = f.relative_to(REFS).as_posix()
        if f.suffix.lower() in {".jpg",".jpeg",".bmp",".heic",".txt",".md",".pdf",".json",".srt",".ass",".docx",".zip",".ini",".db"}:
            images.append(name)
            continue
        try:
            key,stat = refbank.stable_probe(f,media)
            if not stat:
                unverified.append(name)
                continue
            if key not in matched:
                matched[key] = dict(stat, **{"相同文件":[]})
            matched[key]["相同文件"].append(name)
        except OSError as err:
            unverified.append(f"{name} ({err})")
    return matched, unverified, images


def device():
    if not ADB.is_file():
        return "未找到 adb，需核查。"
    try:
        r = subprocess.run([str(ADB), "devices", "-l"], capture_output=True, timeout=12)
        rows = r.stdout.decode(errors="replace").splitlines()
        online = [z for z in rows if re.search(r"\sdevice\s", z)]
        if len(online) == 1:
            return "检测到一台在线 设备。录屏前按型号、序列号复核。"
        return "未能唯一确认在线 设备。立即告知用户，检查 USB 连接和授权，可继续独立工作。"
    except (OSError, subprocess.TimeoutExpired):
        return "adb 检查失败，告知用户并排查设备。"


def inventory():
    src, bad, other = scan()
    log = library.tidy(REFS, src)
    if log["已回收"] or log["待核实"]:
        src, bad, other = scan()
    print(f'桌面参考库有 {len(src)} 个不同视频。回收 {len(log["已回收"])} 份，'
          f'暂未清理 {len(log["待核实"])} 份。')
    return src, bad, other, log


def refresh(d, cfg):
    """保留同一项目已看原件的笔记，替换或新增的片子必须重新学习。"""
    notes = load(d/NOTES)
    src, bad, other, log = inventory()
    if not src and cfg["本机视频"]:
        raise ValueError("原先的参考库现为空，保留原有记录。请先核实目录。")
    if bad and cfg["本机视频"].keys() - src.keys():
        raise ValueError("部分旧片暂时无法确认，已保留笔记。请核实并用 sources 复查。"+str(bad))
    changed = src != cfg["本机视频"]
    if not (changed or bad != cfg["未识别"] or other != cfg["其他文件"] or log["已回收"] or log["待核实"]):
        print("清单未变，保留本期观察并核对新的双审记录。")
        return
    backup = d/review.ROOT/("刷新前-"+uuid.uuid4().hex[:12])
    review.save_new(backup/CFG, cfg)
    review.save_new(backup/NOTES, notes)
    old = cfg["本机视频"]
    cfg.update(本机视频=src, 未识别=bad, 其他文件=other)
    cfg.setdefault("参考库整理", []).append(log)
    if changed:
        new = review.initial(cfg)["桌面参考"]
        for key in src.keys() & old.keys():
            previous = old[key]["相同文件"][0]
            current = src[key]["相同文件"][0]
            if previous in notes["桌面参考"]:
                new[current] = notes["桌面参考"][previous]
        notes["桌面参考"] = new
        if set(src)!=set(old):
            notes["本期取舍"]["桌面"] = ""
            notes["桌面应用"]=[x for x in notes.get("桌面应用",[]) if x.get("学习引用") in src]
        print("核对本期取舍并复审。新出现的内容编号由学习档案判定是否需补看", [src[k]["相同文件"][0] for k in src if k not in old])
    for name, obj in ((NOTES,notes),(CFG,cfg)):
        tmp = d/(uuid.uuid4().hex+".tmp")
        review.save_new(tmp,obj)
        tmp.replace(d/name)
    print("已保存刷新前快照。",backup)
    if bad:
        print("待核实",bad)


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(path, obj, new=False):
    with path.open("x" if new else "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def show(d, cfg, parts, n):
    if not 1 <= n <= len(parts):
        raise ValueError(f"段号可选 1 至 {len(parts)}")
    lo, hi, title, body = parts[n-1]
    print(f'桌面原文第 {n}/{len(parts)} 段 | 第 {lo}–{hi} 行 | {title}\n{body}')
    print(f'\n第 {n} 段结束。'+(f'下一段 read "{d}" {n+1}' if n<len(parts) else "已到文件末尾。"))
    sys.stdout.flush()
    cfg["已输出段号"] = sorted(set(cfg.get("已输出段号",[]))|{n})
    save(d/CFG, cfg)


def start(d, key, parts, live=False, ratio=None, draft=None, *, title=None, draft_name=None, selection=None, no_draft=False):
    review.output_for(ratio)  # 确认后才允许检查设备、扫描参考库和创建记录。
    if (d/CFG).exists() or (d/NOTES).exists():
        raise ValueError("该工作记录已存在。续做用 status 查看进度，新一期或重做请换一个新目录。")
    opening5.show()
    import story_tree
    if title is not None:title=story_tree.clean_title(title)
    selected=story_tree.select_source(draft,draft_name=draft_name,selection_id=selection,no_draft=no_draft)
    import video_memory
    print(video_memory.brief(),flush=True)
    print('先读禁止做清单、旧错、同类情况及失败路线。制作要求与真实纠错分开看。用 video_memory.py review 项目目录 查必核与按条件项，逐项写具体依据。')
    dev = device() if live else "本次未指定新录手机。是否用三维手机按内容判断，与 USB 连接无关。"
    print("开工检查。"+dev, flush=True)
    try:
        src, bad, other, log = inventory()
    except OSError as err:
        src, bad, other, log = {}, [str(err)], [], {"已回收":[], "待核实":[]}
    cfg = {"项目ID":uuid.uuid4().hex,"开始":datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
           "桌面文件":str(MASTER),"sha256":key,"总段数":len(parts),"已输出段号":[],
           "本机视频":src,"未识别":bad,"其他文件":other,"手机":dev,"新录手机":bool(live),"参考库整理":[log]}
    cfg["用户确认画幅"]=ratio
    cfg["剪法版本"]=3
    cfg["七课应用版本"]=1
    cfg["参赛复核版本"]=1
    cfg["MotionFace版本"]=1
    cfg["四库交付版本"]=1
    cfg["思路树版本"]=1
    cfg[opening5.VERSION]=1
    if selected:
        cfg["工作台草稿"]=selected["id"]
        if not draft:cfg["草稿自动关联"]=True
    if title is not None:cfg["初始选题名"]=title
    notes = review.initial(cfg)
    notes['项目ID']=cfg['项目ID']
    video_memory.start(cfg,notes)
    print("本期已选画幅",ratio,notes["交付规格"])
    import cycles_review
    cycles_review.init(notes)
    import motionface_use
    motionface_use.init(notes)
    import library_delivery
    library_delivery.init(notes)
    import production_logic
    production_logic.init(notes)
    opening5.init(notes)
    notes["口播设置"]={"有口播":None,"粗剪":[],"成片":[]}
    notes["七课应用"]={"用途与障碍":"","为什么这样选":"","动作与接力":"","字幕职责":"","解决和验证":"","工具实物":[]}
    import evolve
    evolve.start()
    notes["剪法"]=dict.fromkeys(["首个动作","接续方式","本期变化","动画风格","剪点依据","试剪取舍","下次验证"],"")
    notes["剪法"].update(dict.fromkeys(["构图配色","复刻对照","曲线路径","跨镜交接"],""))
    notes["制作分工"].update(dict.fromkeys(["Remotion","HyperFrames","Three.js"],""))
    notes["涉及手机"]=True if live else None
    d.mkdir(parents=True, exist_ok=True)
    save(d/CFG,cfg,True)
    save(d/NOTES,notes,True)
    story_tree.copy_draft(d,selected)
    story_tree.selected_project(d)
    print(f'本期记录 {d}\n桌面 {key[:12]}，{len(parts)} 段。找到 {len(src)} 个不同视频，'
          f'{len(bad)} 个待辨认，{len(other)} 个其他文件。')
    if bad:
        print("待核查", bad)
    print("请主创立即确认已启动本期唯一监督子代理，填写项目要求、监督子代理和是否涉及手机。")
    print("桌面全库为主，苹果官网多支宣传片为辅。按六阶段分析法学习和创新，先查相关创作经验。")
    print("Vibe Motion 动效优先。先读 references/动效实作.md，先复现再创新。Remotion + HyperFrames 实作，按参赛标准创作。读 references/制作技术栈.md、references/MotionFace.md 与 references/参赛与Cycles.md。简单三维 Three.js、复杂 Blender 建模，全部三维含手机经 Blender Cycles 终渲。填写参赛复核和本版三维实渲。Python 和 Muse 按需。粗剪和终审以 motionproof.py 实测，监督员查原工程与连续画面。")
    print("需要新人物时，先看用户原图与双排三视图。19 岁成年女性，黑长发上排、粉帽双辫下排。同一角色不混脸，原图定脸。")
    print("手机画面全程套入真实三维机身。镜头表标明同框数量，粗剪和成片按本版文件分别检查机身覆盖。")
    print(motionface_use.status(notes))
    print(library_delivery.status(notes))
    print("开工先查参考档案，仅补未完成的窗。每期重新判断用法并核对本期实物。参考库变化时用 sources 刷新。")
    print("先读 references/七课应用.md。用 video_lab.py 选动作与时码。口播设置填有无口播、粗剪和成片各自的 [[起秒,止秒],…] 或对齐过的 SRT 路径。导出后用 voice_match.py check，偏响目标约 −9.4 LUFS，真峰值 ≤ −1 dBTP。")
    show(d,cfg,parts,1)
    story_tree.sync(d)
    # Only a formal start with a fresh project and confirmed ratio reaches this point.
    try:
        import reel_cut
        reel_cut.activate(d,create=True)
    except (OSError,ValueError,KeyError,ImportError) as e:
        print('本期记录已保存，剪辑台待核对。',e)


def summary(d, cfg, parts):
    todo = sorted(set(range(1,len(parts)+1))-set(cfg["已输出段号"]))
    print("已输出", cfg["已输出段号"], "未输出", todo,
          "。输出原文不等于已理解，扫描文件不等于已观看。")
    return todo


def written(x):
    return review.detail(x)


def phone_check(d,notes,stage="final"):
    """先检查决策和时间表，送审实物另按实际显示帧检查。"""
    try:
        if stage in ("study","plan"):
            phone.plan(notes,stage)
        else:
            phone.spans(notes,stage)
    except (ValueError,TypeError,KeyError,AttributeError) as err:
        return [str(err)]
    return []


def coverage(d,cfg,stage):
    """本版单独复查，不生成、修改或批准任何审单。"""
    if stage not in ("rough","final"):
        raise ValueError("机身覆盖只用 --stage rough 或 --stage final。")
    notes=load(d/NOTES)
    if cfg.get("新录手机") and notes.get("涉及手机") is False:
        raise ValueError("本期新录手机与“不涉及手机”矛盾。")
    if not phone.plan(notes,stage):
        print("本期明确要求平面，须由监督员核对原句。" if notes.get("涉及手机") else "无手机内容，不添加机身。")
        return 0
    clip=phone.local(d,notes.get(review.LABEL[stage],{}).get("文件"),review.LABEL[stage]+"视频")
    result,flags=phone.verify(d,notes,stage,clip)
    print("已核查",len(result["实渲层依据"]),"个实渲区间。以下各项由监督员对照实际视频复看，不代表通过。")
    for f in flags:print("复看 ·",f)
    return 0


def resume(d,cfg,parts,current=True):
    """仅汇报已存状态，不提交审单、不写检查标记、不整理或改动参考库。"""
    opening5.show()
    notes=load(d/NOTES)
    if not opening5.enabled(cfg,notes):
        print("旧项目保留原审单。确认续做后由主创用 opening5.init(notes) 补开场五秒空表，按实填写，从分镜起重新复核。")
    if cfg.get("项目ID"):
        import story_tree
        story_tree.selected_project(d)
    import video_memory
    print(video_memory.brief())
    if cfg.get("长期记忆版本"):video_memory.report(notes,cfg)
    print("本期记录",d)
    if (d/"制作思路树.json").is_file():
        import story_tree
        print("续做先读本期思路树",d/"制作思路树.md")
        b=story_tree.read(d/"制作思路树.json")
        if b.get("id")=="job-"+cfg["项目ID"]:print("上次记录",b["status"],"下一步",b["next"])
    print("原监督员记录",notes.get("监督子代理") or "尚未填写","。继续工作前恢复联系并核实本人回信。")
    if cfg.get("MotionFace版本"):
        import motionface_use
        print(motionface_use.status(notes))
    if cfg.get("四库交付版本"):
        import library_delivery
        print(library_delivery.status(notes))
    print("涉及手机",notes.get("涉及手机"),"。所有手机画面须逐台全程贴屏，粗剪和成片分开验收。")
    try:
        w,h,rate=review.target(notes)
        print("本期目标",f"{w}×{h}",rate or "可变","帧/秒。")
    except ValueError as err:
        print("核实交付规格",err)
    todos=summary(d,cfg,parts) if current else ["版本变化"]
    if not current:
        print("桌面要求已更新，原段号和旧审单不能代表最新版。请保留原目录，按新版本核对后续做。")
    try:
        now,bad,_=scan()
        moved=now!=cfg.get("本机视频") or bool(bad)
        if moved:print("参考库已变化或存在未识别文件。先核对当前版本，再用 sources 刷新并补看。")
    except OSError as err:
        print("未核实参考库",err)
        moved=True
    missing=review.study(cfg,notes)+phone_check(d,notes,"study")
    if missing:print("学习记录缺项",len(missing),"项。","；".join(missing[:4]))
    stop=bool(todos or moved or missing)
    stage="study" if stop else None
    last=None
    for phase in review.STAGES:
        files=sorted((d/review.ROOT/phase).glob("????-*.json"))
        if not files:
            print(review.LABEL[phase],"未送审。")
            if stage is None:stage=phase
            stop=True
            continue
        t=review.read(files[-1])
        print(review.LABEL[phase],files[-1].name,"存档结论",t.get("结论","缺失"))
        for item in review.pending_from(files):
            print("未关闭意见 ·",item[:360])
        if not stop:
            last=phase
            if t.get("结论")!="通过" or not review.validated(files[-1],t):
                stop=True
                stage=phase
    if last:
        # gate 总是从学习阶段开始重查整个依赖链，仅检查一次最近连续版本。
        try:
            errors=phone_check(d,notes,last)
            if not errors:
                errors=review.gate(d,cfg,notes,MASTER,last,False,media,readonly=True)
            if errors:
                print("须核实 ·",errors[0])
                stage=next((p for p in review.STAGES if errors[0].startswith(review.LABEL[p])),last)
        except (OSError,TypeError,KeyError,ValueError) as err:
            print("存档引用的实际材料不能确认。",err)
            stage=last
    print("优先核对",review.LABEL[stage] if stage else "各阶段存档和原监督员实际回信",
          "。status 仅显示记录，不代签、不视作已观看。")
    return 0


def audit(d,cfg,parts,stage,submit=False):
    missing = []
    if summary(d,cfg,parts):
        missing.append("有尚未输出的桌面制作要求。")
    notes = load(d/NOTES)
    if cfg.get("长期记忆版本"):
        import video_memory
        try:video_memory.evidence(notes,review.LABEL[stage],cfg=cfg)
        except (ValueError,OSError) as err:missing.insert(0,str(err))
    if cfg.get("MotionFace版本"):
        import motionface_use
        try:motionface_use.evidence(d,notes,"study")
        except ValueError as err:missing.insert(0,str(err))
    if cfg.get("四库交付版本"):
        import library_delivery
        try:library_delivery.evidence(d,notes,"study")
        except (OSError,ValueError,TypeError,KeyError) as err:
            if str(err) not in missing:missing.insert(0,str(err))
    missing.extend(phone_check(d,notes,stage))
    if cfg.get("新录手机") and notes.get("涉及手机") is False:
        missing.append("开工要求新录手机却填为无关。按本期范围纠正设备和手机判断。")
    try:
        now, unknown, _ = scan()
        if now != cfg["本机视频"]:
            missing.append("本期参考片有新增、替换或改名。运行 sources 刷新，核对变化并补看新增内容。")
        if unknown:
            missing.append("需辨认或补齐的文件："+str(unknown))
    except OSError as err:
        missing.append(str(err))
    import evolve
    missing.extend(evolve.audit(cfg,notes,stage))
    missing.extend(review.study(cfg,notes))
    if not (d/"音画实查"/"study").is_dir():
        missing.insert(0,"缺当期苹果或选题音画实查。技术清单不能代替逐窗看听。")
    def record(key, required):
        entries = notes.get(key,{})
        absent = [k for k in required if not written(entries.get(k))]
        if absent:
            missing.append(key+"缺少具体记录。"+ "、".join(absent))
        filled=[v.strip() for v in entries.values() if written(v)]
        if len(filled)!=len(set(filled)):
            missing.append(key+"中有相同答复，请逐项核实。")
    record("本期取舍",["桌面","苹果"])
    if stage!="study":
        shots = notes.get("镜头",[])
        if not shots:
            missing.append("尚未记录镜头。")
        try:
            review.timeline(shots)
            import lesson
            lesson.check(notes,"plan")
            import muse
            for flag in muse.plan(notes):
                print("须监督员复核素材与分工。",flag)
        except ValueError as e:
            missing.append(str(e))
        for n,s in enumerate(shots,1):
            if not all(written(s.get(k)) for k in ("画面变化","拍法","声音")):
                missing.append(f"第 {n} 镜缺少画面变化、拍法或声音安排。")
        for flag in review.plan_flags(shots):
            print("须监督员逐段判定并留依据。",flag)
    if stage=="final":
        record("复核",["静音连看","配音与音效","重复段处理","导出通看和关键帧","方法复盘"])
    if not missing:
        try:
            missing.extend(review.gate(d,cfg,notes,MASTER,stage,submit,media))
        except (ValueError,OSError) as err:
            missing.append(str(err))
    if missing:
        import story_tree
        story_tree.sync(d,review.LABEL[stage]+'待核对',' / '.join(map(str,missing[:3]))[:640])
        for x in missing[:12]:
            print("待核对 ·",x)
        if len(missing)>12:
            print("另有",len(missing)-12,"项未通过，请逐轮纠正。")
        print("未通过本阶段检查，立即修正并让监督员复核。")
        return 2
    import story_tree
    if submit:
        story_tree.sync(d,review.LABEL[stage]+'已送审','等待原监督员独立复核并核实回信')
    else:
        story_tree.sync(d,review.LABEL[stage]+'记录检查通过','核实独立监督员回信及本版实物，结构检查不代替验收')
    if stage=="final" and not submit:
        evolve.remember(cfg,notes)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["index","opening","start","media","dedupe","sources","read","status","coverage","submit","check","device"])
    parser.add_argument("--ratio",choices=tuple(review.SIZES),help="仅限 start。等用户明确确认本期竖版 3:4 或横版 4:3 后填写，无默认值。")
    parser.add_argument("--title",help="仅限 start。填本期明确的选题名，不改原草稿。")
    material=parser.add_mutually_exclusive_group()
    material.add_argument("--draft-name",help="主创核准的唯一草稿原名")
    material.add_argument("--selection",help="已核实属于本期的精确选材标识")
    material.add_argument("--no-draft",action="store_true",help="本期明确不沿用工作台草稿")
    material.add_argument("--draft",help="仅限 start。本人明确指定本期工作台草稿时传入其准确编号。")
    parser.add_argument("--live-phone",action="store_true",help="本期确需现场录制手机操作时检查连接")
    parser.add_argument("work",type=Path,nargs="?")
    parser.add_argument("number",nargs="?",type=int)
    parser.add_argument("--stage",choices=review.STAGES,default="final")
    args = parser.parse_args()
    if args.action!="start" and args.title is not None:parser.error("--title 仅用于 start。")
    if args.action!="start" and any((args.draft,args.draft_name,args.no_draft,args.selection)):parser.error("关联草稿的参数仅用于 start。")
    if args.action=="start" and args.ratio is None:
        parser.error(review.ASK_RATIO)
    if args.action!="start" and args.ratio is not None:
        parser.error("--ratio 只用于 start，续做按本期已确认的画幅核对。")
    if args.action=="opening":
        if args.work or args.number is not None or args.live_phone:
            parser.error("opening 只读开场与视觉锚点原文，无需项目目录、段号或录机参数。")
        opening5.show()
        return
    if args.action=="device":
        print(device())
        return
    if args.action=="dedupe":
        if args.work or args.number is not None:
            parser.error("dedupe 仅用于桌面参考视频，不接收其他目录或文件。")
        _, bad, _, log = inventory()
        if bad:
            print("无法确认的视频，保留原件",bad)
        return 2 if log["待核实"] else 0
    key, parts = pages()
    if args.action == "index":
        print(MASTER,key[:12])
        for i,(lo,hi,name,_) in enumerate(parts,1):
            print(f"{i:02} {lo:4}-{hi:<4} {name}")
        return
    if not args.work:
        parser.error("请给出本期专用工作目录")
    d = args.work.resolve()
    if args.action=="start":
        start(d,key,parts,args.live_phone,args.ratio,args.draft,title=args.title,draft_name=args.draft_name,selection=args.selection,no_draft=args.no_draft)
        avproof.catalog(d,"study",True,fresh=True)
        return
    import story_tree
    if args.action in ("sources","media","submit","check","coverage") and (d/CFG).exists() and load(d/CFG).get("项目ID"):
        story_tree.selected_project(d)
    if args.action=="coverage":
        # 局部镜头核查只读核对表，不触发全片开工，也不整理参考库。
        return coverage(d,load(d/CFG) if (d/CFG).is_file() else {},args.stage)
    cfg = load(d/CFG)
    if cfg.get('思路树版本') and load(d/NOTES).get('项目ID')!=cfg.get('项目ID'):raise ValueError('本期来源与核对文件的项目编号不同，请查错期。')
    if args.action=="status":
        return resume(d,cfg,parts,cfg["sha256"]==key)
    if cfg["sha256"] != key:
        raise ValueError("桌面要求已更新，原段号失效。另开目录重新分段，保留先前记录，核对变化后再继续。")
    if args.action=="sources":
        refresh(d,cfg)
        story_tree.sync(d,"来源已刷新","核实变化的内容和学习档案")
        avproof.catalog(d,"study",True,fresh=True)
    elif args.action=="media":
        story_tree.sync(d)
        avproof.catalog(d,args.stage,True)
    elif args.action=="read":
        if not args.number:
            parser.error("请给出要读的段号")
        show(d,cfg,parts,args.number)
        story_tree.sync(d)
    else:
        try:return audit(d,cfg,parts,args.stage,args.action=="submit")
        except (OSError,ValueError,KeyError,TypeError,AttributeError) as e:
            story_tree.sync(d,review.LABEL[args.stage]+'检查中断',str(e)[:400])
            raise


if __name__=="__main__":
    try:
        sys.exit(main())
    except (OSError,ValueError,TypeError,KeyError,AttributeError) as err:
        sys.exit("无法完成核对，请检查路径、记录格式或桌面源文件。"+str(err))
