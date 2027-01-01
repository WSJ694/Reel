"""每次开工前从原件重读。仅联查开场记录和现有证据，不推断观众反应或代理结论。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import hashlib
from pathlib import Path

MANUAL = Path(__file__).resolve().parents[1] / "references" / "开场五秒.md"
KEY = "开场五秒"
VERSION = KEY + "版本"
LABELS = ("分镜", "粗剪", "成片")
COMMON = ("抓人理由", "首屏与关键变化", "模板或制作取舍", "口播优化或留白", "接入正文")
OBSERVATIONS = ("静音观察", "只听观察", "原速合看")


def manual():
    raw = MANUAL.read_bytes()
    body = raw.decode("utf-8-sig")
    if not body.strip():
        raise ValueError("开场五秒手册为空，请恢复原件并重新读取。")
    return body, hashlib.sha256(raw).hexdigest()


def show():
    body, digest = manual()
    print("【每次开工前重读】", MANUAL, digest[:12])
    print(body.replace("\r\n", "\n"))
    path = MANUAL.with_name("锚点与模板.md")
    raw = path.read_bytes()
    anchors = raw.decode("utf-8-sig")
    if not anchors.strip():
        raise ValueError("视觉锚点手册为空，请恢复原件并重新读取。")
    print("【开场五秒原文结束】")
    print("【每次开工前重读 · 全片禁止硬切】", path, hashlib.sha256(raw).hexdigest()[:12])
    print(anchors.replace("\r\n", "\n"))
    print("【锚点与模板原文结束】以上为原文输出，不证明已阅读或已审看。截断时单独运行 guide.py opening 补读。", flush=True)


def init(notes):
    """由主创补空表，幂等且不填任何结论。"""
    for label in LABELS:
        rec = notes.setdefault(label, {}).setdefault(KEY, {})
        for field in COMMON + ("首句原文",) + (() if label == "分镜" else OBSERVATIONS):
            rec.setdefault(field, "")
        rec.setdefault("关键秒", None)


def enabled(cfg, notes):
    # 不改变只含旧字段的历史审单。正式续做补表后从分镜起重新送审。
    return VERSION in cfg or any(isinstance(notes.get(k), dict) and KEY in notes[k] for k in LABELS)


def tests(phase):
    if phase == "plan":
        return [
            "开场五秒 · 首屏和关键变化给谁看，为什么值得继续看？核对分镜、选用模板或制作取舍和接入正文的锚点。",
            "开场五秒 · 试读首句，核实重音、停顿与动作配合。若留白，靠什么传达信息？",
        ]
    if phase in ("rough", "final"):
        label = "动态粗剪" if phase == "rough" else "最终交付文件"
        return [
            f"开场五秒 · 静音独立看{label}，按时码说清首屏、关键变化和继续看的具体理由。核对模板或制作效果与衔接。",
            f"开场五秒 · 单听再按原速合看{label}，核对首句或留白、声画落点及正文能否兑现。吸引力不足退回重做。",
        ]
    return []


def evidence(notes, phase, resources):
    """取当前阶段已有的镜头、口播和视频信息。时间区间含起点，不含终点。"""
    import supervision as sv
    import production_logic as logic
    label = sv.LABEL[phase]

    def need(ok, message):
        if not ok:
            raise ValueError(label + " · 开场五秒 · " + message)

    entry = notes.get(label, {})
    rec = entry.get(KEY) if isinstance(entry, dict) else None
    need(isinstance(rec, dict), "缺本阶段记录。由主创用 opening5.init(notes) 补空表后按实填写。")
    shots = notes.get("镜头")
    need(isinstance(shots, list) and shots, "请先核对本期镜头表。")
    end = min(5, sv.timeline(shots))
    if phase != "plan":
        end = min(end, float(resources["参数"]["秒"]))
    at = rec.get("关键秒")
    need(sv.number(at) and 0 <= at < end, f"关键秒应从 0 开始且小于 {end:g} 秒。")
    fields = COMMON + (() if phase == "plan" else OBSERVATIONS)
    missing = [k for k in fields if not logic.concrete(rec.get(k))]
    need(not missing, "请具体填写" + "、".join(missing) + "。")
    need(len({rec[k].strip() for k in fields}) == len(fields), "请按各项分别说明，不能重复同一答复。")
    sentence = rec.get("首句原文")
    need(isinstance(sentence, str), "开场有口播填首句原文，留白填空字符串。")
    sentence = sentence.strip()
    need(not sentence or sentence.casefold() not in sv.EMPTY | {"无口播", "留白", "待定"}, "请核准首句原文，无口播留空。")
    if (notes.get("口播设置") or {}).get("有口播") is False:
        need(not sentence, "无口播却填了首句，请核对本期声音安排。")
    proof = {
        "手册SHA256": manual()[1],
        "记录": rec,
        "起秒": 0,
        "止秒": end,
        "镜号": [i for i, s in enumerate(shots, 1) if s["起秒"] < end],
    }
    # 从已核对的本版台词区间取交集，全片有口播不等于开场有口播。
    if phase != "plan" and "口播对照" in resources:
        ranges = resources["口播对照"].get("口播区间", [])
        part = [[a, min(b, end)] for a, b in ranges if a < end and b > 0]
        need(bool(part) == bool(sentence), "首句原文与本版开场台词区间不符。无口播留空并说明留白安排。")
        proof["口播区间"] = part
    return proof
