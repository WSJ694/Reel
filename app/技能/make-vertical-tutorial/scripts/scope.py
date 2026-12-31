"""只读选择桌面原文，可组合主题。不修改开工状态或送审记录。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import re,sys,hashlib
from pathlib import Path
topics={
"长期记忆":"新对话|每次纠错|交付前检查",
"纠错":"每次纠错|交付前检查",
"模板":"新对话|制作方法课|每期重新设计",
"四库":"新对话|制作方法课|交付前检查",
"剪辑":"新对话|每期重新设计|每次纠错|制作方法课|交付前检查",
"通用":"新对话|节省额度|教程讲解",
"讲解":"教程讲解|本机口播|每期重新设计",
"人物":"Muse|按内容选择|自然，避免僵硬",
"封面":"^封面$|截图元素",
"配音":"本机口播|混音",
"音效":"音效|混音",
"字幕":"字幕|视频中的网址",
"手机":"手机|截图元素|视频中的网址|三维场景先找|按内容选择|自然，避免僵硬",
"三维":"三维|环境|景观|按内容选择",
"实录":"豆包|GitHub|视频中的网址|截图元素",
"音画":"学习参考片|交付前检查",
"学习":"学习参考片|参考库|固定参考|制作方法课",
"参考库":"参考库|学习参考片|固定参考|附件",
"偏好":"新对话|节省额度|参考库",
"复核":"监督|交付前|纠错",
"曲线":"每期重新设计|按内容选择|逐镜打磨",
"动效":"每期重新设计|截图元素|字幕|按内容选择|纠错",
}
def select(raw,args):
    if not args or any(x not in topics for x in args):
        raise ValueError("请选择一项或组合多项 "+" ".join(topics))
    keys={"通用",*args}
    if keys-{"偏好","通用"}:keys.add("复核")
    chunks=re.split(r"(?m)(?=^## )",raw.decode("utf-8-sig"))
    names=[c.splitlines()[0].lstrip("# ").strip() for c in chunks]
    chosen={0}
    for key in sorted(keys):
        hit={i for i,h in enumerate(names) if re.search(topics[key],h)}
        if not hit:raise ValueError(f"{key} 章节标题变化，请按桌面原文核对")
        chosen.update(hit)
    return "".join(chunks[i] for i in sorted(chosen)),[h for i,h in enumerate(names) if i not in chosen]
if __name__=="__main__":
    src=FD.MASTER
    raw=src.read_bytes()
    try:body,rest=select(raw,sys.argv[1:])
    except ValueError as err:sys.exit(str(err))
    print("局部原文",hashlib.sha256(raw).hexdigest()[:12],"未展开标题，涉及时补读"," / ".join(rest))
    print(body)
