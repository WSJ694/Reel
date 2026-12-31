"""视频制作总技能的本机检索、原件核查和工程取用。无网络，不启动剪辑器。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import argparse,sys,subprocess,tempfile,os,re,shutil,hashlib,json
from pathlib import Path
from resource_scan import H,S,K,BASE,LAB,AV,E,MF,D,read,sha,save,put,inspect_koda,safe
from collections import Counter
import local_components as lc
SUP,FX=lc.reports()
ZHTIPS=read(BASE/'技能中文.json')
FX_ZH=read(BASE/'效果中文.json')
FX_CAT=read(BASE/'效果分类.json')
snapshot=BASE/'制作要求全文.md'
def add(a,group,key,title,state,text,source=None,extra=(),media='',image='',seek=0,copy='',hit=''):
 x={'g':group,'id':str(key),'t':title,'s':state,'d':text,'links':[],'key':hit}
 for name,p in ([('原件',source)] if source else [])+list(extra):
  if not p:continue
  u=str(p) if str(p).startswith('https://') else Path(p).absolute().as_uri()
  x['links'].append([name,u])
 if media:x.update(video=Path(media).absolute().as_uri(),at=seek)
 if image:x['img']=Path(image).absolute().as_uri()
 if copy:x['cmd']=copy
 a.append(x)
def probes():
 p=BASE/'koda-probe.json'
 return {(x['id'],x['html'],x['tree']):x for x in read(p)} if p.exists() else {}
def kstatus(i,tests):
 if i['id'] in SUP:
  z=SUP[i['id']]
  return z['mode']+(' · 通过' if z['ok'] and z['tree']==i['tree'] else ' · 需复测')
 if not i['components']:return i['status']
 z=[tests.get((i['id'],q['html'],i['tree'])) for q in i['components']]
 if not all(z):return i['status']+' · 待测'
 if all(x['ok'] for x in z) and any(x.get('inputs') for x in z):return i['status']+' · 传参通过'
 return i['status']+(' · 接口通过' if all(x['ok'] for x in z) else ' · 需补素材或复查')
def documents(a):
 raw=(D if D.is_file() else snapshot).read_text('utf-8-sig')
 for j,p in enumerate(re.split(r'(?m)(?=^## )',raw)):
  h,b=p.strip().split('\n',1)
  if j==0:h='总则与画幅';b=b.split('# 我的短视频制作要求',1)[-1]
  add(a,'制作要求',str(j).zfill(2),h.lstrip('# '),'总要求',b.strip(),D if D.is_file() else snapshot)
 for p in sorted(BASE.glob('*.md')):
  if p==snapshot:continue
  body=p.read_text('utf-8-sig')
  add(a,'制作要求',p.stem,body.splitlines()[0].lstrip('# '),'操作手册',body,p)
def resources():
 return FD.cards()
def cmd(text):return f'"{sys.executable}" -B -X utf8 "{S/"scripts/studio.py"}" '+text
def status():
 import video_memory
 rows=video_memory.snapshot()
 print('分区索引',video_memory.counts(rows),'，当前版本',video_memory.version(rows))
 print('便携版内容',dict(Counter(x['g'] for x in resources())))
 idx=read(BASE/'koda-index.json')
 print('配方清单和加载器核对','一致' if sha(K/'data/templates.json')==idx['index'] and sha(K/'scripts/use.py')==idx['loader'] else '有更新，请核实')
 print('用户数据',FD.STATE)
 print('示例和原配方状态沿用原库。正式使用前请核代码、媒体、字体和许可。')
def lookup(args):
 if not args.editable and args.bank in (None,'长期记忆'):
  import video_memory
  hits=video_memory.lookup(video_memory.live(video_memory.snapshot()),args.query)
  if args.bank=='长期记忆':
   hits=[x for x in hits if not video_memory.ruleset(x)]
   if not hits:print('长期记忆没有匹配。')
   for x in hits[:args.limit]:print(video_memory.brief([x],args.detail))
   return
  for x in hits[:2]:print(x['记录类型'],x['编号'],x['标题'],'·',x['状态'])
 words=args.query.casefold().split();out=[]
 for x in resources():
  if args.bank and args.bank!=x['g']:continue
  if args.editable and (x['g']!='Koda 灵感' or x.get('origin')=='独立组件' or '通过' not in x['s']):continue
  parts=[x[k].casefold() for k in ['id','t','s','d','key','g']]
  if not all(any(t in p for p in parts) for t in words):continue
  rank=sum(next(k for k,p in enumerate(parts) if t in p) for t in words)
  out.append((0 if args.query.casefold() in parts[:2] else 1,rank,x))
 for _,__,x in sorted(out,key=lambda row:row[:2])[:args.limit]:
  print(x['g'],x['id'],x['t'],'·',x['s']);print(' ',x['d'] if args.detail else ' '.join(x['d'].split())[:115])
  if args.detail:print(*(url for _,url in x['links']),sep='\n')
  if x.get('cmd'):print(' ',x['cmd'])
 if not out:print('本地未匹配，换短 ID 或去掉筛选条件。')
def koda(a):
 idx=read(BASE/'koda-index.json')
 if sha(K/'scripts/use.py')!=idx['loader'] or sha(K/'data/templates.json')!=idx['index']:raise ValueError('原库已变，请核对变更并刷新索引')
 i=next((x for x in idx['items'] if x['id']==a.id),None)
 if not i:raise ValueError('找不到精确模板 ID，先 search 检索。')
 r=K/'templates'/i['id']
 if i['id'] in SUP:return lc.copy_template(i,a)
 if i['status'] not in ('模板配方','成员配方'):raise ValueError(i['status']+'，不作为可编辑模板。参考 '+str(r/'prompt.md'))
 if inspect_koda(i)['tree']!=i['tree']:raise ValueError('模板已有变动，请先刷新和核实。')
 comps=[q for q in i['components'] if not a.member or q['member']==a.member]
 if not comps:raise ValueError('套件成员不匹配。')
 args=[sys.executable,'-X','utf8','-B',str(K/'scripts/use.py'),i['id']]
 if a.member:args+=['--member',a.member]
 if not a.out:
  if a.preset or a.set:raise ValueError('需要 --out 指定新工作目录。')
  return subprocess.call(args+['--list-presets' if a.presets else '--list-params'])
 if a.params or a.presets:raise ValueError('列出参数时请省略 --out。')
 if a.preset:args+=['--preset',a.preset]
 if i['id']=='b66-mention-chip' and not any(k.startswith('icon=') for k in a.set):args+=['--set','icon=assets/editor.svg']
 for kv in a.set:args+=['--set',kv]
 dest=a.out.resolve()
 if dest.exists() or any(dest.is_relative_to(p.resolve()) for p in [K,E,S,FD.REF,LAB,AV]):raise ValueError('只接受各库外尚不存在的新工作目录。')
 dest.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='.koda-',dir=dest.parent) as tmp:
  out=Path(tmp)/'copy'
  res=subprocess.run(args+['--out',str(out)],capture_output=True,encoding='utf8')
  if res.returncode or 'unknown parameter id:' in res.stdout:
   raise ValueError(next((ln for ln in res.stdout.splitlines() if 'unknown parameter id:' in ln),res.stderr[-250:] or res.stdout[:210] or '参数或预设错误'))
  if not all((out/q['html']).is_file() and sha(out/q['html'])==q['sha'] for q in comps):raise ValueError('复制的入口与所选模板不一致。')
  if (a.set or a.preset) and not (out/'call.json').is_file():raise ValueError('未生成参数文件，已停止取用。')
  tested=[probes().get((i['id'],q['html'],i['tree']),{}).get('inputs') for q in comps]
  receipt=dict(testedInputs=[x for x in tested if x],id=i['id'],title=i['title'],status=kstatus(i,probes()),root=str(r),sha256=i['tree'],package=i['package'],mode=i['status'],entries=[q['html'] for q in comps],member=a.member,proof=str(r/('content.json' if i['content'] else comps[0]['manifest'])),params='call.json' if (out/'call.json').exists() else None,note='仅为取用凭据。须核实许可、修改和实际落点。')
  save(out/'Koda-来源.json',receipt);out.rename(dest)
 print(i['title'],dest,'\n',receipt['status'],'\n',*receipt['entries'])
def fx(a):
 desc=next((x for x in read(BASE/'koda-parameters.json') if x['id']==a.id),None)
 if not desc:raise ValueError('未匹配到效果 ID。')
 print(json.dumps(desc,ensure_ascii=False,indent=1))
 if not a.out:return
 return lc.copy_fx(desc,a.out)
def main():
 ap=argparse.ArgumentParser(description=__doc__);sub=ap.add_subparsers(dest='op',required=True)
 sub.add_parser('status');b=sub.add_parser('build');options=b.add_mutually_exclusive_group();options.add_argument('--refresh',action='store_true');options.add_argument('--documents-only',action='store_true',help='只刷新现有 library.js 中的制作要求')
 f=sub.add_parser('search');f.add_argument('query');f.add_argument('--bank');f.add_argument('--limit',type=int,default=4);f.add_argument('--detail',action='store_true');f.add_argument('--editable',action='store_true')
 k=sub.add_parser('koda');k.add_argument('id');k.add_argument('--member');k.add_argument('--out',type=Path);k.add_argument('--set',action='append',default=[]);k.add_argument('--preset');k.add_argument('--presets',action='store_true');k.add_argument('--params',action='store_true')
 m=sub.add_parser('mf');m.add_argument('id');m.add_argument('--repo');m.add_argument('--out',type=Path)
 v=sub.add_parser('fx');v.add_argument('id');v.add_argument('--out',type=Path)
 q=sub.add_parser('source');q.add_argument('id');q.add_argument('--out',type=Path)
 a=ap.parse_args()
 if a.op in ('source','mf') and a.out and not getattr(a,'repo',None):
  sys.path.insert(0,str(S/"scripts"))
  import reel_component
  _,_,aux=reel_component.locate()
  if a.id in aux and (aux[a.id].split('/')[-1].startswith('MF-')==(a.op=='mf')):
   return subprocess.call([sys.executable,'-B','-X','utf8',str(S/'scripts/reel_component.py'),a.id,'--out',str(a.out)])
  if a.op=='source':raise ValueError('此项请使用工作台的原包取用按钮。')
 if a.op=='search':lookup(a)
 if a.op=='koda':return koda(a)
 if a.op=='status':status()
 if a.op=='build':raise ValueError('请在开发工程中生成分发目录，便携版不重写随附索引。')
 if a.op=='fx':fx(a)
 if a.op=='source':return subprocess.call([sys.executable,'-X','utf8',str(S/'scripts/video_lab.py'),'实作',a.id,'--limit','1'])
 if a.op=='mf':
  if not re.fullmatch('[a-fA-F0-9]{8}',a.id):raise ValueError('需要 8 位案例短 ID。')
  if a.out and any(a.out.resolve().is_relative_to(p.resolve()) for p in (K,S,E,AV,LAB,FD.REF)):raise ValueError('请使用库外新工作目录。')
  if not (MF/'tools/prepare.py').is_file():raise ValueError('本版本未带该工具，请在 MotionFace 案例中核实授权并查看已附仓库。')
  return subprocess.call([sys.executable,'-X','utf8',str(MF/'tools/prepare.py'),a.id,*([str(a.out)] if a.out else []),'--lean',*(['--repo',a.repo] if a.repo else [])])
if __name__=='__main__':
 try:sys.exit(main())
 except (OSError,ValueError,KeyError) as e:sys.exit(str(e))
