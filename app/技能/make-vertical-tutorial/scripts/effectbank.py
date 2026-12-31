"""只读用户给的本地特效包。只记入口、许可线索、技术栈和视频路径，不执行任何包内代码。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
from pathlib import Path,PurePosixPath
import re,zipfile,json,collections,subprocess,sys,concurrent.futures,hashlib,io
root=FD.E/'特效复刻成果'
cache=(FD.STATE/'effect-index.json')
def ids(folder,ext):
 d={}
 for p in (root/folder).glob('*.'+ext):
  if p.name.startswith('._'):continue
  k=p.name.split('_',1)[0]
  if not k.isdecimal():
   if ext=='mp4':d['附'+p.stem[-14:]]=p
   continue
  if k in d:raise ValueError('检查重号文件 '+p.name)
  d[k]=p
 return d
def one(pair):
 k,v,z=pair
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,duration,avg_frame_rate,nb_frames','-of','json',str(v)]))['streams'][0]
 res=dict(id=k,title=v.stem[4:] if k.isdecimal() else v.stem,video=str(v),source=str(z) if z else '',same=bool(z and v.stem==z.stem.removesuffix('_源码与提示词')),info=info)
 if not z:return dict(res,tech=[],code=[],prompt=[],license=[],docs=[],kinds={})
 with zipfile.ZipFile(z) as arc:
  docs=[];programs=[];licenses=[];prompts=[];scan=[];kinds=collections.Counter()
  for item in arc.infolist():
   if item.is_dir() or item.filename.startswith('__MACOSX/'):continue
   path=PurePosixPath(item.filename);name=path.name.lower();ext=path.suffix.lower()
   if name.startswith(('.','._')):continue
   if '..' in path.parts or path.is_absolute():raise ValueError('压缩包路径越界')
   kinds[ext]+=1
   if re.search('license|licence|credit|provenance|ofl|版权|来源|授权',name):licenses.append(str(path))
   if re.search('prompt|提示词',name):prompts.append(str(path))
   if name.startswith(('readme','说明','重建','复刻')):docs.append(str(path))
   if ext in ('.js','.ts','.tsx','.jsx','.py','.mjs','.cjs','.html','.blend','.glsl','.svg','.vert','.frag','.css','.cpp','.vue','.rs') and 'vendor' not in str(path).lower() and not name.endswith('.min.js'):programs.append(str(path))
   if ext in ('.js','.ts','.tsx','.jsx','.py','.mjs','.cjs','.html','.cpp','.vue','.rs') and item.file_size<2500000 and not name.endswith('.min.js') or name=='package.json':
    with arc.open(item) as f:scan.append(f.read(110000).decode('utf8','replace'))
  for item in arc.infolist():
   if not item.filename.startswith('archives/SOURCE_') or not item.filename.endswith('.zip') or item.file_size>15000000:continue
   with zipfile.ZipFile(io.BytesIO(arc.read(item))) as sub:
    if sum(q.file_size for q in sub.infolist())>80000000:continue
    if sub.testzip() is not None:raise ValueError('内层包损坏')
    for subitem in sub.infolist():
     p=PurePosixPath(subitem.filename)
     if subitem.is_dir() or '..' in p.parts or p.is_absolute() or str(p).startswith('__MACOSX/'):continue
     ref=item.filename+'!/'+str(p)
     if re.search('prompt|提示词',p.name,re.I):prompts.append(ref)
     if re.search('license|licence|credit|provenance|ofl|版权|来源|授权',p.name,re.I):licenses.append(ref)
     if p.suffix.lower() in ('.js','.ts','.tsx','.jsx','.mjs','.cjs','.py','.html','.css','.glsl') and 'vendor' not in str(p).lower() and not p.name.lower().endswith('.min.js'):
      programs.append(ref)
      with sub.open(subitem) as f:scan.append(f.read(110000).decode('utf8','replace'))
  t='\n'.join(scan)
  pats={'Blender':r'\b(?:bpy|mathutils)\b|^#!.*blender','Three.js':r'\bTHREE\.|[\'"]three[\'"/]|three\.js','Remotion':r'\bremotion\b|useCurrentFrame\(','GSAP':r'\bgsap\b','HyperFrames':r'\bhyperframes\b','Canvas 2D':r"getContext\(\s*['\"]2d|createCanvas\(|canvas-sketch|@napi-rs/canvas",'SVG':r'\<svg\b|svgNS\b|/2000/svg','WebGL':r'\bWebGL\w*|\.createShader\(','FFmpeg':r'\bffmpeg\b','Python':r'^from \w+ import|^import (numpy|PIL|imageio|cv2|argparse)','Manim':r'\bmanim\b','p5.js':r'\bp5\.|[\'"]p5[\'"]','Rough.js':r'\broughjs|rough\.canvas','CSS 动画':r'@keyframes|\.animate\('}
  tech=[n for n,pat in pats.items() if re.search(pat,t,re.I|re.M)]
  res.update(tech=tech,code=programs,prompt=prompts,license=licenses,docs=docs,kinds=dict(kinds))
  if sum(n.file_size for n in arc.infolist())<190000000:res['crc']=arc.testzip() is None
 return res
def index():
 a=ids('视频','mp4');b=ids('源码与提示词','zip')
 if set(b)-set(a):raise ValueError(str(set(b)-set(a)))
 with concurrent.futures.ThreadPoolExecutor(3) as pool:data=list(pool.map(one,[(k,a[k],b.get(k)) for k in sorted(a)]))
 cache.write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
 print('合计',len(data),'同名',sum(x['same'] for x in data),'有代码入口',sum(bool(x['code']) for x in data),'有提示类文件',sum(bool(x['prompt']) for x in data),'有许可线索',sum(bool(x['license']) for x in data),'CRC正常',sum(x.get('crc',False) for x in data));print(collections.Counter(t for x in data for t in x['tech']))
if __name__=='__main__':index()
