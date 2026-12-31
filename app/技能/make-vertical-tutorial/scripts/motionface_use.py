"""逐期核对 MotionFace 的真实使用记录。仅在本机读取资料，不宣称已联网或已复刻。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import argparse,datetime,json,re,sys
from pathlib import Path
from urllib.parse import urlsplit
import supervision as sv

SITE="https://motionface.cc/"
def init(notes):
    notes["MotionFace"]={
      "使用状态":"待使用","检索目标":"","站内来源":"","案例或检索结果":"","观察和取舍":"","受阻原因":"",
      "复用方式":"","授权与选法":"","本期镜头与改法":"","仓库或来源版本":"","复用源码":[]}
    for label in ("粗剪","成片"):
        notes[label]["MotionFace对照"]=[]
def require(ok,reason):
    if not ok:raise ValueError("MotionFace · "+reason)
def form(notes):
    m=notes.get("MotionFace")
    require(isinstance(m,dict),"缺本期使用记录。")
    return m
def public_page(value):
    if not isinstance(value,str) or re.search(r'\s|\\',value):return False
    try:
        u=urlsplit(value)
        return (u.scheme=="https" and u.hostname in ("motionface.cc","www.motionface.cc")
          and u.port in (None,443) and u.username is None and u.password is None
          and not u.query and not u.fragment)
    except ValueError:return False
def status(notes):
    m=notes.get("MotionFace") or {}
    s=m.get("使用状态","待使用") if isinstance(m,dict) else "待核实"
    return "MotionFace 本期登记为"+str(s)+"。登记情况须对照实物。每期实际使用 https://motionface.cc/ ，优先复用相关现成工程。"
def evidence(d,notes,phase):
    m=form(notes)
    state=m.get("使用状态")
    if state=="受阻":
        raise ValueError("MotionFace 本期使用仍受阻，未计为已使用。"+str(m.get("受阻原因") or "请记录具体原因。")+" 可继续不依赖网站的工作，恢复后补核。")
    require(state=="已使用","本期尚未实际使用 motionface.cc。只列网址、读笔记、使用旧缓存或访问被拦截都不算。")
    require(public_page(m.get("站内来源")),"应留 https://motionface.cc/ 实际页面的公开地址，去掉查询参数、片段及账号信息。站内用标题或标识定位具体案例。")
    for k in ("检索目标","案例或检索结果","观察和取舍"):
        require(sv.detail(m.get(k)),"学习记录缺少"+k+"。")
    if phase=="study":
        return {k:m[k] for k in ("使用状态","检索目标","站内来源","案例或检索结果","观察和取舍")},[
        "对照本期 MotionFace 实际站内结果、案例和桌面原片。是否真正使用网站，找到什么可以直接改的工程？只有站名、教程、历史记录或拦截页须退回。"]
    how=m.get("复用方式")
    require(how in ("工程复用","参考后自建"),"分镜填工程复用或参考后自建。")
    for k in ("授权与选法","本期镜头与改法"):
        require(sv.detail(m.get(k)),"分镜缺少"+k+"。若无合适工程写明实查原因和自建部分。")
    files=m.get("复用源码")
    require(isinstance(files,list),"复用源码填本地文件路径数组。")
    if how=="工程复用":
        require(sv.detail(m.get("仓库或来源版本")) and files,"工程复用要有可查的来源版本和实际复用的本地源文件。")
    else:
        require(not files,"有直接复用的源码需按工程复用登记。")
    if phase=="plan":
        plan={k:m.get(k) for k in ("复用方式","授权与选法","本期镜头与改法","仓库或来源版本","复用源码")}
        plan["源码摘要"]={}
        for name in files:
            require(isinstance(name,str) and name.strip(),"请写明实际复用的原始源码路径。")
            p=(d/name).resolve()
            require(p.is_file() and p.stat().st_size and p.suffix.lower() not in
                    (".mov",".mp4",".webm",".png",".jpeg",".jpg",".md",".txt",".pdf",".zip",".url",".lnk"),
                    "需留只读的实际源组件或工程，不能用截图、说明或压缩包代替。")
            plan["源码摘要"][name]=sv.digest(p)
        return plan,["核对选中的 MotionFace 工程版本、使用范围和原版试跑。核实改了什么、避免了什么重复工作。自建时检查未采用现成工程的具体原因。"]
    label=sv.LABEL[phase];rows=notes.get(label,{}).get("MotionFace对照")
    require(isinstance(rows,list) and rows,label+"缺少网站选例或检索结论对本版镜头的实际影响。")
    shots=notes.get("镜头")
    require(isinstance(shots,list) and shots and isinstance(shots[-1],dict) and sv.number(shots[-1].get("止秒")),"请先核实本期镜头表。")
    for r in rows:
        require(isinstance(r,dict),"对照表内每项填起秒、止秒、实际落点。")
        a,b=r.get("起秒"),r.get("止秒")
        require(sv.number(a) and sv.number(b) and 0<=a<b<=shots[-1]["止秒"]+.001,label+"时段有误。")
        require(sv.detail(r.get("实际落点")),label+"要写具体动作或选择依据。")
    return {"复用方式":how,"时码":rows},["对照 MotionFace 选例与本版实际时码，核查复用或自建的动作、内容改动、授权及原速差异。不能用预览或工具名代替实物。"]
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("work",type=Path);ap.add_argument("--stage",choices=sv.STAGES,default="study")
    a=ap.parse_args();d=a.work.resolve();n=sv.read(d/"本期核对.json");print(status(n))
    for stage in sv.STAGES[:sv.STAGES.index(a.stage)+1]:
        evidence(d,n,stage)
        print(sv.LABEL[stage],"字段核对完毕，实际访问和镜头效果由监督员查证。")
if __name__=="__main__":
    try:main()
    except (ValueError,OSError,KeyError,TypeError) as e:sys.exit(str(e))
