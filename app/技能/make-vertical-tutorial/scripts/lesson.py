"""讲解证据检查。只核结构，语义及实物由监督员复核。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import json,re,sys,math
from pathlib import Path

def text(x):
    return isinstance(x,str) and x.strip() not in ("","无","略","待定","待补","待填","同上","...","通过","正常","已完成","TODO")
def number(x):
    return type(x) in (float,int) and math.isfinite(x)
def norm(s):
    return re.sub(r'[\W_]+','',s).casefold()

def check(n,stage):
    if stage=="study":return []
    if "讲解" not in n and not re.search("教程|教学|实操|讲解|教你|教大家|怎么用|如何使用|操作演示|使用方法",str(n.get("项目要求",""))):return []
    q=n.get("讲解")
    if not isinstance(q,dict) or not all(text(q.get(k)) for k in ("观众要做到","选题核心")):
        raise ValueError("教程缺讲解设计。写明选题核心、观众要做到什么和关键步骤，核对原选题。")
    steps=q.get("关键步骤")
    if not isinstance(steps,list) or not steps:raise ValueError("讲解缺关键步骤。")
    end=(n.get("镜头") or [{}])[-1].get("止秒")
    if not number(end):raise ValueError("缺镜头表片长。")
    label={"rough":"粗剪","final":"成片"}.get(stage)
    rows=(n.get(label) or {}).get("讲解核查") if label else None
    if label and (not isinstance(rows,list) or len(rows)!=len(steps)):
        raise ValueError(label+"需按关键步骤逐项核对操作、反馈时间和实物。")
    flags=["对照原选题复述观众最终能独立做什么，说明结果镜头是否兑现。仅复制指令不能证明功能已演示。"]
    seen=set()
    prev=-1
    for i,x in enumerate(steps,1):
        err=f"讲解第{i}步"
        if not isinstance(x,dict) or not all(text(x.get(k)) for k in ("操作","讲解","可见反馈")):
            raise ValueError(err+"缺操作、讲解或可见反馈。")
        a,b=x.get("起秒"),x.get("止秒")
        if not (number(a) and number(b) and 0<=a<b<=end and a>=prev):raise ValueError(err+"时间范围或顺序错误。")
        prev=a
        k,v,w=[norm(x[j]) for j in ("操作","讲解","可见反馈")]
        if not all((k,v,w)) or len({k,v,w})<3 or (k,w) in seen:raise ValueError(err+"复述操作或重复相同操作与结果，需确认新增信息。")
        seen.add((k,w))
        cue=f"{a:g}–{b:g}秒"
        if label:
            row=rows[i-1]
            if not isinstance(row,dict) or not all(text(row.get(j)) for j in ("实际画面","实际讲解")):raise ValueError(err+"缺实际画面和讲解内容。")
            t,u=row.get("操作秒"),row.get("反馈秒")
            if not (number(t) and number(u) and a<=t<u<b):raise ValueError(err+"操作与反馈须按顺序出现在对应时间段内。")
            cue+=f"（操作{t:g}秒，反馈{u:g}秒）"
        flags.append(f"{err} {cue} {x['操作']} → {x['可见反馈']}。对照实物指出新增判断依据，若只有读字、圈选、换卡须退回。")
    return flags

def holds(raw):
    w=raw.get("连续窗口") or {}
    times=w.get("窗口时间",{})
    for a,b in (w.get("构图") or {}).get("连续相似段",[]):
        yield f"构图相近 {times.get(str(a),a)} 至 {times.get(str(b),b)}。指出这段实际新增的操作反馈、判断依据或必要阅读时间。仅字幕、高亮或装饰变化且没有学习增量须返工。"

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("run",type=Path)
    p.add_argument("--stage",choices=("plan","rough","final"),default="plan")
    args=p.parse_args()
    try:
        n=json.loads((args.run/"本期核对.json").read_text("utf-8-sig"))
        print("只检查讲解记录，不能替代独立审看。",*check(n,args.stage),sep="\n")
    except (ValueError,OSError,TypeError,KeyError) as e:sys.exit(str(e))
