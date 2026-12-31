"""按动作、字效、讲解或时间找到原片、实作档案与源码。原件只读。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import argparse,json,re,hashlib,sys,os,datetime,zipfile,io
from pathlib import Path
ROOT=Path(__file__).resolve().parent
LIB=FD.LESSONS
def load(p):
 return FD.expand(p,json.loads(p.read_text('utf-8-sig')))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def find(table,words,n):
 q=' '.join(words).strip().lower()
 if not q:return table[:n]
 out=[]
 for x in table:
  t=' '.join(str(v) for k,v in x.items() if k not in ('sha','path','video','source','files','repo','url')).lower()
  if q in {str(x.get('id','')).lower(),str(x.get('no','')),str(x.get('name','')).lower(),str(x.get('no','')).zfill(2)} or (x.get('sha','').startswith(q) and len(q)>5):priority=999
  else:priority=10*int(q in t)+sum((1 if w in t else 0) for w in q.split())
  if priority:out.append((priority,x))
 return [x for _,x in sorted(out,key=lambda p:-p[0])][:n]
def resolve_clip(x):
 f=FD.REF/x['file']
 if f.is_file() and sha(f)==x['sha']:return str(f)
 try:
  b=load(FD.AV/'library/参考索引.json')['已学']
  found=next((n for n,row in b.items() if row['学习引用']==x['sha']),None)
  if not found:return None
  p=FD.REF/found
  if not p.is_file():return None
  return str(p)
 except (OSError,ValueError,KeyError):return None
def showref(x,effects,styles):
 m=x['motion']
 return {'索引序号':x['no'],'标题':x['title'],'来源':x['sha'][:12],'可调回看':(LIB/'本机回查.html').as_uri()+'#r-'+str(x['no']-1),'文件':resolve_clip(x) or '原位置有变化，先 refbank.py sync --prepare',
  '原片秒':m['时刻'],'动作':m['动画'],'转场':m['转场'],'色光':m['风格'],'原档声画':x['sound'],'改法':m['改造'],
  '字与字幕':x['typeNote'],'案例讲法':x['why'],'避免':x['avoid'],'配字候选':[styles[i-1]['name'] for i in x['style']],
  '实现候选':[i+' '+effects[i]['title']+('（仅视频）' if not effects[i]['source'] else '') for i in x['effects'] if i in effects],
  '回查':['refbank.py '+op+' '+x['sha'][:12]+' --at '+str(m['时刻'][len(m['时刻'])//2]) for op in ['get','cue']]}
def issue(folder,subject,source,solution,proof):
 if not all(str(v).strip() for v in [subject,source,solution,proof]):raise ValueError('写清现象、原因、修正、复验实物。')
 f=Path(proof).resolve(strict=True)
 if not f.is_file():raise ValueError('复验实物必须存在。')
 d=folder.resolve(strict=True);p=d/'动效错题本.jsonl'
 if p.is_symlink():raise ValueError('请在项目实际目录记录问题。')
 item=dict(时间=datetime.datetime.now().astimezone().isoformat(timespec='seconds'),现象=subject,原因=source,修改=solution,实物=str(f),摘要=sha(f))
 with p.open('a',encoding='utf8') as fp:fp.write(json.dumps(item,ensure_ascii=False)+'\n')
 return item
def local_notes(p,question):
 if not question.strip():raise ValueError('需要明确问题。')
 raw=load(p)
 if not isinstance(raw,list):raise ValueError('应提供资料条目数组。')
 data=[]
 for r in raw:
  for k in ['来源','依据','结论','限制']:
   if not isinstance(r.get(k),str) or not r[k].strip():raise ValueError('缺有效的'+k)
  # 只取归纳和定位信息，不复制原素材，也不打开链接。
  data.append({k:r[k].strip() for k in ['来源','依据','结论','限制']})
 return {'问题':question,'资料摘要':data,'本地资料文件SHA256':sha(p),'回收方式':'核对原出处、日期与适用边界。相互矛盾的保留两种说法。未发送到网页。'}
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('mode',choices=['参考','字效','实作','课程','逐句','工具','自检','错题','回收','查源码'])
 ap.add_argument('words',nargs='*');ap.add_argument('--limit',type=int,default=3)
 ap.add_argument('--at',type=float);ap.add_argument('--file',type=Path);ap.add_argument('--entry');ap.add_argument('--dir',type=Path,default=Path.cwd())
 ap.add_argument('--cause',default='');ap.add_argument('--fix',default='')
 a=ap.parse_args();q=' '.join(a.words);n=max(1,a.limit)
 st=load(LIB/'type31.json');ref=load(LIB/'refs47.json');e=load(LIB/'effect-index.json');ef={x['id']:x for x in e}
 lessons=load(LIB/'seven.json');reg=load(LIB/'installed.json')
 if a.mode=='参考':out=[showref(x,ef,st) for x in find(ref,a.words,n)]
 elif a.mode=='字效':
  out=[dict(x,第二课秒=x['time'],可调回看=(LIB/'本机回查.html').as_uri()+'#t-'+str(x['no']-1),实现=str(LIB/'type-motion.js')) for x in find(st,a.words,n)]
 elif a.mode=='实作':
  out=[]
  for d in find(e,a.words,n):
   out.append({'编号':d['id'],'名称':d['title'],'视频':d['video'],'对应包':d['source'] or '仅视频','技术线索':d['tech'],'源码入口':d['code'][:9],'授权线索':d['license'][:5],'提示词线索':d['prompt'][:5]})
 elif a.mode=='查源码':
  x=ef[q.zfill(3)]
  if not x['source']:raise ValueError('未配套源码。')
  with zipfile.ZipFile(x['source']) as z:
   paths=[p for p in z.namelist() if not p.startswith('__MACOSX/') and not p.endswith('/')]
   nested=[k for k in x['code']+x['prompt']+x['license'] if '!/' in k]
   if not a.entry:out=paths+nested
   elif a.entry in nested:
    arc,sub=a.entry.split('!/',1)
    if arc not in paths or z.getinfo(arc).file_size>15000000 or Path(sub).suffix.lower() not in ('.js','.ts','.tsx','.jsx','.mjs','.cjs','.css','.py','.json','.md','.txt','.html','.glsl'):raise ValueError('只读取已列出的文本入口。')
    with zipfile.ZipFile(io.BytesIO(z.read(arc))) as z2:
     with z2.open(sub) as f:out={'来源':x['source'],'包内路径':a.entry,'只读节选':f.read(min(n*1000,64000)).decode('utf-8-sig','replace')}
   else:
    if a.entry not in paths or Path(a.entry).suffix.lower() not in ('.js','.ts','.tsx','.jsx','.mjs','.cjs','.css','.py','.json','.md','.txt','.html','.glsl'):raise ValueError('仅在当前包查看明确列出的文本入口。')
    with z.open(a.entry) as f:out={'来源':x['source'],'包内路径':a.entry,'只读节选':f.read(min(n*1000,64000)).decode('utf-8-sig','replace')}
 elif a.mode=='工具':
  out=[{k:x.get(k) for k in ['name','kind','state','use','repo','rev','path']} for x in find(reg,a.words,n)]
 elif a.mode=='逐句':
  out=[]
  for x in load(LIB/'cues.json'):
   if q.isdecimal() and int(q)!=x['id']:continue
   items=[s for s in x['cues'] if (a.at is None or s['start']<=a.at<s['end']) and (not q or q.isdecimal() or q.lower() in s['summary'].lower())]
   if not items and q.isdecimal() and a.at is not None and 0<=a.at<=max(x['seconds'],x['audio']):
    out.append({'课':x['id'],'原片':x['file'],'提示':'此秒未落在已标口播内，回原片看动作和停顿。'})
   elif items:out.append({'课':x['id'],'原片':x['file'],'要点转述与原声短段':items if q.isdecimal() else items[:n]})
 elif a.mode=='课程':
  out=[]
  for x in lessons:
   if q.isdecimal() and int(q)!=x['id']:continue
   t=[s for s in x['sections'] if (a.at is None or s[0]<=a.at<s[1]) and (q.isdecimal() or not q or q.lower() in s[2].lower() or q in x['title'])]
   if t:out.append({'课':x['id'],'名称':x['title'],'原片':x['file'],'片段':t if q.isdecimal() else t[:n]})
 elif a.mode=='错题':
  if not a.file:raise ValueError('用 --file 指向复验实物。')
  out=issue(a.dir,q,a.cause,a.fix,a.file)
 elif a.mode=='回收':
  if not a.file:raise ValueError('用 --file 指向本地资料 JSON。')
  out=local_notes(a.file,q)
 else:
  broken=[]
  for x in reg:
   for k,v in x['files'].items():
    p=Path(x['path'])/k
    if not p.is_file() or sha(p)!=v:broken.append(str(p))
  bad=[x['no'] for x in ref if not resolve_clip(x)]
  lost=[x['id'] for x in e if not Path(x['video']).is_file() or (x['source'] and not Path(x['source']).is_file())]
  lbad=[x['id'] for x in lessons if not Path(x['file']).is_file()]
  cues=load(LIB/'cues.json')
  for x,z in zip(cues,lessons,strict=True):
   if x['sha']!=z['sha'] or x['sections']!=z['sections'] or not x['cues']:broken.append('第'+str(x['id'])+'课要点和原始时间不匹配')
   prev=0
   for block in x['cues']:
    if block['first']!=prev+1 or block['last']-prev!=len(block['clips']):broken.append('第'+str(x['id'])+'课录音短段不连续')
    prev=block['last']
  out={'课程':len(lessons),'要点':sum(len(x['cues']) for x in cues),'短段':sum(len(s['clips']) for x in cues for s in x['cues']),'教学原片另备':lbad,'参考':len(ref),'待核参考':bad,'字效':len(st),'特效视频':len(e),'有对应包':sum(bool(x['source']) for x in e),'特效缺件':lost,'配套技能入口':len(list((FD.PACK/'技能').glob('*/SKILL.md')))-1,'方法课原有Skill':sum(x['kind']=='Skill' for x in reg),'登记内容不一致':broken}
  if any((broken,bad,lost,lbad)):print(json.dumps(out,ensure_ascii=False));return 2
 print(json.dumps(out,ensure_ascii=False,indent=1));return 0
if __name__=='__main__':
 try:sys.exit(main())
 except (ValueError,KeyError,OSError) as e:sys.exit(str(e))
