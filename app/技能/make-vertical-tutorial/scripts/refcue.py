"""已学素材的局部回查。只向本地 Watch 提供库内文件，CAM SDK 只处理选中的帧。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import json, os, re, shutil, subprocess, sys, uuid
from pathlib import Path
import refbank as bank
from avproof import LIB,ROOT,sha,require
BASE=bank.BASE
VENDOR=BASE/'vendor'
WATCH=VENDOR/'watch/scripts/watch.py'
PY=ROOT/'env/Scripts/python.exe'
def run(args,cwd):
    env={k:v for k,v in os.environ.items() if k.upper() in
         {'PATH','PATHEXT','SYSTEMROOT','WINDIR','COMSPEC','PROCESSOR_ARCHITECTURE','NUMBER_OF_PROCESSORS','SYSTEMDRIVE'}}
    env.update(HOME=str(cwd),USERPROFILE=str(cwd),TEMP=str(cwd),TMP=str(cwd),APPDATA=str(cwd),LOCALAPPDATA=str(cwd),
               PYTHONUTF8='1',PYTHONNOUSERSITE='1',WATCH_ENGINE='local',WATCH_WHISPER_BACKEND='none')
    env['PATH']=os.pathsep.join(str(Path(d).resolve()) for d in env.get('PATH','').split(os.pathsep) if Path(d).is_absolute())
    proc=subprocess.run(args,cwd=cwd,env=env,capture_output=True,encoding='utf8',errors='replace',timeout=420)
    if proc.returncode:raise ValueError((proc.stderr or proc.stdout)[-1200:])
    return proc.stdout
def cues(p,key,length,seconds,scene=False):
    p=p.resolve(strict=True)
    require(p.is_relative_to(LIB) or key==bank.METHOD,'仅支持本地库中的原片及指定方法课')
    require(re.fullmatch('[a-f0-9]{64}',key) and sha(p)==key,'来源未核实')
    ts=sorted(set(round(t,4) for t in seconds))
    require(1<=len(ts)<=8 and all(0<=t<length for t in ts),'请传入 1 至 8 个有效片内秒数')
    folder=BASE/'cues'/key/bank.digest([ts,scene,1])[:24]
    hit=folder/'attachments.json'
    if hit.is_file():
        rows=bank.read(hit)
        if rows and all(Path(x['path']).resolve().is_relative_to(folder) and Path(x['path']).is_file() and sha(Path(x['path']))==x['sha256'] for x in rows):
            return {'复用':True,'来源':key,'附件':rows}
    folder.mkdir(parents=True,exist_ok=True)
    job=folder/uuid.uuid4().hex[:12]
    job.mkdir()
    cmd=[str(PY),'-X','utf8',str(WATCH),str(p),'--engine','local','--no-whisper','--detail',
         'balanced' if scene else 'transcript','--max-frames',str(len(ts)+(4 if scene else 0)),
         '--out-dir',str(job),'--timestamps',','.join(str(t) for t in ts)]
    log=run(cmd,job)
    (job/'watch.log').write_text(log,encoding='utf8')
    frames=sorted(job.glob('watch-*/frames/cue_*.jpg'))
    require(len(frames)==len(ts) and sha(p)==key,'Watch 未取全所需时间点，请核对时码或用原片放大')
    items=[dict(label=f'{key[:12]} at {t:.4f}s',path=str(f)) for f,t in zip(frames,ts)]
    if scene:
        for path,t in re.findall(r'- \x60([^\x60]+frame_\d+.jpg)\x60 \(t=([^,]+),',log):
            f=Path(path).resolve()
            if f.is_relative_to(job) and f.is_file():items.append(dict(label=key[:12]+' ~ '+t,path=str(f)))
    manifest=job/'frames.json'
    bank.put(manifest,dict(key=key,images=items))
    node=shutil.which('node')
    require(node,'本机 CAM SDK 需要 Node 24')
    report=run([node,str(Path(__file__).with_name('refcam.mjs')),str(manifest)],job)
    rows=json.loads(report)
    require(len(rows)==len(items) and all(x['omitted']>=1 for x in rows),'CAM 检索未验证')
    bank.put(hit,rows)
    return {'复用':False,'来源':key,'附件':rows}
