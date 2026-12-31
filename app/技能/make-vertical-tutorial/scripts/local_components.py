"""总技能的本地组件取用和实测校验。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
from resource_scan import H,S,K,BASE,LAB,AV,E,read,sha,save
from pathlib import Path
import functools,hashlib,shutil,tempfile,json,re,math
LIB=S/'assets/fx'
PLUS=S/'assets/local-koda/templates'
@functools.cache
def reports():
 return read(BASE/'补充模板实测.json'),read(BASE/'本地效果实测.json')
def digest(d):
 return hashlib.sha256(json.dumps([(p.relative_to(d).as_posix(),sha(p)) for p in sorted(d.rglob('*')) if p.is_file() and '__pycache__' not in p.parts],ensure_ascii=False).encode()).hexdigest()
def safeout(path):
 out=path.resolve()
 if out.exists() or any(out.is_relative_to(p.resolve()) for p in (S,K,E,AV,LAB,FD.REF)):raise ValueError('只接受原库外的新目录')
 out.parent.mkdir(parents=True,exist_ok=True);return out
def inputs(i,z):
 return read(PLUS/i['id']/z['manifest'])['variables']
def copy_template(i,a):
 n=i['id'];z=reports()[0][n];root=PLUS/n
 if not z['ok'] or digest(root)!=z['digest'] or z['tree']!=i['tree']:raise ValueError('原件或补充实现有变化，先复测。')
 if a.member or a.preset or a.presets:raise ValueError('补充组件用 --set 传参，无套件和预设')
 spec=inputs(i,z)
 if not a.out:
  if a.set:raise ValueError('设置参数需要 --out')
  print(i['title'],z['mode'],str(root),json.dumps(spec,ensure_ascii=False,indent=1));return
 if a.params:raise ValueError('列参数请省略 --out')
 params={q['id']:q['default'] for q in spec if 'default' in q} if not i['components'] else {}
 for opt in a.set:
  name,sep,v=opt.partition('=');q=next((t for t in spec if t['id']==name),None)
  if not sep or not q:raise ValueError('参数名有误 '+name)
  if q['type']=='number':
   v=float(v)
   if not math.isfinite(v) or v<q.get('min',-math.inf) or v>q.get('max',math.inf):raise ValueError(name)
  if q['type']=='boolean':
   if v.lower() not in ('true','false'):raise ValueError(name)
   v=v.lower()=='true'
  if name in ('accent','background') and not i['components'] and not re.fullmatch(r'#[a-fA-F0-9]{6}',v):raise ValueError(name)
  if name=='images':json.loads(v)
  if name in ('scale','duration') and isinstance(v,float) and v<=0:raise ValueError(name)
  params[name]=v
 dest=safeout(a.out)
 with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
  tmp=Path(temp)/'copy';shutil.copytree(root,tmp,ignore=shutil.ignore_patterns('__pycache__'))
  if digest(tmp)!=z['digest']:raise ValueError('副本校验失败')
  save(tmp/'call.json',params)
  if not i['components']:(tmp/'props.js').write_text('window.localProps='+json.dumps(params,ensure_ascii=False),encoding='utf8')
  save(tmp/'Koda-来源.json',dict(id=n,title=i['title'],status=z['mode'],root=str(root),original=str(K/'templates'/n),sha256=z['digest'],entries=[z['html']],params='call.json',note='按键入值调用 setProps 和 frame。示例须替换。独立组件计入自编动画，不冒称原版。'))
  tmp.rename(dest)
 print(n,z['mode'],dest/z['html'])
def fxroot(i):return LIB/(i['kind']+'s')/i['name']
def copy_fx(i,dest):
 z=reports()[1][i['name']];root=fxroot(i);typ=z['type'];ctrl=typ=='参数控制';audio=typ=='音频处理'
 if i['id']!=z['id'] or not z['ok'] or sha(BASE/'koda-parameters.json')!=z['catalog']:raise ValueError('效果目录已变，需复查')
 dest=safeout(dest)
 with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
  d=Path(tmp)/'copy';d.mkdir()
  if not (ctrl or audio):
   for name in ('manifest.json','index.js'):shutil.copyfile(root/name,d/name)
   if sha(d/'index.js')!=z['sha256'] or sha(d/'manifest.json')!=z['manifest']:raise ValueError('组件有变化，先复测')
  host='audio_fx.py' if audio else 'fx-host.js';shutil.copyfile(LIB/host,d/host)
  if sha(d/host)!=z['host']:raise ValueError('调用程序有变化，请先复测')
  desc=i if ctrl or audio else {**i,**read(d/'manifest.json')}
  save(d/'effect.json',[desc]);save(d/'测试参数.json',z['params'])
  if not audio:
   (d/'fx-meta.js').write_text('window.fxMeta='+json.dumps(desc,ensure_ascii=False)+';',encoding='utf8')
   (d/'启动.js').write_text("""(function(){
 const src=document.currentScript.src;const meta=window.fxMeta;
 window.fxReady=LocalFX.load(meta,new URL('index.js',src).href)
})()""",encoding='utf8')
   if i['name'] in ('brightness','saturate','blur','zoom','dissolve','push','wipe'):shutil.copy(S/'assets/koda-local.mjs',d)
  shutil.copy(BASE/'本机组件调用.md',d/'使用说明.md')
  save(d/'Koda-效果来源.json',dict(id=i['id'],catalog=str(BASE/'koda-parameters.json'),digest=z['catalog'],implementation=z['origin'],code=z.get('sha256',z['host']),host=z['host'],note='实际时间线另登记。测试参数含合成输入，仅供检查。'))
  d.rename(dest)
 print(i['id'],z['origin'],dest)
