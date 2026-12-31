"""调用本机 PhoneStudio 并记录真正渲染的机身姿态。参数沿用 studio.py。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
from pathlib import Path
from contextlib import contextmanager
import sys, argparse, math, json, hashlib, subprocess, os

ROOT=(FD.EXT/'PhoneStudio')
if not (ROOT/"studio.py").is_file():raise SystemExit("本机未配置独立 PhoneStudio。请核对 "+str(ROOT))
sys.path.insert(0,str(ROOT))
import studio

FIELDS=("az","el","roll","scale","x","y","light")


def interpolate(keys,t):
    """分段单调三次 Hermite 插值。同向经过中间机位时保留速度，反向或指定停留时才停。"""
    if len(keys)==1 or t<=keys[0]["t"]:
        return {k:keys[0][k] for k in FIELDS}
    if t>=keys[-1]["t"]:
        return {k:keys[-1][k] for k in FIELDS}
    i=next(j for j in range(len(keys)-1) if keys[j+1]["t"]>=t)
    def tangent(j,k):
        if j==0 or j==len(keys)-1 or keys[j].get("stop"):
            return 0
        p,q,r=keys[j-1:j+2]
        l=q["t"]-p["t"]
        h=r["t"]-q["t"]
        a=(q[k]-p[k])/l
        b=(r[k]-q[k])/h
        if a*b<=0:
            return 0
        return 3*(l+h)/((l+2*h)/a+(2*l+h)/b)
    start,end=keys[i:i+2]
    span=end["t"]-start["t"]
    u=(t-start["t"])/span
    f=u*u*(3-2*u)
    return {k:start[k]*(1-f)+end[k]*f+span*(u*(1-u)**2*tangent(i,k)-u*u*(1-u)*tangent(i+1,k)) for k in FIELDS}


def variation(rows):
    if not rows:
        return 0
    return max(max(q[k] for q in rows)-min(q[k] for q in rows) for k in ("az","el"))


def main():
    p=argparse.ArgumentParser(add_help=False,allow_abbrev=False)
    p.add_argument("--out",type=Path)
    p.add_argument("--camera",type=Path)
    p.add_argument("--screen",type=Path)
    p.add_argument("--fps",type=int,default=120)
    p.add_argument("--width",type=int,default=2880)
    p.add_argument("--height",type=int,default=3840)
    p.add_argument("--model",default="pro")
    p.add_argument("--require-motion",action="store_true")
    p.add_argument("--original-easing",action="store_true")
    opt,_=p.parse_known_args()
    if not opt.out or opt.out.suffix.lower() not in [".png",".mp4",".mov"]:
        p.error("须指定新的 --out，使用 PNG、MP4 或 MOV。参数兼容 studio.py。")
    if opt.model not in ("pro","max") or min(opt.fps,opt.width,opt.height)<1:
        p.error("请检查机型、尺寸和帧率。")
    output=opt.out.resolve()
    record=output.with_suffix(".3d.json")
    if record.exists() or output.with_suffix(".credits.txt").exists() or output.exists():
        p.error("已有同名输出或记录，请使用新文件名。")
    if "--preview" in sys.argv:
        p.error("此入口用于实际渲染。交互预览可直接用 studio.py。")
    if opt.camera:
        raw=json.loads(opt.camera.read_text(encoding="utf-8-sig"))
        if not raw or any(k not in FIELDS+("t","stop") for x in raw for k in x):
            p.error("检查每个机位的 t、az、el、roll、scale、x、y、light 和可选 stop。")
        if any(not all(isinstance(v,(int,float)) and math.isfinite(v) for v in row.values()) or
               row.get("t",-1)<0 or row.get("scale",1)<=0 for row in raw):
            p.error("机位数值有误。")
    if opt.require_motion and (not opt.camera or output.suffix.lower()==".png"):
        p.error("检查空间运动时需要 --camera 和视频输出。")
    if opt.require_motion and variation([{"az":-19,"el":7,**q} for q in raw])<1e-4:
        p.error("机位仅有平移、缩放、画面内旋转或灯光变化。请检查是否真的需要空间转向。")
    sys.argv=[a for a in sys.argv if a not in ("--original-easing","--require-motion")]
    for name in ["fps","width","height"]:
        if not any(s=="--"+name or s.startswith("--"+name+"=") for s in sys.argv):
            sys.argv.extend(["--"+name,str(getattr(opt,name))])
    default_page,default_pose=studio.page3d,studio.pose
    sampled,info=[],{}
    @contextmanager
    def verified_page(w,h,model):
        with default_page(w,h,model) as page:
            # 读取本机渲染器正在运行的场景。每一帧在 Three.js 完成绘制后核实相机和模型变换。
            result=page.evaluate("""async()=>{
              const {chassis:c,cam,renderer:r}=await import('./device.js')
              let meshes=0,materials=new Set()
              c.traverse(o=>{if(o.isMesh){meshes++;materials.add(o.name)}})
              const screen=c.getObjectByName('SCREEN')
              const offlineFrame=window.offline.frame
              const stats={frames:0,minTris:Infinity,first:null,last:null,maxTurn:0,angle:[]}
              window.phoneProof=stats
              window.offline.frame=(q,alpha)=>{
                const result=offlineFrame(q,alpha)
                stats.frames++
                stats.minTris=Math.min(stats.minTris,r.info.render.triangles)
                const n=c.matrixWorld.elements.slice(8,11)
                if (!stats.first) stats.first=n
                stats.last=n
                const dot=n.reduce((s,v,i)=>s+v*stats.first[i],0)
                stats.maxTurn=Math.max(stats.maxTurn,Math.acos(Math.max(-1,Math.min(dot,1)))*180/Math.PI)
                stats.angle.push(n.map(v=>Number(v.toFixed(6))))
                return result
              }
              return {name:c.name,meshes,screen:!!screen,materials:[...materials],perspective:cam.isPerspectiveCamera}
            }""")
            expected="iphone-17-pro"+("-max" if model=="max" else "")
            if result["name"]!=expected or not result["screen"] or not result["perspective"] or result["meshes"]<2:
                raise ValueError("未能在实际渲染场景核实三维手机、屏幕和透视相机。")
            info.update(result)
            print("已载入",expected,"网格数量",result["meshes"],"透视相机及独立屏幕已确认。",flush=True)
            yield page
            info.update(page.evaluate("()=>window.phoneProof"))
    def capture(keys,t):
        q=(default_pose if opt.original_easing else interpolate)(keys,t)
        sampled.append({"t":round(t,6),**{k:round(q[k],6) for k in FIELDS}})
        return q
    studio.page3d=verified_page
    studio.pose=capture
    try:
        studio.execute()
    finally:
        studio.page3d=default_page
        studio.pose=default_pose
    if not output.is_file() or not output.stat().st_size or not sampled or info["frames"]!=len(sampled) or not info["minTris"]:
        raise ValueError("模型提交帧数或三角形信息与渲染不符，需复查输出。")
    src=ROOT/"models"/(info["name"]+".glb")
    with src.open("rb") as f:
        digest=hashlib.file_digest(f,"sha256").hexdigest()
    meta=json.loads(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_entries",
        "stream=width,height,avg_frame_rate,r_frame_rate,nb_frames,codec_name","-of","json",str(output)]))["streams"][0]
    if (meta["width"],meta["height"])!=(opt.width,opt.height) or int(meta.get("nb_frames",len(sampled)))!=len(sampled):
        raise ValueError("输出尺寸或帧数与渲染不符，请检查。")
    result={"模型":str(src),"模型SHA256":digest,"屏幕":opt.screen.name if opt.screen else "内置演示屏，非手机实录",
            "成像":meta,"机位文件":opt.camera.name if opt.camera else None,"三维场景":info,"实际机位":sampled,
            "提示":"该记录只证明渲染层。须在最终时间线上核对成片使用的层、三维变化、遮挡和可读性。"}
    # 绑定真实输入和输出，避免换掉同名文件后继续拿旧记录送审。
    result["渲染文件"]=output.name
    with output.open("rb") as f:
        result["机身SHA256"]=hashlib.file_digest(f,"sha256").hexdigest()
    if opt.screen:
        result["屏幕路径"]=str(opt.screen.resolve())
        with opt.screen.open("rb") as f:
            result["屏幕SHA256"]=hashlib.file_digest(f,"sha256").hexdigest()
    with record.open("x",encoding="utf8") as f:
        json.dump(result,f,ensure_ascii=False,separators=(",",":"))
    print("实绘",len(sampled),"帧，机身法线相对首帧最大转角",round(info["maxTurn"],2),"度。记录",record)
    if opt.require_motion and info["maxTurn"]<.01:
        raise ValueError("实绘机身法线未见有效变化，不得算作动态空间转向。")


if __name__=="__main__":
    main()
