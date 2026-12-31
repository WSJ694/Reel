"""复查本期镜头的来源和工程设置。图像质量、原创性与实际使用由独立监督员核查。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
from pathlib import Path
import hashlib, json, os, subprocess, sys, shutil, math
LABEL={"plan":"分镜","rough":"粗剪","final":"成片"}
def init(notes):
    notes["参赛复核"]={"原创设计和观众任务":"","参考动作与本期改法":"","涉及三维":None}
    for phase in ("粗剪","成片"):
        notes[phase]["三维实渲"]=[]
        notes[phase]["参赛复核"]={"试镜取舍和修正":"","授权和规格":""}
def require(test,msg):
    if not test: raise ValueError(msg)
def keyfile(d,value):
    require(isinstance(value,str) and value.strip(),"缺三维实物路径。")
    p=(d/value).resolve()
    require(p.is_file() and p.stat().st_size>0,"缺少实际文件 "+str(p))
    return p
def sign(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def inspect_blend(path):
    require(path.suffix.lower()==".blend","请提供 Blender 原生工程。")
    bins=sorted((FD.EXT/'Studio3D/tools').glob("blender-*/blender.exe"),reverse=True)
    engine=os.environ.get("BLENDER_BIN") or (str(bins[0]) if bins else shutil.which("blender"))
    require(engine,"未找到 Blender。查 Studio3D，或设置 BLENDER_BIN。")
    cmd="import bpy,json;print('SCENE_CHECK='+json.dumps([dict(name=s.name,engine=s.render.engine,camera=s.camera.name if s.camera else None,objects=len(s.objects),fps=s.render.fps/s.render.fps_base,frames=[s.frame_start,s.frame_end],samples=s.cycles.samples) for s in bpy.data.scenes]))"
    v=subprocess.run([engine,"-b","--factory-startup","--disable-autoexec",str(path),"--python-exit-code","1","--python-expr",cmd],capture_output=True)
    lines=[l[12:] for l in v.stdout.splitlines() if l.startswith(b"SCENE_CHECK=")]
    require(v.returncode==0 and len(lines)==1,"Blender 未成功读取工程 "+str(path))
    scenes=json.loads(lines[0])
    require(any(s["engine"]=="CYCLES" and s["camera"] for s in scenes),"未找到配有相机的 Cycles 场景。")
    return scenes
def evidence(d,notes,phase):
    from supervision import detail
    meta=notes.get("参赛复核",{})
    require(isinstance(meta,dict) and type(meta.get("涉及三维")) is bool,"请按本期实际填写参赛复核中的涉及三维。")
    has=meta["涉及三维"]
    body=notes.get("手机机身") or {}
    mobile=notes.get("涉及手机") and body.get("方式")!="本期明确只用平面"
    if mobile:
        require(has and body.get("方式")=="其他三维引擎","手机正式三维须入 Blender Cycles。保留 PhoneStudio 作为模型与机位预览。")
    if phase=="plan":
        for k in ("原创设计和观众任务","参考动作与本期改法"):require(detail(meta.get(k)),"分镜缺 "+k)
        return dict(meta),["本期让观众看懂什么，选取的参考动作具体如何重构，是否有独立视觉设计？"]+(
            ["核查三维制作路径、实物对照方案与 Cycles 试渲安排。"] if has else [])
    label=LABEL[phase];block=notes[label];out=block.get("参赛复核",{})
    require(isinstance(out,dict) and all(detail(out.get(k)) for k in ("试镜取舍和修正","授权和规格")),label+"缺少修正依据或素材授权和规格核查。")
    flags=["按实物对照镜头改动、视觉层次、字幕可读性、声画和授权。标出仍影响理解或质感的具体时间和问题。"]
    rows=block.get("三维实渲",[])
    require(isinstance(rows,list) and bool(rows)==has,label+"的三维实渲记录和分镜不一致。")
    if not has:
        flags.append("对照本期画面确认无须三维终渲，检查有无用平面假扮空间。")
        return {"本版":out},flags
    from phone_coverage import track
    bound=[];cache={};links=[];layers={};digests={}
    for r in rows:
        require(isinstance(r,dict),"三维实渲逐项填写。")
        a,b=r.get("起秒"),r.get("止秒")
        require(all(type(n) in (float,int) and math.isfinite(n) for n in (a,b)) and 0<=a<b,"三维实渲需按本版时间填写起秒、止秒。")
        require(b<=float(notes["镜头"][-1]["止秒"])+.001,"三维实渲区间超出本期时长。")
        files={k:keyfile(d,r.get(k)) for k in ("工程文件","渲染日志","渲染素材")}
        project=files["工程文件"]
        require(len(set(files.values()))==3,"实渲层、日志和工程文件要分别对应。")
        if project not in cache:cache[project]=inspect_blend(project)
        scenes=cache[project]
        active=[s for s in scenes if s["engine"]=="CYCLES" and s["camera"] and (not r.get("场景") or s["name"]==r["场景"])]
        require(len(active)==1,"请将场景填为本镜使用的 Cycles 场景名。")
        asset=files["渲染素材"]
        if asset not in layers:
            stream,times,end=track(asset)
            layers[asset]={"帧数":len(times),"时长":float(end),"帧率":stream["avg_frame_rate"],"尺寸":[stream["width"],stream["height"]]}
        start=r.get("源起秒",0)
        require(type(start) in (float,int) and math.isfinite(start) and start>=0,"三维实渲源起秒应为非负数字。")
        require(start+b-a<=layers[asset]["时长"]+.000501,"三维视频层不足以覆盖所填的时间段。")
        for k,p in files.items():
            if p not in digests:digests[p]=sign(p)
        bound.append({"记录":r,"场景":active[0],"实渲层":layers[asset],"实物SHA256":{k:digests[p] for k,p in files.items()}})
        links.append((project,files['渲染素材'],a,b))
    if mobile:
        for r in block.get("机身覆盖",[]):
            p=keyfile(d,r.get("工程文件"));m=keyfile(d,r.get("渲染素材"))
            left,right=float(r["起秒"]),float(r["止秒"])
            for x,y in sorted((x,y) for q,l,x,y in links if q==p and l==m):
                if x<=left+.001:left=max(left,y)
            require(left>=right-.001,"三维实渲缺对应的手机工程、渲染层或时段。")
    flags.append("逐镜核对 Cycles 工程、日志、帧序列与实际合成时码。查材质和实物同角度对照、遮挡、接触、噪点和闪烁。工程设置不能证明全部画面均来自它。")
    return {"本版":out,"三维实渲":bound},flags
if __name__=="__main__":
    print(json.dumps(inspect_blend(Path(sys.argv[1]).resolve()),ensure_ascii=False,indent=2))
