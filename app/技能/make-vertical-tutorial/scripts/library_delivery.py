"""每期四库与成片交付的分阶段核查。供主创登记，监督员对实物复核。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import argparse,hashlib,json,sys,zipfile,subprocess
from pathlib import Path
import supervision as sv
import motionface_use,master_delivery

IDEA="Koda灵感库"
FX="Koda效果与转场库"
SRC="E盘源码库"
MF="MotionFace"
BANKS=(IDEA,FX,SRC)
CAT=Path(__file__).resolve().parents[1]/"references/koda-effects.json"
ROOT=FD.E
SOURCE_EXT=set(".js .jsx .mjs .cjs .ts .tsx .css .scss .html .htm .py .pyw .vue .svelte .blend .glsl .wgsl .frag .vert .shader .json .svg .rfx .aep .aepx .lua .rs .cpp .swift .cs .gd .pde .hip .c4d .hlsl .xml .fcpxml .movproj .aegraphic .nuke .prproj .drp .jsfl .fusion .comp .jsxbin .go .dart .usda .usd .glb .gltf .fbx .obj .usdz .vfx .toe .rive .riv".split())

def need(ok,why):
    if not ok:raise ValueError("四库与交付 · "+why)

import continuity

def init(n):
    continuity.init(n)
    for key in ("粗剪","成片"):
        n[key].setdefault("四库落点",{k:[] for k in BANKS})
    n.setdefault("四库选用",{
       IDEA:[{"条目":"","来源凭据":"","观察":"","授权与改法":"","镜号":[]}],
       FX:[{"条目":"","观察":"","授权与改法":"","镜号":[]}],
       SRC:[{"条目":"","原件":"","包内源码":"","观察":"","授权与改法":"","镜号":[]}]})
    n["成片"].setdefault("交付核验",{"母版途径":"","来源文件":"","授权依据":"","无水印":None,"画面复核":"","核对成片SHA256":""})

def catalog():
    entries=json.loads(CAT.read_text(encoding="utf-8-sig"))
    result={a["id"]:a["kind"] for a in entries if a.get("kind") in ("effect","transition")}
    need(result and len(result)==len(entries),"效果与转场目录异常，请用本机 effects search --json 核对。")
    return result

def status(n):
    found=[]
    for k in BANKS:
        rows=(n.get("四库选用") or {}).get(k)
        if isinstance(rows,list) and any(isinstance(x,dict) and x.get("条目") for x in rows):found.append(k)
    return "四库每期实用。MotionFace 单独登记。另三库已填条目 "+str(len(found))+"/3。效果或转场按镜头选至少一项。见 references/四库与交付.md，填表不代表验收。"

def local(d,name,what):
    need(isinstance(name,str) and name.strip(),what+"缺本地原件。")
    p=(d/name).resolve()
    need(p.is_file() and p.stat().st_size>0,what+"原件不存在或为空。")
    return p

def source(d,x):
    p=local(d,x.get("原件"),SRC)
    need(p.is_relative_to(ROOT.resolve()),"请核对 E 盘特效复刻成果库的真实原件路径。")
    if p.suffix.lower()==".zip":
        member=x.get("包内源码")
        need(isinstance(member,str) and Path(member).suffix.lower() in SOURCE_EXT,"请填压缩包内实际复用的源文件名。")
        try:
            with zipfile.ZipFile(p) as z, z.open(member) as f:
                need(z.getinfo(member).file_size>0,"压缩包内源码为空。")
                h=hashlib.file_digest(f,"sha256").hexdigest()
        except (KeyError,zipfile.BadZipFile,RuntimeError) as e:raise ValueError("E 盘源码无法核实，请查包内路径及是否可读。") from e
    else:
        need(p.suffix.lower() in SOURCE_EXT,"不能只用预览片或说明代替 E 盘实际源码。")
        h=sv.digest(p)
    return h

def detail(x,k,b):
    val=x.get(k)
    need(sv.detail(val) and val.strip() not in ("未使用","未采用","未授权","待核","待选","无水印待核","仅搜索","仅查看","暂无","不用","未完成"),b+"缺可核对的"+k+"。")
    return val

def selected(n,k):
    regs=n.get("四库选用")
    need(isinstance(regs,dict),"未建立本期四库选用清单。")
    rows=regs.get(k)
    need(isinstance(rows,list) and rows and all(isinstance(x,dict) and isinstance(x.get("条目"),str) and x["条目"].strip() for x in rows),k+"至少实际选用一个可定位的条目。")
    result={x['条目']:x for x in rows}
    need(len(result)==len(rows),k+"同一条目请合并登记镜号。")
    return result

def marks(d,n,phase,k,used,shots):
    label=sv.LABEL[phase]
    rows=n[label].get("四库落点",{}).get(k,[])
    need(isinstance(rows,list) and rows,label+"缺"+k+"实际入片记录。")
    out=[]; seen=set()
    for x in rows:
        need(isinstance(x,dict) and isinstance(x.get('条目'),str) and x["条目"] in used,k+"落点无法对应选用条目。")
        key=x["条目"]; idx=x.get('镜号');a=x.get('起秒');b=x.get('止秒')
        need(type(idx)==int and 1<=idx<=len(shots) and idx in used[key]['镜号'],label+k+"镜号与分镜不符。")
        sh=shots[idx-1]
        need(sv.number(a) and sv.number(b) and 0<=a<b<=shots[-1]["止秒"]+.001 and a<sh["止秒"] and b>sh["起秒"],label+k+"时码越界或未落在所列镜头。")
        detail(x,"实际落点",label+k)
        p=local(d,x.get("工程"),label+k)
        need(p.suffix.lower() in SOURCE_EXT,label+k+"请给本版实际实现代码或工程，不能只交截图、文字或渲染成品。")
        if k==SRC:need(p!=local(d,used[key].get("原件"),SRC),"需同时保留 E 盘原件与本版使用它的工程。")
        if k==FX:
            bind=local(d,x.get("应用记录",x["工程"]),k)
            need(bind.suffix.lower() in (".html",".htm",".tsx",".ts",".json",".jsx",".js",".xml",".mjs",".cjs",".py",".svg",".vue",".svelte"),"请提供含 Koda 效果或转场 ID 的实际时间线或应用记录。")
            need(key.encode() in bind.read_bytes(),"本版时间线或应用记录中未找到所选效果或转场 ID。")
            need(bind.resolve()!=CAT.resolve(),"不能用效果目录代替本次实际使用记录。")
        seen.add((key,idx))
        row={**x,"工程SHA256":sv.digest(p)}
        if k==FX:row["应用记录SHA256"]=sv.digest(bind)
        out.append(row)
    need(seen=={(key,i) for key,x in used.items() for i in x["镜号"]},label+k+"有已选条目或镜头缺实际落点，变更时须同步分镜。")
    return out

def evidence(d,n,phase,video=None,mf=None):
    need(phase in sv.STAGES,"不支持该阶段。")
    if mf is None:mf=motionface_use.evidence(d,n,phase)[0]
    out={MF:sv.fingerprint(mf)}
    advice=[];shots=n.get("镜头")
    if phase!="study":
        need(isinstance(shots,list) and shots,"需先建立连续镜头表。")
        sv.timeline(shots)
    ids=catalog()
    for k in BANKS:
        rows=selected(n,k)
        if phase in ("rough","final"):
            out[k]=marks(d,n,phase,k,rows,shots)
            continue
        out[k]=[]
        for key,x in rows.items():
            if k==FX:need(key in ids,"效果或转场 ID 未在当前 Koda 目录内。软件升级后先刷新目录。")
            if phase=="study":
                r={"条目":key,"观察":detail(x,"观察",k)}
                if k==IDEA:
                    ref=x.get("来源凭据")
                    if isinstance(ref,str) and ref.startswith("https://") and len(ref)>12:
                        need("?" not in ref and "@" not in ref and "#" not in ref,"灵感链接不含账号或临时参数。")
                    else:
                        p=local(d,ref,IDEA)
                        need(p.suffix.lower() in (".png",".jpg",".jpeg",".webp",".pdf",".html",".mp4",".mov",".json"),"留具体的灵感页或条目原件。")
                        r["原件SHA256"]=sv.digest(p)
                    r["来源凭据"]=ref
                if k==FX:r["类型"]=ids[key]
                if k==SRC:r.update({"原件":x.get("原件"),"包内源码":x.get("包内源码"),"源码SHA256":source(d,x)})
            else:
                idx=x.get("镜号")
                need(isinstance(idx,list) and idx and all(type(i)==int and 1<=i<=len(shots) for i in idx),k+"需对应本期分镜，镜号从 1 开始。")
                r={"条目":key,"镜号":idx,"授权与改法":detail(x,"授权与改法",k)}
            out[k].append(r)
    if phase=="study":
        advice.append("对照本期 Koda 灵感案例、具体效果或转场、MotionFace 站内案例及 E 盘源码。四项均须可定位。")
    elif phase=="plan":
        advice.append("核对四库各自解决哪一镜的什么问题、实际许可与原版试跑，确认有可行的无水印交付路径。")
    else:
        advice.append("按四库时码逐项回看本版工程和画面。效果或转场须处于生效状态。只检索、未接入、参数无效、只列名字或照抄均退回。")
        need(video,"缺本版视频。")
        mv=Path(video).resolve()
        mc=[]
        for item in mf["时码"]:
            idx=item.get("镜号"); p=local(d,item.get("工程"),MF)
            need(type(idx)==int and 1<=idx<=len(shots) and shots[idx-1]["起秒"]<item["止秒"] and shots[idx-1]["止秒"]>item["起秒"],"MotionFace 对照需有实际镜号与相符时码。")
            need(p.suffix.lower() in SOURCE_EXT,"MotionFace 需本版实作工程。")
            mc.append(sv.digest(p))
        out["MotionFace实作"]=mc
        if phase=="final":
            x=n["成片"].get("交付核验")
            need(isinstance(x,dict) and x.get("母版途径") in ("官方无水印","授权源工程"),"需明确干净母版来自官方无水印输出或可独立渲染的授权源工程。")
            for key in ("授权依据","画面复核"):detail(x,key,"成片")
            need(x.get("无水印") is True and str(x.get("核对成片SHA256")).lower()==sv.digest(mv),"须先对当前导出文件逐帧确认无水印并绑定该版 SHA256。")
            p=local(d,x.get("来源文件"),"干净母版")
            if x["母版途径"]=="授权源工程":need(p!=mv and p.suffix.lower() in SOURCE_EXT|{".exr",".png",".tiff",".mov",".mkv",".tif",".mp4"},"请提供独立源工程、原始帧或干净母版。")
            else:need(p.suffix.lower() in (".mov",".mkv",".mp4",".webm"),"请保留官方无水印输出原件。")
            out["交付核验"]={**x,"来源SHA256":sv.digest(p),"编码检测":master_delivery.verify(mv,n["交付规格"].get("用户确认画幅"))}
            advice.append("核对无水印权益或授权源工程、成片完整画面和边角，留意移动水印、黑边、音画错位和转码失真。机器检测不能替代目视。")
    if phase!='study':
        out['连续性与模板']=result=continuity.check(d,n,phase)
        advice.append("分镜逐处看锚点从哪来、过渡帧如何变化、下一镜接到哪里。" if phase=="plan" else "静音原速连看每处交接，再逐帧对照本版锚点、过渡帧、落点与速度。开场接正文、录屏和嵌套模板也不得硬切或跳断。")
        advice.append(f"核对 {result['交接数']} 处视觉锚点，检查模板内部切换、实际套用和动画并集，自编占比 {result['自编百分比']}%。"+('超过目标，核对替代尝试和披露。' if result['超过目标'] else ''))
    return out,advice

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("work",type=Path);a.add_argument("--stage",choices=sv.STAGES,default="study")
    x=a.parse_args();d=x.work.resolve();n=sv.read(d/"本期核对.json")
    print(status(n))
    for ph in sv.STAGES[:sv.STAGES.index(x.stage)+1]:
        f=n.get(sv.LABEL[ph],{}).get("文件")
        evidence(d,n,ph,(d/f) if f else None)
        print(sv.LABEL[ph],"登记和文件已核。授权、实际使用和画面交独立监督员复核。")
if __name__=="__main__":
    try:main()
    except (OSError,ValueError,KeyError,TypeError) as e:sys.exit(str(e))

