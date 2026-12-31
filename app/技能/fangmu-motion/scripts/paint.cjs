'use strict'
// From the approved white-card render. All points are in width=1320 units. Times are edit PTS in seconds.
const path = require('node:path'), fs = require('node:fs'), os = require('node:os')
const {execFileSync} = require('node:child_process')
const A = path.join(__dirname, '..', 'assets')
const {createCanvas, loadImage, Path2D, GlobalFonts} = require('./runtime.cjs').canvasLib()
const faces=new Set()
function loadFaces(){
  if(faces.size)return
  if(!GlobalFonts.registerFromPath(path.join(A,'fonts/JiangChengYuanTi-600W.ttf'),'JC'))throw Error('缺随包字体')
  faces.add('JC')
  if(process.platform==='darwin'&&process.env.FM_PORTABLE!=='1'){
    try{
      const data=execFileSync(process.env.FM_PYTHON||'python3',['-B',path.join(__dirname,'faces.py'),'--stream'],{maxBuffer:160*1024*1024,stdio:['ignore','pipe','pipe'],timeout:23000})
      for(let i=0;i+7<=data.length;){
        const key=data.toString('ascii',i,i+3).replace(/\0+$/,''),len=data.readUInt32BE(i+3)
        i+=7
        if(!len||i+len>data.length) break
        if(GlobalFonts.register(data.subarray(i,i+len),key))faces.add(key)
        i+=len
      }
    }catch{ /* 无需安装私有字体。 */ }
  }
  for (const id of ['LT','PFS','AVH','AVB']){
    const filename=process.env['FM_FONT_'+id]
    if(filename){if(!GlobalFonts.registerFromPath(filename,'USR'+id)) throw Error('无法加载本机字体 '+id);faces.add('USR'+id)}
  }
}
function createKit(canvas){
  loadFaces()
  const W=1320, unit=canvas.width/W, H=canvas.height/unit, X=660, Y=H/2
  const g=canvas.getContext('2d')
  let t=0
  function frame(time) {
    if (!Number.isFinite(time)) throw TypeError('需要剪后 PTS 秒数')
    t=time
    g.setTransform(unit,0,0,unit,0,0)
    g.lineCap='round';g.lineJoin='round';g.imageSmoothingQuality='high'
    g.globalAlpha=1;g.globalCompositeOperation='source-over'
  }
  frame(0)
const white='#ffffff',ink='#121316',gold='#FFCF0C',green='#1DB568',red='#FF4036',pi=Math.PI,tau=pi*2
const clamp=(v,l=0,h=1)=>Math.max(l,Math.min(h,v)), mix=(x,y,a)=>x+(y-x)*a, q=x=>clamp(x)**2*(3-2*clamp(x)),e=x=>1-(1-clamp(x))**3, h=x=>x<.5?8*clamp(x)**4:1-8*(1-clamp(x))**4;
const u=(a,d=.4)=>clamp((t-a)/d), s=(a,d)=>q(u(a,d)),go=(a,d)=>e(u(a,d)),io=(a,d)=>h(u(a,d)),win=(a,b,d=.28)=>s(a,d)*(1-s(b-d,d)), pop=(a,d=.5)=>1-Math.exp(-7*u(a,d))*Math.cos(10*u(a,d)),rand=k=>{let z=Math.sin(k*19.71+27.22)*42437;return z-Math.floor(z)},sin=Math.sin,cos=Math.cos;
function group(f){g.save();f();g.restore()}
function alpha(a,f){if(a<.001)return;group(()=>{g.globalAlpha*=clamp(a);f()})}
function loc(x,y,r,z,f){group(()=>{g.translate(x,y);g.rotate(r);g.scale(z,z);f()})}
function box(x,y,w,h,r,c,sw=0,bc){g.beginPath();g.roundRect(x,y,w,h,r);if(c){g.fillStyle=c;g.fill()}if(sw){g.strokeStyle=bc;g.lineWidth=sw;g.stroke()}}
function clip(x,y,w,h,r,f){group(()=>{box(x,y,w,h,r);g.clip();f()})}
function circ(x,y,r,c,sw=0,bc){g.beginPath();g.arc(x,y,Math.max(.01,r),0,tau);if(c){g.fillStyle=c;g.fill()}if(sw){g.strokeStyle=bc;g.lineWidth=sw;g.stroke()}}
function pth(d,c,w=0,bc){let p=new Path2D(d);if(c){g.fillStyle=c;g.fill(p)}if(w){g.lineWidth=w;g.strokeStyle=bc;g.stroke(p)}}
function seg(x,y,xx,yy,w,c){g.beginPath();g.moveTo(x,y);g.lineTo(xx,yy);g.lineWidth=w;g.strokeStyle=c;g.stroke()}
function grad(x,y,xx,yy,...colors){let a=g.createLinearGradient(x,y,xx,yy);colors.forEach((c,i)=>a.addColorStop(i/(colors.length-1),c));return a}
function light(x,y,w,h,col,a=1){alpha(a,()=>{g.translate(x,y);g.scale(w,h);let c=g.createRadialGradient(0,0,0,0,0,1);c.addColorStop(0,col);c.addColorStop(1,col.slice(0,7)+'00');g.fillStyle=c;g.fillRect(-1,-1,2,2)})}
function shadow(c,r,f,y=0){group(()=>{g.shadowColor=c;g.shadowBlur=r;g.shadowOffsetY=y;f()})}
function img(im,x,y,w,h){g.drawImage(im,x,y,w,h||w*im.height/im.width)}
function sparkle(x,y,r,c=white){loc(x,y,0,r,()=>{pth('M0 -1 Q.075 -.08 1 0 Q.075 .08 0 1 Q-.075 .08 -1 0 Q-.075 -.08 0 -1Z',c)})}
function ring(x,y,r,start,len,w,col){g.beginPath();g.arc(x,y,Math.max(.01,r),start,start+len);g.strokeStyle=col;g.lineWidth=w;g.stroke()}
const out=(a,d=.44)=>1-Math.pow(1-u(a,d),4),tilt=(v)=>v*pi/180
function spring(a,d=.48){const x=u(a,d);return 1-Math.exp(-6.6*x)*(Math.cos(7.2*x)+.26*Math.sin(7.2*x))}
function font(z,k){
 const exact=faces.has('USR'+k)?'USR'+k:faces.has(k)?k:'JC'
 g.font=z+'px "'+exact+'", "JC", sans-serif'
}
function tw(v,z,k='PFS'){font(z,k);return g.measureText(v).width}
function tx(v,x,y,z,c=white,k='PFS',align='center',max=1700,st=0,sc=ink){
 font(z,k);let m=g.measureText(v),h=(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2
 g.textBaseline='alphabetic';g.textAlign=align;g.fillStyle=c
 if(!st&&!faces.has(k)&&!faces.has("USR"+k)&&["LT","AVH","AVB"].includes(k)){st=z*(k==="LT"?.024:k==="AVH"?.031:.009);sc=c}
 if(st){g.strokeStyle=sc;g.lineWidth=st;g.strokeText(v,x,y+h,max)}
 g.fillText(v,x,y+h,max)
}

function icon(id,x,y,z,col=white,sw=2){
  loc(x-z/2,y-z/2,0,z/24,()=>{
   const paths={Check:'M4 12l5 5 11-11', ArrowUp:'M12 20V4M5 11l7-7 7 7',Plus:'M4 12h16M12 4v16',Play:'M6 3L21 12L6 21Z'}
   pth(paths[id]||paths.Check,null,sw,col)
  })
}
function pill(x,y,w,h,c,stroke){box(x-w/2,y-h/2,w,h,h/2,c,stroke?2:0,stroke)}
function fillImg(im,x,y,w,h,r=0){clip(x,y,w,h,r,()=>{let a=Math.max(w/im.width,h/im.height);img(im,x+(w-im.width*a)/2,y+(h-im.height*a)/2,im.width*a,im.height*a)})}
function enter(a,x,y,fn,d=.48,dx=0,dy=82,sz=.69,rot=0){
 let p=spring(a,d);if(p<.001)return
 alpha(out(a,.13),()=>loc(x+(1-p)*dx,y+(1-p)*dy,rot*(1-p),mix(sz,1,p),fn))
}
function leave(a,d,dx,dy,fn,z=.8){
 let p=s(a,d);if(p>=1)return
 alpha(1-p*p,()=>loc(X+dx*p,Y+dy*p,0,mix(1,z,p),()=>{g.translate(-X,-Y);fn()}))
}

function caption(s,start=0,board=false,yy=H*(board?1423:1399)/1760){
 if(!s||t<start)return
 let z=67,fo='JC'
 const parts=s.split(/([a-zA-Z0-9]+(?:[ .-][a-zA-Z0-9]+)*%?)/).filter(Boolean)
 const items=parts.map(v=>{let key=/^[A-Za-z0-9]/.test(v)?'AVB':fo;return {v,k:key,w:tw(v,z,key)}})
 let width=items.reduce((n,x)=>n+x.w,0),size=Math.min(1,1130/width)
 yy+=7*(1-go(start,.12))
 loc(X,yy,0,size,()=>{
  let w=width+64
  shadow('#03070E4A',10,()=>box(-w/2,-53,w,106,18,'#0A0A0DDA'),5)
  let x=-width/2
  for(let o of items){tx(o.v,x,0,z,white,o.k,'left');x+=o.w}
 })
}
const lemon='#FFD206'
function shine(x,y,r,p=1){if(p<=0)return;loc(x,y,0,p,()=>{shadow('#6668627a',6,()=>sparkle(0,0,r,white),3);sparkle(r*.76,-r*.83,r*.36,gold);sparkle(r*.97,r*.5,r*.21,white)})}
function underline(x,y,w,a,c=red,style=0){
 const p=out(a,.33);if(p<.01)return
 loc(x,y,tilt(-2),1,()=>{clip(-12,-64,(w+22)*p,148,0,()=>{
  g.scale(w/360,1)
  if(style)pth("M2 3 Q90 -9 356 -3 L351 6 L360 11 Q244 8 4 20 L9 12 Z",c)
  else{pth("M1 13 Q118 -21 346 2 Q365 5 357 13 Q337 19 285 14 Q141 4 6 28 Q-1 26 1 13 Z",c)
       pth("M32 34 Q209 -6 344 27 Q182 11 32 41 Z",c)}
 })})
}
function hiMark(x,y,w,h,tm,c=lemon){
 let p=out(tm,.33)
 if(p<=0)return
 loc(x,y,0,1,()=>{g.scale(w*p/100,h/100);pth('M0 6 L100 0 L98 17 L99 28 L97 41 L100 85 L99 91 L0 99 L2 82 L1 33 L3 25 Z',c);pth('M0 97 L90 88 L98 97 L14 100 Z',c+'A0')})
}
function rays(x,y,r,a,c=gold){
 let v=out(a,.23);if(v<.02)return;loc(x,y,tilt(-9),r*v,()=>{for(let j=0;j<3;j++)loc(0,0,tilt(-28+j*27),j===1?1.16:.85,()=>pth("M19 0 Q43 -8 70 -7 C81 -6 80 7 69 7 Q49 8 19 0Z",c))})
}
function paper(x,y,w,h,r=38,c='#FEFEFE',blur=24){
 shadow('#07080B3B',blur,()=>box(x,y,w,h,r,c),Math.round(blur*.44))
}
function sideText(str,x,y,z,clr=white,fontKey='LT',mx=1088,skew=-.07){
 loc(x,y,tilt(-1.9),1,()=>{g.transform(1,0,skew,1,0,0);shadow('#0A0B13A3',19,()=>tx(str,0,0,z,clr,fontKey,'center',mx),8)})
}
function slashTitle(a,left,right='',opt={}){
 let {y=196,x=660,z=138,mx=1090,rot=-2.7,mark=0,sz=1,key='LT',key2='LT',star=false}=opt
 let w1=tw(left,z,key),w2=right?tw(right,z,key2):0,twid=w1+w2+(right?z*.12:0)
 let sc=Math.min(1,mx/twid)
 enter(a,x,y,()=>loc(0,0,tilt(rot),sz,()=>{
  let w=twid*sc+132,h=z*1.55
  paper(-w/2,-h/2,w,h,36)
  loc(-twid*sc/2,0,0,1,()=>{
   g.scale(sc,1)
   if(mark===1)hiMark(-11,-z*.14,w1+23,z*.62,a+.08)
   if(mark===2)hiMark(twid-w2-12,-z*.14,w2+25,z*.62,a+.12)
   tx(left,0,-1,z,ink,key,'left')
   if(right)tx(right,twid,0,z,ink,key2,'right')
  })
  if(star)shine(w/2-8,-13,55,spring(a+.16,.46))
 }),.46,-75,57,.78,.052)
}
function hardware(x,y,w,h,r=48,dk=false){
 // Tone changes by light direction along the rim, never a saturated outline.
 shadow('#0000007A',32,()=>box(x-4,y-1,w+8,h+6,r+4,'#1C1D20'),19)
 box(x-3,y-3,w+6,h+6,r+3,grad(x,y,x+w*.73,y+h,'#FAFBFD','#808085','#D0D2D6','#626367','#B9BBBD'))
 box(x,y,w,h,r,dk?grad(x,y,x+w*.3,y+h,'#363639','#27272A','#1D1E20'):'#F7F7F8')
 box(x+1,y+1,w-2,h-2,r-1,null,2,grad(x,y,x+w*.28,y+h,'#FFFFFFBE','#DDDDDD0C','#FAFAFA55'))
}
function wordIn(a,st,x,y,z,k='LT',mx=875,c=white,dx=-271,tiltZ=-3){
 enter(a,x,y,()=>loc(0,0,tilt(tiltZ),1,()=>sideText(st,0,0,z,c,k,mx)),.49,dx,26,.7,.06)
}
function pinMark(x,y,w,h,a,angle=-4,c=red){
 let p=out(a,.46);if(p<=0)return
 loc(x,y,tilt(angle),1,()=>{
  g.lineWidth=7;g.strokeStyle=c;g.beginPath()
  g.ellipse(0,0,w/2,h/2,0,-1.21,-1.21+tau*1.08*p);g.stroke()
  if(p>.91){g.beginPath();g.ellipse(-3,-5,w/2-1,h/2+4,.041,-1.63,-1.63+1.13*q((p-.91)/.09));g.lineWidth=4;g.stroke()}
 })
}


return {g,W,H,X,Y,frame,group,alpha,loc,box,clip,circ,seg,pth,grad,light,shadow,img,ring,icon,pill,fillImg,white,ink,gold,red,clamp,mix,u,s,go,io,out,spring,tilt,enter,leave,tx,tw,paper,sideText,wordIn,slashTitle,underline,hiMark,rays,pinMark,shine,caption,hardware}
}
module.exports={createKit,faces,loadFaces}

