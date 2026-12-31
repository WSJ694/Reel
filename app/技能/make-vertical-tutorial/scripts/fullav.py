"""Read-only media inputs. Lossless frame sheets, decoded sound and source timing. Never records viewing."""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
from pathlib import Path
import hashlib,json,subprocess,math,struct,zlib,wave,sys,os,uuid,shutil
from concurrent.futures import ThreadPoolExecutor
import numpy as np,av
BASE=FD.AV
CACHE=BASE/'full-v1'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def js(p):return json.loads(p.read_text('utf-8-sig'))
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False),'utf8')
def png(dst,pixels):
 def block(k,b):return struct.pack('>I',len(b))+k+b+struct.pack('>I',zlib.crc32(k+b))
 h,w,_=pixels.shape
 buf=np.zeros((h,1+3*w),np.uint8);buf[:,1:]=pixels.reshape(h,-1)
 dst.write_bytes(b'\x89PNG\r\n\x1a\n'+block(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+block(b'IDAT',zlib.compress(buf.tobytes(),1))+block(b'IEND',b''))
def make(p,expect=None):
 p=p.resolve(strict=True);key=sha(p)
 if expect and key!=expect:raise ValueError('参考片已更换，请刷新清单')
 dest=CACHE/key
 if (dest/'index.json').is_file():
  idx=js(dest/'index.json')
  if idx['sha']==key and all((dest/n).is_file() and sha(dest/n)==h for n,h in idx['files'].items()):return idx
  dest.rename(CACHE/(key+'.old-'+uuid.uuid4().hex))
 work=CACHE/('.part-'+uuid.uuid4().hex);work.mkdir(parents=True)
 try:
  with av.open(str(p)) as c:
   v=c.streams.video[0];a=next(iter(c.streams.audio),None)
   v.cctx.thread_type='AUTO';v.cctx.thread_count=3
   rate=a.cctx.rate if a else 0;ch=a.cctx.channels if a else 0
   if ch>2 or len(c.streams.audio)>1 or len(c.streams.video)>1:raise ValueError('多轨或多声道需分轨另核')
   times=[];audio=[];flags=[];pages=[];wavs=[];sheets=[];j=0;ns=0;last=None
   W=192 if v.cctx.width>=v.cctx.height else 144
   H=round(W*v.cctx.height/v.cctx.width)
   if H>300:W=round(W*300/H);H=300
   cols=min(10,1750//(W+2));cap=cols*max(1,1300//(H+2))
   def flush():
    if not sheets:return
    canvas=np.zeros((math.ceil(len(sheets)/cols)*(H+2),cols*(W+2),3),np.uint8)
    for k,y in enumerate(sheets):
     row,col=divmod(k,cols);u=row*(H+2);b=col*(W+2);canvas[u:u+H,b:b+W]=y
    file='v%05d.png'%len(pages);png(work/file,canvas)
    pages.append([file,len(times)-len(sheets),len(times),times[-len(sheets)][0],times[-1][0]])
    sheets.clear()
   with (work/'source.f32').open('wb') as f:
    for x in c.decode(*([v,a] if a else [v])):
     if x.pts is None or x.is_corrupt:raise ValueError('缺帧时间或损坏帧')
     t=float(x.pts*x.time_base)
     if isinstance(x,av.VideoFrame):
      if times and t<=times[-1][0]:raise ValueError('视频时间戳未递增')
      if sheets and (len(sheets)>=cap or int(t//8)!=int(times[-1][0]//8)):flush()
      times.append([t,float(x.duration*x.time_base) if x.duration else 0,x.pts])
      sheets.append(x.reformat(width=W,height=H,format='rgb24',interpolation='BILINEAR').to_ndarray())
     else:
      if x.sample_rate!=rate or len(x.layout.channels)!=ch:raise ValueError('音轨格式变化')
      z=x.to_ndarray();y=z.astype('<f4')
      if z.dtype.kind=='i':y/=2**(z.dtype.itemsize*8-1)
      if z.dtype.kind=='u':y=(y-128)/128
      y=y.T if x.format.is_planar else y.reshape(-1,ch)
      if y.shape!=(x.samples,ch) or not np.all(np.isfinite(y)):raise ValueError('音频解码异常')
      pos=round(t*rate)
      if last is not None and abs(pos-last)>1:flags.append([t,pos-last])
      last=pos+x.samples;audio.append([t,ns,x.samples,x.pts]);ns+=x.samples
      f.write(y.tobytes())
   flush()
   if not times or (a and not ns):raise ValueError('缺画面或音轨')
   if v.frames and len(times)!=v.frames:
    # An MP4 edit list may deliberately exclude preroll or trailing coded samples.
    # Accept only exact one-for-one correspondence of every displayed timestamp.
    from collections import Counter
    with av.open(str(p)) as probe:
     stream=probe.streams.video[0]
     packets=[(q.pts,q.is_discard) for q in probe.demux(stream) if q.size]
    skipped=[ts for ts,b in packets if b]
    if (not skipped or len(packets)!=v.frames or any(ts is None for ts,_ in packets)
       or Counter(ts for ts,b in packets if not b)!=Counter(x[2] for x in times)):
     raise ValueError('实际解码帧与容器可播放时戳不一致')
    flags.append(['容器明确排除的非呈现样本PTS',skipped])
   if a:
    raw=np.memmap(work/'source.f32',mode='r',dtype='<f4',shape=(ns,ch))
    for j in range(0,ns,8*rate):
     k=min(ns,j+8*rate);file='a%05d.wav'%len(wavs)
     with wave.open(str(work/file),'wb') as o:
      o.setparams((ch,2,rate,0,'NONE','NONE'))
      o.writeframes(np.rint(np.clip(raw[j:k],-1,1)*32767).astype('<i2').tobytes())
     wavs.append([file,j,k])
    del raw
   vt=times[-1][0]+(times[-1][1] or (1/float(v.average_rate) if v.average_rate else 0))
   delta=[audio[0][0]-times[0][0],last/rate-vt] if a else []
   if c.duration and abs(vt-times[0][0]-c.duration/av.time_base)>.15:flags.append(['容器时长差',vt-times[0][0]-c.duration/av.time_base])
   if a and max(map(abs,delta))>.05:flags.append(['首尾音画差',delta])
   if a and abs((last-round(audio[0][0]*rate))-ns)>rate*.005:flags.append(['累计样本差',last-round(audio[0][0]*rate)-ns])
   dump(work/'pts.json',dict(video=times,audio=audio,alerts=flags))
   info=dict(schema=1,sha=key,frames=len(times),samples=ns,channels=ch,rate=rate,columns=cols,size=[W,H],start=times[0][0],end=vt,pages=pages,wavs=wavs,alerts=len(flags),delta=delta)
   check=BASE/'reports'/key/'timeline.npz'
   if check.is_file():
    with np.load(check) as a0:
     if not np.array_equal(a0['video'][:,0],np.array(times)[:,0]) or (ns and not np.array_equal(a0['audio'][:,[0,2]],np.array(audio)[:,[0,2]])):raise ValueError('前次完整解码与当前时间轴不一致')
   if sha(p)!=key:raise ValueError('处理期间源片变化')
   info['files']={z.name:sha(z) for z in sorted(work.iterdir())}
   dump(work/'index.json',info);work.rename(dest)
   return info
 except BaseException:
  if work.exists() and work.resolve().parent==CACHE.resolve() and work.name.startswith('.part-'):shutil.rmtree(work)
  raise
def build(job):
 p,key=job
 try:
  from align import align
  m=make(p,key)
  align(CACHE/m["sha"])
  row=dict(path=str(p),index=str(CACHE/m['sha']/'index.json'),**{k:m[k] for k in ('sha','frames','samples','alerts')})
  print(p.name,row['frames'],row['samples'],row['alerts'],flush=True)
  return row
 except Exception as e:
  print(p.name,repr(e),flush=True);return dict(path=str(p),error=str(e))
def main():
 path=Path(sys.argv[1]).resolve(strict=True)
 if path.is_dir():
  cfg=js(path/'本期来源.json')
  root=(FD.REF).resolve()
  jobs=[((root/x['相同文件'][0]).resolve(),k) for k,x in cfg['本机视频'].items()]
  if not jobs or any(not p.is_relative_to(root) for p,k in jobs):sys.exit('来源目录异常')
  jobs.sort(key=lambda x:-x[0].stat().st_size)
  with ThreadPoolExecutor(3) as pool:rows=list(pool.map(build,jobs))
  dump(path/'全量音画.json',rows)
  if any('error' in row for row in rows):sys.exit(1)
 else:
  row=build((path,None))
  if 'error' in row:sys.exit(1)
  print(row['index'])
if __name__=='__main__':main()
