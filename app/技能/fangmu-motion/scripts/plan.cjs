'use strict'
const fs=require('node:fs'),path=require('node:path')
const read=file=>fs.readFileSync(path.resolve(file),'utf8').replace(/^\uFEFF/,'')
const num=Number.isFinite
const text=a=>typeof a==='string'&&a.trim().length>0
const list=(q,n)=>Array.isArray(q)&&q.length===n&&q.every(text)
const point=p=>Array.isArray(p)&&p.length===2&&p.every(n=>num(n)&&n>=0&&n<=1)
function check(v,msg){if(!v)throw Error(msg)}
function srt(s){
 const seconds=q=>q.replace(',','.').split(':').reduce((a,b)=>60*a+Number(b),0)
 const result=s.replace(/\r/g,'').trim().split(/\n[ \t]*\n+/).map((p,i)=>{
  const lines=p.split('\n');if(/^\d+$/.test(lines[0].trim()))lines.shift()
  const time=lines.shift().trim().match(/^(\d+:\d\d:\d\d[,.]\d+)\s*-->\s*(\d+:\d\d:\d\d[,.]\d+)$/)
  check(time,'SRT 第 '+(i+1)+' 段时间格式错误')
  return [seconds(time[1]),seconds(time[2]),lines.join(' ').trim()]
 })
 return result
}
function inspect(p,dir,seconds){
 check(num(seconds)&&seconds>0,'无法确定时长。提供视频、旁白或 duration 秒数')
 check(Array.isArray(p.scenes)&&p.scenes.length,'scenes 不能为空')
 if(p.captions&&typeof p.captions==='string')p.captions=srt(read(path.resolve(dir,p.captions)))
 p.captions??=[]
 let stop=0
 for(const row of p.captions){
   check(Array.isArray(row)&&num(row[0])&&num(row[1])&&row[0]>=stop-1e-6&&row[1]>row[0]&&text(row[2])&&row[1]<=seconds+.06,'字幕缺字、重叠或时间超界 '+JSON.stringify(row))
   stop=row[1]
 }
 if(p.face)check(point(p.face),'face 须为两项归一化坐标')
 if(p.baseline!=null)check(p.baseline>.1&&p.baseline<.96,'baseline 超界')
 for(const key of ['voiceDb','fxDb'])if(p[key]!=null)check(num(p[key])&&Math.abs(p[key])<=48,'请核对 '+key)
 for(const key of ['captionScale','crop'])if(p[key]!=null)check(num(p[key])&&p[key]>=.1&&p[key]<=2,'请核对 '+key)
 let events=[]
 function event(at,kind,db=0){if(at>=0&&at<seconds)events.push({at,kind,db})}
 stop=0
 for(let i=0;i<p.scenes.length;i++){
   const s=p.scenes[i],{kind,start,end}=s,d=end-start
   const test=(ok,msg)=>check(ok,'镜头 '+(i+1)+' '+msg)
   test(['hook','talk','chapter','prompt','demo','screen','recap'].includes(kind),'类型不支持 '+kind)
   test(num(start)&&num(end)&&start>=stop-1e-7&&start>=0&&end>start&&end<=seconds+.041,'时间超界、倒序或重叠')
   stop=end
   if(s.face)test(point(s.face),'face 数据错误')
   for(const k of ['crop','push','close','zoom','offset'])if(s[k]!=null)test(num(s[k])&&s[k]>=(k==='zoom'?1:0)&&s[k]<=(k==='offset'?1e6:k==='zoom'?5:1)&&(k!=='crop'||s[k]>.04),k+' 超界')
   if(s.number!=null)s.number=String(s.number)
   const ico=x=>Number.isInteger(x)&&x>=0&&x<=7
   for(const key of ['icon','secondIcon'])if(s[key]!=null)test(ico(s[key]),'图标为 0 至 7')
   if(s.icons)test(Array.isArray(s.icons)&&s.icons.every(ico),'icons 须为 0 至 7 的数组')
   const add=(dt,k,db=0)=>{if(dt<d&&s.sound!==false&&p.autoSound!==false)event(start+dt,k,db)}
   if(kind==='hook'){
      test(list(s.title,2)&&list(s.question,2)&&list(s.choices,2)&&list(s.images,4),'请填写 title、question、choices 和四张 images')
      for (const k of ['input','action','button','label','result'])test(text(s[k]),'缺少 '+k)
      if(s.frames)test(Array.isArray(s.frames)&&s.frames.length>1&&s.frames.every(text),'frames 应为连续图片路径')
      if(s.brand){test(text(s.unit)&&s.count!=null,'有品牌时须有 count 和 unit');s.count=String(s.count)}
      const size=s.brand?5.72:3.75
      for(const [at,fx] of [[.24,'press'],[.495,'paper'],[.756,'drop'],[1.12,'swipe'],[1.68,'press'],[2.012,'drop'],[2.51,'air'],[2.87,'pen'],[3.01,'clip'],[3.79,'stamp'],[4.49,'drop']])add(at*d/size,fx)
   }else if(kind==='prompt'){
      test(Array.isArray(s.lines)&&s.lines.length>0&&s.lines.length<=4&&s.lines.every(text),'lines 应按语义拆成一至四行')
      if(s.typing!=null)test(num(s.typing)&&s.typing>0&&s.typing<d,'typing 应小于镜头时长')
      add(.15,'air');add(.5,'paper')
   }else if(kind==='demo'||kind==='screen'){
      test(text(kind==='demo'?s.file:s.clip),kind==='demo'?'请给 file 截图':'请给 clip 录屏')
      if(kind==='screen')test(!s.after&&!s.frames,'实录不能覆盖为合成反馈')
      if(s.frames)test(Array.isArray(s.frames)&&s.frames.length>1&&s.frames.every(text)&&!s.after,'frames 需要连续的图片路径，和 after 二选一')
      if(s.target)test(point(s.target),'target 应在 0 至 1 之间')
      if(s.ring)test(point(s.ring)&&Math.min(...s.ring)>.004,'ring 比例不合法')
      if(s.highlight)test(Array.isArray(s.highlight)&&s.highlight.length===3&&s.highlight.every(x=>num(x)&&x>=0&&x<=1)&&s.highlight[0]+s.highlight[2]<=1,'highlight 超出范围')
      if(s.click!=null)test(num(s.click)&&s.click>=0&&s.click<d,'click 是镜头内的相对秒数')
      if(s.hover)test(!s.after&&!s.frames,'悬停不能模拟已执行')
      add(.15,'air');if(s.target&&!s.hover&&s.pointer!==false)add(s.click??d*.46,'press')
      if(s.result)add((s.click??d*.46)+.753,'drop')
   }else if(kind==='recap'){
      test(Array.isArray(s.rows)&&s.rows.length>=1&&s.rows.length<=8&&s.rows.every(r=>Array.isArray(r)&&text(r[0])&&text(r[1])&&(r[2]==null||ico(r[2]))),'rows 需要 1 至 8 行 [名称,用途,图标号]')
      add(.24,'paper')
   }else{
     if(kind==='chapter')test(text(s.title),'章节缺题目')
     if(s.title||s.word)add(.266,kind==='chapter'?'stamp':'clip')
   }
   if(kind!=='hook'&&s.title!=null)test(text(s.title),'title 需要字符串')
 }
 for(const e of p.sounds||[]){check(num(e.at)&&e.at>=0&&e.at<seconds,'手工音效超出片长');events.push(e)}
 return events.sort((a,b)=>a.at-b.at)
}
module.exports={read,inspect,check}
