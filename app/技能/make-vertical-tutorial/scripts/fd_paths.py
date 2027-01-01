from pathlib import Path
import os,json,sys
S=Path(__file__).resolve().parents[1]
PACK=S.parents[1]
DEFAULT = (Path.home()/'Library/Application Support/Reel/Workspace' if sys.platform=='darwin'
           else Path(os.environ.get('LOCALAPPDATA') or Path.home()/'AppData/Local')/'FrameDesk'/'Complete')
STATE=Path(os.getenv('FD_DATA') or DEFAULT).resolve()
ASSETS=PACK/'资源'
KODA=ASSETS/'flova-koda-inspirations'
E=ASSETS/'特效复刻成果'
LESSONS=S/'references/lesson-tools'
EXT=STATE/'外部工具'
REF=STATE/'参考视频'
AV=STATE/'AVReview'
MASTER=S/'references/制作要求全文.md'
def link(url):
 if isinstance(url,str) and url.startswith(('技能/','资源/','程序/')):
  p=(PACK/url).resolve()
  if p.is_relative_to(PACK) and p.exists():return p.as_uri()
  return ''
 return url
def cards(resolve_uids=None):
 # 默认检查全部本地路径。仅读取选材信息时传空集合，详情页只展开本页条目。
 # 非空参数不会过滤掉其他条目，保留完整索引用于核对重复、失效和缺失的编号。

 p=S/'assets/library.js'
 raw=p.read_text('utf-8-sig').strip()
 rows=json.loads(raw.removeprefix('window.STUDIO=').removesuffix(';'))['items']
 for x in rows:
  if resolve_uids is not None and (x['g']+'|'+x['id']) not in resolve_uids:continue
  x['links']=[[n,path] for n,u in x.get('links',[]) if (path:=link(u))]
  for k in ('video','img'):
   if k in x:x[k]=link(x[k])
  if 'cmd' in x:x['cmd']=x['cmd'].replace('{ROOT}',str(PACK))
 return rows
def general():
 f=S/'assets/general-rules.js'
 return json.loads(f.read_text('utf-8-sig').strip().removeprefix('window.WORK_RULES=').removesuffix(';')) if f.is_file() else []
def expand(p,d):
 if p.parent==LESSONS and isinstance(d,list):
  for x in d:
   for k in ('source','video','path','file'):
    val=x.get(k)
    if not val:continue
    if val.startswith(('资源/','技能/')):x[k]=str(PACK/val)
    elif val.startswith('当前用户/'):x[k]=str(STATE/val.split('/',1)[1])
 return d
