"""为本机总技能建立只读来源清单。记录内容摘要，不修改原片、模板和项目。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
from pathlib import Path
from collections import Counter
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
import hashlib, json, re, os, tarfile
H=FD.STATE
S=FD.S
BASE=S/'references'
K=FD.KODA
LAB=FD.LESSONS
AV=FD.AV/'library'
E=FD.E
MF=E/'MotionFace'
D=FD.MASTER
def read(p):return FD.expand(p,json.loads(p.read_text('utf-8-sig')))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,raw):
 t=p.with_name(p.name+'.new')
 t.write_bytes(raw);os.replace(t,p)
def save(p,x):put(p,json.dumps(x,ensure_ascii=False,indent=1).encode('utf8'))
def safe(p,base):
 if not p.resolve().is_relative_to(base.resolve()):raise ValueError('位置超出原库 '+str(p))
 return p
def verified_members(root,components):
 for archive in [root/'package.tgz']+[root/'members'/q['member']/'package.tgz' for q in components]:
  if not archive.is_file():return False
  with tarfile.open(archive,'r:*') as source:
   members=[m for m in source if m.isfile()]
   if not members:return False
   for m in members:
    f=safe(archive.parent/m.name,archive.parent)
    if not f.is_file() or f.stat().st_size!=m.size or sha(f)!=hashlib.file_digest(source.extractfile(m),'sha256').hexdigest():return False
 return True
def inspect_koda(i):
 key=i['id']
 if not re.fullmatch(r'[\w.-]+',key) or key.startswith('.'):raise ValueError(key)
 root=safe(K/'templates'/key,K/'templates')
 has=lambda p:p.is_file() and p.stat().st_size>0
 package=root/'package.tgz';digest=sha(package) if has(package) else ''
 prompt=has(root/'prompt.md')
 rec=[]
 for idx in sorted(root.glob('**/recipe/component*/*/index.html')):
  safe(idx,root)
  b=idx.parent
  if not has(b/'manifest.json') or not has(idx):continue
  try:m=read(b/'manifest.json')
  except (ValueError,OSError):continue
  f=idx.relative_to(root)
  rec.append(dict(html=f.as_posix(),sha=sha(idx),member=f.parts[1] if f.parts[0]=='members' else '',manifest=(b/'manifest.json').relative_to(root).as_posix(),params=[x.get('id') for x in m.get('variables',[]) if x.get('id')],api=any('fcComponent' in p.read_text('utf8',errors='replace') for p in [idx,*b.glob('*.js')]),layout=has(b/'fc-layout.js')))
 kind='成员配方' if i['kind']=='kit' else '模板配方'
 if not rec:kind='仅提示词' if prompt else '缺原件'
 if digest and i.get('package_sha256') and digest!=i['package_sha256']:kind='包摘要待核'
 if i['kind']=='kit' and rec and verified_members(root,rec):kind='成员配方'
 if rec and not prompt:kind='缺提示词'
 if (root/'.promptonly').exists():kind='仅提示词'
 sig=hashlib.sha256()
 for f in sorted(root.rglob('*')):
  if f.is_file() and f.name not in {'.ok','.promptonly'}:
   safe(f,root);sig.update((f.relative_to(root).as_posix()+' '+sha(f)+'\n').encode())
 return dict(tree=sig.hexdigest(),id=key,title=i['title'],kind=i['kind'],status=kind,package=digest,components=rec,cover=has(K/'gallery/covers'/(key+'.jpg')),preview=has(K/'gallery/previews'/(key+'.mp4')),prompt=prompt,content=has(root/'content.json'),summary=i.get('summary','')[:200],tags=i.get('tags',[]),discovery=i.get('discovery') or {})
def main():
 idx=read(BASE/'koda-index.json')
 z=read(K/'data/templates.json')['items']
 print('原始配方与离线目录',len(z),len(idx['items']))
 print('参数目录',len(read(BASE/'koda-parameters.json')))
 print('个人参考目录',FD.REF)
if __name__=='__main__':main()
