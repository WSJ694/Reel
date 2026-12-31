'use strict'
const fs=require('node:fs'),os=require('node:os'),path=require('node:path'),cp=require('node:child_process')
const {once}=require('node:events')
const {tool,canvasLib}=require('./runtime.cjs'),{read,inspect,check}=require('./plan.cjs')
const ff=tool('ffmpeg'),ffp=tool('ffprobe')
const baseArgs=['-hide_banner','-loglevel','error','-nostdin']
const run=(prg,args)=>cp.execFileSync(prg,args,{encoding:'utf8',maxBuffer:128*1024*1024})
const ratio=x=>{const [a,b=1]=String(x).split('/').map(Number);return a/b}
function probe(file){
 check(fs.statSync(file).isFile(),'缺少本地媒体 '+file)
 const meta=JSON.parse(run(ffp,['-v','error','-show_streams','-show_format','-of','json',file]))
 const v=meta.streams.find(st=>st.codec_type==='video'&&!st.disposition?.attached_pic)
 const a=meta.streams.find(st=>st.codec_type==='audio')
 const size=v?[v.width,v.height]:[]
 if(v&&Number(v.side_data_list?.find(s=>s.rotation)?.rotation||v.tags?.rotate||0)%180)size.reverse()
 return {v,a,size,rate:v?.r_frame_rate,seconds:+(v?.duration||a?.duration||meta.format.duration)}
}
function exact(meta,f){
 const {v}=meta
 const packets=run(ffp,['-v','error','-select_streams',String(v.index),'-show_packets','-show_entries','packet=pts','-of','csv=p=0',f])
 const pts=packets.split(/\r?\n/).filter(x=>/^-?\d+(,|$)/.test(x)).map(x=>Number(x.split(',')[0])).sort((a,b)=>a-b)
 check(pts.length,'没有视频时间戳')
 const tb=ratio(v.time_base)
 const preferred=[v.r_frame_rate,v.avg_frame_rate].filter(r=>ratio(r)>0&&ratio(r)<=240).find(r=>pts.every((p,i)=>Math.abs((p-pts[0])*tb-i/ratio(r))<=Math.min(.0011,1.01*tb+1e-7)))
 if(preferred)return {rate:preferred,count:pts.length,times:null}
 // Preserve display order and variable timestamps using a balanced FFmpeg setpts expression.
 const times=pts.map(x=>x-pts[0])
 check(times.every((x,i)=>!i||x>times[i-1]),'画面时间戳有重叠')
 return {rate:v.avg_frame_rate,count:pts.length,times,base:v.time_base}
}
function timingFile(tmp,times,base){
 function piece(l,r){
   if(l+1===r)return String(times[l])
   let m=(l+r)>>1
   return 'if(lt(N,'+m+'),'+piece(l,m)+','+piece(m,r)+')'
 }
 const f=path.join(tmp,'pts.filter')
 fs.writeFileSync(f,"scale=out_color_matrix=bt709,format=yuv420p,settb=expr="+base+",setpts='"+piece(0,times.length)+"'")
 return f
}
const clients=new Set()
function proc(args,kind){
 const child=cp.spawn(ff,[...baseArgs,...args],{stdio:kind==='read'?['ignore','pipe','inherit']:['pipe','ignore','inherit']})
 clients.add(child)
 child.status=new Promise(resolve=>{
  child.on('error',e=>{console.error(e.message);resolve(1)})
  child.on('close',v=>{clients.delete(child);resolve(v??1)})
 })
 child.stdin?.on('error',()=>{})
 return child
}
async function *decode(file,width,height,opts={}){
 const {offset=0,count,rate}=opts
 const c=proc([...(offset>0?['-ss',String(offset)]:[]),'-i',file,'-map','0:V:0','-an','-sn','-vf',(rate?'fps='+rate+',':'')+'scale='+width+':'+height+':flags=bicubic','-vsync','0','-frames:v',String(count),'-pix_fmt','rgba','-f','rawvideo','pipe:1'],'read')
 const {createCanvas,ImageData}=canvasLib(),can=createCanvas(width,height),ctx=can.getContext('2d')
 const data=new Uint8ClampedArray(width*height*4),size=data.length
 let cur=0,done=0
 try{
  for await (const chunk of c.stdout){
    let j=0
    while(j<chunk.length){
     let take=Math.min(size-cur,chunk.length-j)
     data.set(chunk.subarray(j,j+take),cur);cur+=take;j+=take
     if(cur===size){ctx.putImageData(new ImageData(data,width,height),0,0);cur=0;done++;yield can}
    }
  }
  check((await c.status)===0&&done===count,'视频解码帧数不足 '+path.basename(file)+' '+done+'/'+count)
 }finally{if(c.exitCode===null)c.kill()}
}
function framesAt(file,at,w,h){
 const raw=cp.execFileSync(ff,[...baseArgs,'-ss',String(Math.max(0,at)),'-i',file,'-map','0:V:0','-frames:v','1','-an','-vf','scale='+w+':'+h,'-pix_fmt','rgba','-f','rawvideo','pipe:1'],{maxBuffer:w*h*4+65536})
 check(raw.length===w*h*4,'试帧时间超出视频可读范围')
 const {createCanvas,ImageData}=canvasLib(),can=createCanvas(w,h)
 can.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(raw),w,h),0,0)
 return can
}
function doctor(){
 let failed=false
 for(const binary of [ff,ffp]){
   try{console.log(binary);console.log(run(binary,['-version']).split('\n')[0])}catch{console.error('缺少 '+binary);failed=true}
 }
 try{const {loadFaces,faces}=require('./paint.cjs');loadFaces();console.log('Node',process.version,'Canvas 可用，字体',Array.from(faces).join(' '));if(!faces.has('LT'))console.log('目前使用便携字体，精确匹配见 references/run.md。')}
 catch(e){failed=true;console.error(e.message)}
 for(const n of ['icons/4_0.png','demo/chart.png','sfx/press.wav','fonts/JiangChengYuanTi-600W.ttf'])check(fs.existsSync(path.join(__dirname,'../assets',n)),n+' 缺失')
 if(failed)process.exitCode=1
}
async function main(){
 const [cmd,...args]=process.argv.slice(2)
 if(cmd==='doctor')return doctor()
 const view=cmd==='proof',demo=cmd==='demo'
 check(['proof','render','demo'].includes(cmd),'用法见 references/run.md。支持 doctor / demo / proof / render')
 const planFile=demo?path.resolve(__dirname,'../assets/demo/plan.json'):path.resolve(args.shift()||'')
 const dir=path.dirname(planFile),p=JSON.parse(read(planFile))
 const out=args.shift();check(out,'请指定新的输出路径')
 const dest=path.resolve(out);check(!fs.existsSync(dest),'禁止覆盖 '+dest)
 function opt(name){
  const i=args.indexOf(name)
  if(i===-1)return
  const v=Number(args[i+1]);args.splice(i,2)
  check(Number.isFinite(v)&&v>0,'参数无效 '+name)
  return v
 }
 const width=opt('--width'),limit=opt('--seconds')
 check(view||!args.length,'多余参数 '+args.join(' '))
 if(view)check(!limit&&args.length&&args.every(x=>Number.isFinite(+x)&&+x>=0),'试帧需要秒数列表')
 const source=p.source?path.resolve(dir,p.source):null
 const meta=source?probe(source):null
 if(meta)check(meta.v,'若只有声音，请使用 audio 字段')
 const voice=p.audio?path.resolve(dir,p.audio):meta?.a?source:null
 const sound=voice?probe(voice):null
 if(voice)check(sound.a,'找不到音轨')
 if(meta?.v){
   check(!['smpte2084','arib-std-b67'].includes(meta.v.color_transfer),'检测到 HDR。先按交付色域做色调映射，或使用支持原色域的合成器。')
   if(p.duration&&Math.abs(p.duration-meta.seconds)>.05)console.warn('以人像视频的全长为准，忽略 duration')
 }
 const grid=meta?exact(meta,source):{rate:p.fps||25}
 const rate=ratio(grid.rate)
 check(Number.isFinite(rate)&&rate>0&&rate<=240&&/^\d+(?:[.]\d+|\/\d+)?$/.test(String(grid.rate)),'fps 无效')
 const duration=meta?(grid.times?meta.seconds:grid.count/rate):p.duration||sound?.seconds
 if(sound&&Math.abs(sound.seconds-duration)>.15&&!p.allowAudioTrim)throw Error('音画全长相差超过 0.15 秒，请先对齐。旁白 '+sound.seconds+'，视频 '+duration)
 const events=inspect(p,dir,duration)
 p.duration=duration
 const [sw,sh]=meta?.size||p.size||[1280,720]
 const w=width||sw,h=width?Math.round(width*sh/sw/2)*2:sh
 check([w,h].every(x=>Number.isInteger(x)&&x>=128&&x<=8192&&x%2===0),'渲染宽高须为 128 至 8192 内的偶数')
 const count=Math.min(grid.count||Math.round(rate*duration),limit?(grid.times?grid.times.filter(x=>x*ratio(grid.base)<limit).length:Math.ceil(rate*limit)):Infinity)
 check(count>=1,'输出为空')
 const timeOf=i=>grid.times?grid.times[i]*ratio(grid.base):i/rate
 const total=grid.times?(count===grid.count?duration:timeOf(count)):count/rate
 if(!view)check(dest.toLowerCase().endsWith('.mp4'),'输出文件使用 .mp4 扩展名')
 const {createCanvas}=canvasLib()
 const can=createCanvas(w,h)
 const draw=await require('./stage.cjs').createStage(can,p,dir)
 const clips=[]
 for(const s of p.scenes.filter(s=>s.kind==='screen')){
   const file=path.resolve(dir,s.clip),info=probe(file)
   check(info.v,'无画面 '+s.clip)
   check(info.seconds+.025>=s.end-s.start+(s.offset||0),'录屏长度不足 '+s.clip)
   const scale=Math.min(1,Math.max(w,h)/Math.max(...info.size))
   const [cw,ch]=info.size.map(n=>Math.round(n*scale/2)*2)
   clips.push({file,cw,ch,scene:s})
 }
 const clipAt=t=>clips.find(c=>t>=c.scene.start&&t<c.scene.end)
 const capAt=t=>p.captions.find(r=>r[0]<=t&&t<r[1])
 if(view){
   const req=[...new Set(args.map(Number))]
   check(req.every(i=>i<duration),'试帧超出片长')
   fs.mkdirSync(dest,{recursive:true})
   for(let t of req){
     const c=clipAt(t),frame=source?framesAt(source,t,w,h):null
     const recorded=c?framesAt(c.file,t-c.scene.start+(c.scene.offset||0),c.cw,c.ch):null
     draw(t,frame,recorded,capAt(t))
     fs.writeFileSync(path.join(dest,t.toFixed(4)+'.jpg'),can.toBuffer('image/jpeg',95),{flag:'wx'})
   }
   console.log('已输出',req.length,'张试帧',dest);return
 }
 const folder=path.dirname(dest);fs.mkdirSync(folder,{recursive:true})
 const tmp=fs.mkdtempSync(path.join(folder,'.fangmu-render-'))
 const wav=path.join(tmp,'fx.wav'),mp4=path.join(tmp,'render.mp4')
 const offset=Number(sound?.a?.start_time||0)-(voice===source?Number(meta?.v?.start_time||0):0)
 try{
  require('./sound.cjs').mix(wav,total,events.filter(e=>e.at<total))
  const fx='volume='+(p.fxDb??0)+'dB'
  const voiceFilter='[1:a:0]aresample=48000,asetpts=PTS-STARTPTS,'+(offset>0?'adelay='+Math.round(offset*1000)+':all=1,':offset<0?'atrim=start='+(-offset)+',asetpts=PTS-STARTPTS,':'')+'volume='+(p.voiceDb||0)+'dB,apad[voc];[2:a:0]'+fx+'[sfx];[voc][sfx]amix=inputs=2:duration=shortest:normalize=0,apad=pad_dur=0.012,alimiter=limit=0.81:level=0:attack=5:release=45,atrim=start_sample=239,asetpts=PTS-STARTPTS[a]'
  const audioArgs=voice?['-i',voice,'-i',wav,'-filter_complex',voiceFilter,'-map','0:v','-map','[a]']:['-i',wav,'-map','0:v','-map','1:a','-af',fx]
  const graph=grid.times?['-filter_script:v',timingFile(tmp,grid.times.slice(0,count),grid.base),'-enc_time_base:v',grid.base,'-vsync','0']:['-vf','scale=out_color_matrix=bt709,format=yuv420p']
  const maxrate=Math.round(Math.max(2600,6400*w*h/2073600*Math.sqrt(rate/25)))
  const enc=proc(['-n','-f','rawvideo','-pix_fmt','rgba','-s',w+'x'+h,'-r',String(grid.rate),'-i','pipe:0',...audioArgs,...graph,
    '-t',String(total),'-c:v','libx264','-preset','veryfast','-crf','16','-maxrate',maxrate+'k','-bufsize',(2*maxrate)+'k','-threads','4',
    '-pix_fmt','yuv420p','-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
    '-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-map_metadata','-1','-movflags','+faststart',mp4],'write')
  const orig=source?decode(source,w,h,{count}):null
  for(let j=0;j<count;j++){
    const t=timeOf(j),c=clipAt(t)
    let record=null,frame=orig?(await orig.next()).value:null
    if(orig)check(frame,'原片无法继续解码 '+j)
    if(c){
      // Uniformly sample screen media at a known rate, then select by the actual presentation time.
      if(!c.iter){
        c.rate=rate;c.pos=-1;c.length=Math.max(1,Math.round((Math.min(total,c.scene.end)-c.scene.start)*rate))
        c.iter=decode(c.file,c.cw,c.ch,{count:c.length,rate:String(grid.rate),offset:c.scene.offset||0})
      }
      const i=Math.min(c.length-1,Math.floor((t-c.scene.start)*c.rate+.00001))
      while(c.pos<i){c.frame=(await c.iter.next()).value;check(c.frame,'录屏实际帧数不足');c.pos++}
      record=c.frame
      if(j===count-1||timeOf(j+1)>=c.scene.end){while(!(await c.iter.next()).done){ /* drain only frames in this shot */ }}
    }
    draw(t,frame,record,capAt(t))
    check(!enc.stdin.destroyed&&enc.exitCode===null,'编码器已退出，请检查 libx264、aac 和 amix 支持')
    if(!enc.stdin.write(can.data()))await once(enc.stdin,'drain')
    if(j%250===0)console.log(j,'/',count)
  }
  if(orig)await orig.next()
  enc.stdin.end()
  check((await enc.status)===0,'编码失败')
  const verify=probe(mp4),outgrid=exact(verify,mp4)
  check(verify.a&&verify.size[0]===w&&verify.size[1]===h&&outgrid.count===count,'成片尺寸、音轨或帧数与计划不符')
  const err=Math.abs(+verify.a.duration-total)
  check(err<.055,'音轨结束时间偏差过大 '+err)
  const pitch=ratio(outgrid.base)
  const worst=Array.from({length:count},(_,i)=>Math.abs((outgrid.times?outgrid.times[i]*pitch:i/ratio(outgrid.rate))-timeOf(i))).reduce((a,b)=>Math.max(a,b),0)
  check(worst<.0015,'视频时间戳偏差过大 '+worst)
  fs.copyFileSync(mp4,dest,fs.constants.COPYFILE_EXCL)
  console.log('已导出',dest,w+'×'+h,count+'帧',total.toFixed(3)+'秒','最大时间戳差',worst.toFixed(6),'秒')
 }finally{
   for(const c of clients)c.kill()
   fs.rmSync(tmp,{recursive:true,force:true})
 }
}
main().catch(e=>{for(const c of clients)c.kill();console.error(e.message);if(process.env.FM_DEBUG)console.error(e.stack);process.exitCode=1})

