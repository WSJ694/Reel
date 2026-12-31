window.cardTemplate=function(recipe,c){
/* 独立实现的本地可编辑动效组件。t 为秒，只按指定时间求值。 */
'use strict';
const g=c.getContext('2d'),W=c.width,H=c.height,X=W/2,Y=H/2,PI=Math.PI,T=2*PI;
const {id,defaults}=recipe,mode=id.replace(/^ae-/,'');let p={...defaults},media=[];
const sat=v=>Math.min(1,Math.max(0,v)),ease=v=>1-(1-sat(v))**3;
function at(x,y,theta,s,fn){g.save();g.translate(x,y);g.rotate(theta);g.scale(s,s);fn();g.restore()}
function box(x,y,w,h,color,r=0){g.fillStyle=color;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()}
function dot(x,y,r,color){g.fillStyle=color;g.beginPath();g.arc(x,y,Math.max(.1,r),0,T);g.fill()}
function path(pts,color,width,close=false){g.beginPath();pts.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));if(close){g.closePath();g.fillStyle=color;g.fill()}else{g.lineWidth=width;g.strokeStyle=color;g.stroke()}}
function text(s,x,y,size,color='#fff',w=W*.88){g.fillStyle=color;g.font='900 '+size+'px "Microsoft YaHei",system-ui';g.textAlign='center';g.textBaseline='middle';g.fillText(s,x,y,w)}
function photo(i,x,y,w,h,r=8){
 const im=media[i%media.length];g.save();g.beginPath();g.roundRect(x,y,w,h,r);g.clip();
 if(im){const iw=im.naturalWidth||im.videoWidth||im.width,ih=im.naturalHeight||im.videoHeight||im.height,k=Math.max(w/iw,h/ih);g.drawImage(im,x+(w-iw*k)/2,y+(h-ih*k)/2,iw*k,ih*k)}
 else{const grad=g.createLinearGradient(x,y,x+w,y+h);grad.addColorStop(0,'hsl('+((i*58+210)%360)+' 50% 30%)');grad.addColorStop(1,'hsl('+((i*68+255)%360)+' 84% 74%)');box(x,y,w,h,grad);dot(x+w*.7,y+h*.63,w*.39,'#ffffff33');text(String(i+1).padStart(2,'0'),x+w*.38,y+h*.42,Math.min(w,h)*.29,'#ffffffc0',w*.8)}
 g.restore()
}
function frame(t){
 if(!Number.isFinite(t))throw Error('时刻需要秒数');
 const u=sat(t/p.duration),a=p.accent,b=p.background,S=p.title,l=p.lines.split('|'),v=ease(u*1.45),q=Math.sin(u*PI),z=u*T*p.speed,amp=p.strength,x=p.x*W,y=p.y*H,N=Math.max(3,Math.min(192,p.count|0));
 g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.clearRect(0,0,W,H);g.save();g.lineCap='round';
 if(!p.transparent)box(0,0,W,H,b);
 g.translate(X,Y);g.scale(p.scale,p.scale);g.translate(-X,-Y);
 const grid=(n,k,fn)=>{for(let i=0;i<n;i++){const j=i%k,r=i/k|0;at(X+(j-(k-1)/2)*W*.8/k,Y+(r-(Math.ceil(n/k)-1)/2)*H*.65/Math.ceil(n/k),0,1,()=>fn(i,W*.74/k,H*.58/Math.ceil(n/k)))}};
 const star=(x,y,r,n=4)=>path(Array.from({length:2*n},(_,i)=>[x+r*Math.cos(i*PI/n)*(i%2?.26:1),y+r*Math.sin(i*PI/n)*(i%2?.26:1)]),a,0,true);
 const gl=(x,y,r,col)=>{const f=g.createRadialGradient(x,y,0,x,y,r);f.addColorStop(0,col);f.addColorStop(1,'transparent');box(x-r,y-r,2*r,2*r,f)};
 const shine=g.createLinearGradient(0,Y-115+90*Math.sin(z),0,Y+100+90*Math.sin(z));['#273356','#fff',a,'#10142d','#fff'].forEach((c,i)=>shine.addColorStop(i/4,c));
 const title=()=>text(S,X,Y,92);
 switch(mode){
 case 'training-posters':case 'city-cuts':case 'floating-wall':case 'vertical-launch':case 'archive-cuts':case 'neon-folio':{
 const n=({'training-posters':4,'floating-wall':12,'neon-folio':5})[mode]||6;
 grid(n,n===12?4:n===4?2:3,(i,w,h)=>{const f=ease(2*u-i*.064);
 at(0,(1-f)*230+(mode==='floating-wall'?21*Math.sin(z+i):0),mode==='city-cuts'?Math.sin(i*3.2+z)*.34:mode==='training-posters'?(i%2-.5)*.24*amp:0,.18+.82*f,()=>{
 if(mode==='neon-folio'){g.shadowBlur=28;g.shadowColor=a}
 if(mode==='archive-cuts')box(-w/2-6,-h/2-6,w+12,h+30,'#e9dfc6');
 photo(i,-w/2,-h/2,w,h,2);if(mode==='archive-cuts'||mode==='neon-folio')text('№ '+(i+1),0,h/2-19,22,a);
 if(mode==='vertical-launch')path([[-w/2,h/2],[-w/2+w*u,h/2]],a,6)})});
 text(S,X,H*.85+25*(1-v),60,a);break}
 case 'holo-stickers':case 'chroma-wheel':case 'arched-folio':case 'portrait-deck':case 'prism-facets':case 'radio-collage':{
 const n=mode==='holo-stickers'||mode==='prism-facets'?3:mode==='radio-collage'?4:6;
 for(let j=0;j<n;j++){let i=(j+p.first)%n,d=j-(n-1)/2,r=T*j/n+z;
 let hx=X+Math.cos(r)*X*.56,hy=Y+Math.sin(r)*Y*.54,rot=r*.13,w=190,h=190;
 if(mode==='arched-folio'){hx=X+Math.sin(d*.43+u-.5)*X*.76;hy=Y+Math.abs(hx-X)*.35;rot=(hx-X)*.0014;h=270}
 if(mode==='portrait-deck'){hx=X+d*32;hy=Y+(j%2)*9;rot=d*.065+Math.sin(z+j)*.13;w=285;h=350;g.filter='blur('+((n-j-1)*amp)+'px)'}
 if(mode==='prism-facets'){hx=x+d*160*amp;hy=y;rot=d*q*.13;h=440;w=260;g.globalAlpha=.72}
 at(hx,hy,rot,1,()=>{photo(mode==='prism-facets'?0:i,-w/2,-h/2,w,h,mode==='chroma-wheel'?95:14);if(mode==='holo-stickers'){g.globalAlpha=.52;box(-w/2,-h/2,w,h,shine,16)}})}
 g.filter='none';g.globalAlpha=1;if(mode==='radio-collage'){dot(X,Y,133,'#101217');at(X,Y,z,1,()=>{dot(0,0,56,a);box(0,-3,100,6,'white')})}
 text(S,X,H*.91,42);break}
 case 'frosted-folder':case 'pop-folder':case 'paper-unfold':{
 box(X-245,Y-138,490,290,a,18);box(X-245,Y-171,178,75,a,21);
 for(let i=0;i<3;i++){const f=mode==='pop-folder'?q:v;at(X+(i-1)*(35+145*f),Y-85*f,(i-1)*.28*f,1,()=>photo(i,-105,-106,210,212))}
 if(mode==='paper-unfold'){box(X-245,Y-138,490*(1-v),290,'#efeee7');box(X+245-205*(1-v),Y-138,205*(1-v),290,'#d2d1cd')}
 else box(X-258,Y-38,516,217,'#f8fbff99',24);
 text(S,X,Y+101,42,b);break}
 case 'light-count':case 'finance-rise':case 'signal-glow':{
 const m=p.start+(p.end-p.start)*v;
 if(mode==='finance-rise')path(Array.from({length:80},(_,i)=>[X-340+i*8.5*u,Y+135-(i*2.8+20*Math.sin(i*.3))*u]),a,8);
 if(mode==='signal-glow'){g.shadowColor=a;g.shadowBlur=20;for(let i=-2;i<3;i++)path([[0,Y+i*70],[X-300,Y+i*70],[X-168,Y]],a,2);box(X-175,Y+80,v*350,12,a,6)}
 text(S,X,Y-95,35);text(Math.round(m).toLocaleString('zh-CN')+p.unit,X,Y,90,a);break}
 case 'rolling-list':case 'macro-keywords':case 'mixed-lines':case 'paper-flicker':{
 const j=u*(l.length-1);
 box(X-280,Y-43,560,86,a,9);
 l.forEach((line,i)=>{let d=i-j,k=Math.exp(-d*d*3);g.save();if(mode==='macro-keywords')g.filter='blur('+((1-k)*6)+'px)';if(mode==='paper-flicker')g.rotate(.03*Math.sin(i+z*4));text(line,X+(mode==='mixed-lines'?80*Math.sin(z+i):0),Y+d*94,40+29*k,k>.56?b:'#ddd');g.restore()});break}
 case 'glass-input':case 'search-focus':case 'result-card':{
 photo(0,0,0,W,H);box(0,0,W,H,'#0a0b1866');
 at(X,Y-(mode==='result-card'?145:0)*v,0,.7+.3*v,()=>{box(-325,-52,650,104,'#f3f4ffee',40);text(S.slice(0,Math.ceil(v*S.length))+'│',0,0,42,b);dot(267,0,19,a)});
 if(mode==='search-focus')text(l[0],X,Y+114*q,32);if(mode==='result-card')photo(1,X-165,Y-51,330,240*v+1);break}
 case 'focus-trace':case 'ink-wipe':case 'brush-names':case 's04-red-thread-launch':{
 const pts=Array.from({length:90},(_,i)=>{const k=i/89*v;return [W*(.08+.84*k),Y+Math.sin(k*7+p.first)*((mode==='s04-red-thread-launch')?145:14)]});
 if(mode==='focus-trace'){photo(0,0,0,W,H);const xx=x+(p.ex*W-x)*u,yy=y+(p.ey*H-y)*u;g.strokeStyle=a;g.lineWidth=6;g.strokeRect(xx-100,yy-65,200,130);dot(xx,yy,7,a)}
 else{if(mode==='brush-names')g.translate(0,Y*.45);path(pts,a,mode==='s04-red-thread-launch'?7:68*amp);dot(...pts.at(-1),12,a);text(S,X,Y-3,49)}
 break}
 case 'ocean-beams':case 'polar-star':case 'halo-opener':case 'solar-halo':case 'magnet-array':{
 if(mode==='ocean-beams'){gl(x,y-160,520,'#208eaa');for(let i=0;i<N;i++){let dx=320*Math.sin(24*i+z*.25);path([[x+dx,0],[x+dx*2,H],[x+dx*2+68,H]],'#c2fffc21',1,true)}}
 else if(mode==='magnet-array'){for(let i=0;i<N;i++){const r=60+120*q+24*Math.sin(8*i+z);dot(x+Math.cos(i*T/N+z)*r,y+Math.sin(i*T/N+z)*r,5*amp,a)}}
 else{gl(x+65*Math.cos(z),y,300,a);dot(x,y,145+22*q,b);if(mode==='solar-halo'||mode==='polar-star'){if(media.length)photo(0,x-70,y-70,140,140);else text(S,x,y,34,a,240)}
 if(mode==='polar-star')at(x,y,z,1,()=>{for(let i=0;i<8;i++)star(180*q*Math.cos(i*PI/4),180*q*Math.sin(i*PI/4),43)});
 if(mode==='halo-opener')for(let i=0;i<3;i++)photo(i,x-110+(i-1)*199*q,y-110,220,220,110)}
 break}
 case 'film-gate':case 'film-wrap':case 'film-burn':case 'flash-cut':case 'digital-tear':case 'crt-signals':case 'source-scan':case 'motion-transitions':case 'glass-texture':case 'ripple-glass':case 'spectral-poster':{
 photo(0,0,0,W,H,0);
 if(['flash-cut','motion-transitions'].includes(mode)){g.save();g.beginPath();g.arc(x,y,v*W,0,T);g.clip();photo(1,0,0,W,H,0);g.restore();dot(x,y,16,a)}
 if(['film-burn','flash-cut'].includes(mode)){gl(x+(u-.5)*W,y,360*amp,mode==='film-burn'?'#ff6433':'#ffffff');gl(x,y,200*q+.1,a)}
 if(mode==='film-wrap'){at(X,Y,-.48,1,()=>{for(let i=0;i<N;i++)box((i/N-.5)*W+80*u,-H,8*amp,H*2,'#fff3')})}
 if(mode==='film-gate')for(let i=-1;i<17;i++){const yy=(i+u)*44;for(let xx of [0,W-53]){box(xx,yy,53,45,b);box(xx+12,yy,29,23,'#fff',3)}}
 if(mode==='digital-tear'||mode==='glass-texture'||mode==='ripple-glass'||mode==='crt-signals'||mode==='spectral-poster'){
 let k=mode==='glass-texture';for(let i=0;i<N;i++){let dy=(k?W:H)/N*i,sh=Math.sin(3*i+z*2)*amp*27;
 if(mode==='ripple-glass')sh=Math.sin(Math.abs(dy-y)*.054-z*3)*amp*15;
 if(k)g.drawImage(c,dy,0,W/N,H,dy,sh,W/N,H);else g.drawImage(c,0,dy,W,H/N,sh,dy,W,H/N);
 if(mode==='crt-signals')box(0,dy,W,3,'#12132488');if(mode==='spectral-poster')box(0,dy,W,H/N,i%2?'#ff007723':'#00baff33')}}
 if(mode==='source-scan'){title();box(0,H*u,W,H*(1-u),'#030512db');box(0,H*u,W,6,a)}
 if(['ripple-glass','film-gate','crt-signals','spectral-poster'].includes(mode))text(S,X,Y+13*Math.sin(z),64);
 break}
 default:drawType(mode,u,z,a,b,S,l,q,v,N,amp);
 }
 g.restore()
}

function drawType(mode,u,z,a,b,S,l,q,v,N,amp){
 const point=(i,n,r)=>[X+r*Math.cos(i*T/n),Y+r*Math.sin(i*T/n)];
 if(mode.startsWith('s0')){
  // 控制器的平面示意。正式三维另有真实几何工程生成器。
  if(mode==='s02-anime-awakening'||mode==='s05-watercolor-lyric-mv'){
   dot(X,Y+160-260*v,104,a);for(let i=0;i<45;i++)dot(23*i,Y+40+Math.sin(i*.38+z)*26,58,'#6089bf49');
   at(X,Y+120-120*v,-q*.1,.88+v*.24,()=>{path([[-125,126],[-74,-62],[0,-124],[64,-77],[130,126]],'#404b70',2,true);box(-50,-24,100,20*v,a,6)});
   if(mode==='s05-watercolor-lyric-mv')l.forEach((s,i)=>{g.globalAlpha=Math.max(0,1-Math.abs(u*(l.length-1)-i));text(s,X,Y+150,54)})
  }else{const labels={'s01-perspective-illusion':'透视镜头','s03-3d-story-mv':'叙事机位','s07-map-route-3d':'路线进度','s06-cel-anime-3d':'赛璐璐光照'};
   text(labels[mode]+' · '+Math.round(u*100)+'%',X,Y-58,51,a);
   path([[100,Y+55],[W-100,Y+55]],'#cdd4e2',2);dot(100+u*(W-200),Y+55,19,a);text('Blender  /  Cycles',X,Y+137,23)}
  return
 }
 switch(mode){
 case 'warning-tape':case 'torn-title':case 'kinetic-highlight':
  if(mode!=='warning-tape')photo(0,0,0,W,H);
  for(let i=0;i<3;i++)at(X+((i%2?-1:1)*(1-ease(u*1.7-i*.16))*W),Y+(i-1)*101,(i-1)*.1,1,()=>{
   const rag=Array.from({length:86},(_,j)=>[j*14-602,41+Math.sin(j*32)*7]);path([[-650,-47],[650,-47],...rag.reverse()],i===1?a:'#f5f1e9',0,true);
   text(mode==='warning-tape'?'⚠   '+S+'   ⚠':i===1?S:l[i%l.length],0,0,55,b)
  });break
 case 'paper-stock':case 'pencil-press':
  box(0,0,W,H,'#f0e7d0');for(let i=0;i<1700;i++){let x=(i*331)%W,y=(i*i*73+i)%H;path([[x,y],[x+12,y-4+q]],'#402d201d',1)}
  if(mode==='pencil-press')for(let j of [-1,1])for(let i=1;i<34;i++)path([[X,Y],[X+j*(45+i)*q,Y-100+i],[X+j*i,Y+78],[X,Y]],'#31281944',1)
  g.beginPath();g.rect(0,0,W*v,H);g.clip();text(S,X,Y,94,b);break
 case 'liquid-chrome':case 'molten-type':case 'candy-type':{
  const candy=mode==='candy-type',hot=mode==='molten-type';
  const m=g.createLinearGradient(0,Y-90+32*Math.cos(z),0,Y+95+32*Math.cos(z));
  [b,'white',a,hot?'#d02010':'#46568b','#fff',a].forEach((s,i)=>m.addColorStop(i/5,s));
  g.shadowColor=a;g.shadowBlur=hot?44:9;
  at(X,Y+Math.sin(2*z)*(candy?24:7)*amp,0,.8+.27*v,()=>{text(S,0,0,117,m);if(candy)for(let i=0;i<14;i++)dot(Math.sin(i*47)*370,Math.cos(i+z)*155,14,a)});
  if(hot)for(let i=0;i<N;i++)box(X-260+i*520/N,Y+23,6,amp*(20+Math.sin(z+i)*19),a,3);break}
 case 'mark-cycle':
  for(let i=0;i<4;i++){g.globalAlpha=Math.max(0,1-Math.abs(3*u-i));photo(i,0,0,W,H)}g.globalAlpha=1;
  at(X,Y,z,1,()=>{text('✦',0,0,175,a)});text(S,X,Y+126,45);break
 case 'icon-line':text(l[0],X-187,Y,45,'white',275);text(l[1]||S,X+187,Y,45,'white',275);at(X,Y,z,1,()=>{text('✳',0,0,103,a)});break
 case 'dust-type':{
  text(S,X,Y,112,a);
  const data=g.getImageData(0,0,W,H).data;g.clearRect(0,0,W,H);if(!p.transparent)box(0,0,W,H,b);
  for(let i=0;i<W*H;i+=3)if((i/W|0)%3===0&&data[4*i]===parseInt(a.slice(1,3),16)&&data[4*i+3]){const k=sat(1.7*u-i%W/W);dot(i%W+k*k*amp*(200+145*Math.cos(i)),(i/W|0)+k*83*Math.cos(i*99),1.8-k,a)}
  break}
 case 'lyric-burst':case 'type-shake':
  if(mode==='lyric-burst')for(let i=0;i<N;i++)path([point(i,N,151+q*42),point(i,N,202+q*(50+i%4*12))],a,4);
  l.forEach((s,i)=>{const d=i-u*(l.length-1);g.globalAlpha=Math.max(0,1-Math.abs(d));text(s,X+Math.sin(z*12)*amp*(mode==='type-shake'?25:3),Y+36*d,82,i%2?a:'#fff')});break
 case 'letter-echo':case 'spring-words':
  Array.from(S).forEach((s,i,arr)=>{let f=sat(u*1.7-i*.42/arr.length),step=Math.min(91,812/arr.length);
   for(let j=mode==='letter-echo'?5:0;j>=0;j--){g.globalAlpha=1-j*.16;
    text(s,X+(i+.5-arr.length/2)*step,Y+(214+j*35)*Math.exp(-f*4)*Math.cos(f*13)+j*11,step,j?a:'white')}
  });break
 default:throw Error('无分支 '+mode)
 }
}

return {frame};
};
