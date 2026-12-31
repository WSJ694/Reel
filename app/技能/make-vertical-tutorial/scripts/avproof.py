"""Full visual/audio coverage. File integrity and human/agent review are separate."""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
from pathlib import Path
import json, hashlib, subprocess, sys, wave, math, re, struct
ROOT=FD.AV
CACHE=ROOT/'full-v1'
LIB=(FD.REF).resolve()
def read(p):return json.loads(p.read_text('utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def require(ok,msg):
 if not ok:raise ValueError(msg)
def prepare(path):
 rc=subprocess.run([str(ROOT/'env/Scripts/python.exe') if (ROOT/'env/Scripts/python.exe').is_file() else sys.executable,'-X','utf8',str(FD.S/'scripts/fullav.py'),str(path)]).returncode
 require(not rc,'全量音画生成不完整，须处理报错并重跑 media。')
def material(d,cfg,notes,stage):
 if stage=='study':
  for x in notes.get('苹果官网',[]):
   require(x.get('原片'),'苹果官网参考须记录合规可读取的原片位置，不能用链接代替看听')
   yield x['片名'],(d/x['原片']).resolve(),None,x.get('声音')!='无音轨'
  for n in notes.get('选题原片',[]):
   yield '选题 '+Path(n).name,(d/n).resolve(),None,None
 elif stage in ('rough','final'):
  name='粗剪' if stage=='rough' else '成片'
  yield name,(d/notes[name]['文件']).resolve(),None,None
def pack(folder,key,audio=None):
 m=read(folder/'index.json');sync=folder/'sync';s=read(sync/'map.json')
 require(m['schema']==1 and m['sha']==key and s['schema']==4 and s['index']==sha(folder/'index.json'),'来源、索引或对齐版本不匹配')
 for root,entries in ((folder,m['files']),(sync,s['hashes'])):
  for n,h in entries.items():
   require(Path(n).name==n and sha(root/n)==h,'分段缺失或被改动 '+n)
 pts=read(folder/'pts.json');vs=pts['video'];aa=pts['audio'];rate=m['rate']
 require(len(vs)==m['frames']>0 and all(x[0]<y[0] for x,y in zip(vs,vs[1:])),'画面时间轴异常')
 require(len(pts['alerts'])==m['alerts'] and (audio is None or bool(aa)==audio),'音轨或异常清单不一致')
 def cover(rows,total,check):
  pos=0
  for row in rows:
   n,i,k=row[:3]
   require(i==pos and k>i and k<=total,'分段缺失或重叠 '+n)
   check(n,i,k);pos=k
  require(pos==total,'片尾未覆盖')
 def page(n,i,k):
  require(n in m['files'],'未登记帧页')
  with (folder/n).open('rb') as f:w,h=struct.unpack('>II',f.read(24)[16:24])
  cw,ch=m['size'];c=m['columns']
  require(w==(cw+2)*c and h==(ch+2)*math.ceil((k-i)/c),'帧页尺寸错误')
 cover(m['pages'],len(vs),page)
 def wav(n,i,k):
  require(n in s['hashes'],'未登记声音')
  with wave.open(str(sync/n),'rb') as f:
   require((f.getframerate(),f.getnchannels(),f.getnframes())==(rate,m['channels'],k-i),'声音片段长度或声道不符')
 pos=0
 for t,off,n,stamp in aa:
  require(off==pos and n>0,'原声音频块不连续');pos+=n
 require(pos==m['samples'] and (folder/'source.f32').stat().st_size==4*pos*m['channels'],'原声样本数不符')
 cover(m['wavs'],pos,wav);cover(s['tracks'],s['length'],wav)
 require(len(s['windows'])==len(s['tracks']) if rate else not s['tracks'],'对齐段数异常')
 t0=min(m['start'],aa[0][0]) if aa else m['start']
 if rate:t0=round(t0*rate)/rate
 stop=max(m['end'],max((t+n/rate for t,_,n,_ in aa),default=m['end']))
 require(s['start']==t0 and s['end']==stop,'音画首尾与原始时间戳不一致')
 require(not rate or s['length']==round(stop*rate)-round(t0*rate),'对齐总样本数错误')
 expected=[set() for _ in s['windows']]
 for ts,off,num,_ in aa:
  sample=round(ts*rate)-round(t0*rate)
  win=8*rate
  for j in range(sample//win,(sample+num-1)//win+1):
   left=max(0,j*win-sample);right=min(num,(j+1)*win-sample)
   for ix in range((off+left)//win,(off+right-1)//win+1):
    expected[j].add(m['wavs'][ix][0])
 cur=s['start'];pages=set();sounds=set();tracks=set();ordinal=0
 for l,r,names,aligned,raw in s['windows']:
  require(l==cur and r>l,'连续窗口有缺口');cur=r
  require(l==t0+ordinal*8 and r==min(stop,t0+8*(ordinal+1)),'时间窗边界偏移')
  require(names==[n for n,i,k,*_ in m['pages'] if vs[i][0]<r and (vs[k][0] if k<len(vs) else m['end'])>l],'跨窗帧页错位')
  require(raw==sorted(expected[ordinal]),'跨窗原声错位')
  require((aligned is None and not rate) or (rate and s['tracks'][ordinal]==[aligned,ordinal*8*rate,min(s['length'],(ordinal+1)*8*rate)]),'跨窗对齐轨错位')
  ordinal+=1
  pages.update(names);sounds.update(raw)
  if aligned:tracks.add(aligned)
 require(abs(cur-s['end'])<.0001 and pages=={x[0] for x in m['pages']} and sounds=={x[0] for x in m['wavs']} and tracks=={x[0] for x in s['tracks']},'窗口索引遗漏画面或声音')
 return dict(版本=sha(sync/'map.json'),窗口=len(s['windows']),帧数=m['frames'],原声样本=pos,需核异常=m['alerts'],微差复查=bool(not m['alerts'] and (s['gaps'] or s['overlaps'] or any(m['delta']))),来源=key)
def proof(row,meta):
 from supervision import detail
 require(isinstance(row,dict) and row.get('版本')==meta['版本'],'未绑定本版音画')
 count=0;seen=set()
 for seg in row.get('段落',[]):
  i,j=seg['首窗'],seg['末窗']
  require(type(i)==type(j)==int and i==count+1 and i<=j<=meta['窗口'],'未连续覆盖或存在重复窗口')
  require(detail(seg.get('画面')) and detail(seg.get('声画')) and seg['画面']!=seg['声画'],'缺画面或声画关系观察')
  pair=(seg['画面'],seg['声画'])
  require(pair not in seen,'重复观察');seen.add(pair)
  count=j
 require(count==meta['窗口'],'缺少实际看听段落')
 if meta['需核异常'] or meta.get('微差复查'):require(detail(row.get('异常核实')),'时间戳或尾差异常须对照原片说明实际影响，未确认不可通过')
 return seen
def evidence(d,cfg,notes,stage):
 result={};seen=set()
 for n,p,key,audio in material(d,cfg,notes,stage):
  require(p.is_file(),f'缺原片 {p}')
  k=sha(p)
  require((not key or k==key) and k not in result,'来源已变或重复，请重新核实 '+n)
  m=pack(CACHE/k,k,audio)
  log=d/'音画实查'/stage/(k+'.json')
  require(log.is_file(),'主创须实际逐窗看听并记录 '+n)
  row=read(log)
  require(row.get('项目ID')==cfg['项目ID'],'不能沿用旧项目审看记录')
  observations=proof(row,m)
  require(not observations.intersection(seen),'不同片出现重复实查记录')
  seen.update(observations);result[k]=dict(m,名称=n,主创记录=sha(log))
 return result
def independent(d,phase,items,rows):
 used=set()
 require(isinstance(rows,dict) and set(rows)==set(items),'独立音画核查缺项')
 for h,m in items.items():
  own=proof(rows[h],m)
  other=proof(read(d/'音画实查'/phase/(h+'.json')),m)
  require(not own.intersection(other|used),'独立核对须有自己的观察')
  used.update(own)
def catalog(d,stage,build=False,*,fresh=False):
 cfg=read(d/'本期来源.json');notes=read(d/'本期核对.json')
 lines=[]
 if stage=='study':
  import refbank
  lines=refbank.sync_project(d,cfg,notes,build,fresh=fresh)
 for n,p,key,audio in material(d,cfg,notes,stage):
  if build and not key:prepare(p)
  k=sha(p);require(not key or k==key,'请刷新来源')
  m=pack(CACHE/k,k,audio)
  lines.append(dict(m,名称=n,原片=str(p),窗口表=str(CACHE/k/'sync/map.json')))
 require(lines or stage=='study','未找到来源')
 dest=d/('音画清单-'+stage+'.json')
 dest.write_text(json.dumps(lines,ensure_ascii=False,indent=2),'utf8')
 print('本期需实查',len(lines),'片',sum(x['帧数'] for x in lines),'帧',sum(x['窗口'] for x in lines),'窗，仅技术检查。',dest)
def show(d,stage,index,win):
 x=read(d/('音画清单-'+stage+'.json'))[index-1]
 folder=CACHE/x['来源'];s=read(folder/'sync/map.json')
 require(x['版本']==sha(folder/'sync/map.json'),'对齐版本已变化')
 a,b,pg,t,w=s['windows'][win-1]
 print(x['名称'],win,'/',x['窗口'],a,b,'异常',x['需核异常'],'微差',x['微差复查'],'增益',s['gain'])
 print('完整帧页',*[str(folder/f) for f in pg],sep='\n')
 print('对应原声块（按源顺序整片逐个听）',*[str(folder/'sync'/f) for f in w],sep='\n')
 if t:print('对齐辅助轨',folder/'sync'/t)
 print('时码',folder/'pts.json','空隙和重叠',folder/'sync/map.json')
if __name__=='__main__':
 d=Path(sys.argv[1]);stage=sys.argv[2]
 if len(sys.argv)==3:catalog(d,stage)
 else:
  i,j=map(int,sys.argv[3:5]);require(min(i,j)>=1,'片与窗均从1开始');show(d,stage,i,j)
