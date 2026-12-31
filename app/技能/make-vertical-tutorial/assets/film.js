/* 工作台用的本地 Three.js 片盘。只为当前可见的画布保留一个 WebGL 上下文。 */
const filmDesk=(()=>{
 let surface,world,camera,model,broken=false,time=0,angle=0,tiltX=.24,tiltY=-.29,impulse=0;
 let stopReel=()=>{},stopStrip=()=>{};
 function setup(){
  const T=window.THREE;
  surface=new T.WebGLRenderer({alpha:true,antialias:true,powerPreference:'default'});
  const pixels=Math.round(Math.min(384,Math.max(280,(window.devicePixelRatio||1)*198)));
  surface.setSize(pixels,pixels,false);
  surface.domElement.setAttribute('aria-hidden','true');
  world=new T.Scene();camera=new T.PerspectiveCamera(26,1,.16,24);camera.position.z=5.32;
  model=new T.Group();model.rotation.order='YXZ';world.add(model);
  const metal=new T.ShaderMaterial({
   vertexShader:'varying vec3 n,v,p;void main(){vec4 q=modelViewMatrix*vec4(position,1.);v=-q.xyz;p=position;n=normalMatrix*normal;gl_Position=projectionMatrix*q;}',
   fragmentShader:[
   'varying vec3 n,v,p;void main(){vec3 N=normalize(n),V=normalize(v),R=reflect(-V,N);',
   'float r=length(p.xy),a=atan(p.y,p.x);',
   'float fres=1.-abs(dot(N,V));',
   'float l=.25+.34*(.5+.5*R.y)+.25*R.x;',
   'float sheen=cos(2.*a+1.+R.x*1.85);',
   'l+=.16*sheen+.19*pow(max(0.,sheen),5.);',
   'l+=.36*smoothstep(.48,.53,R.y)-.26*smoothstep(.72,.74,R.y);',
   'l+=.28*pow(abs(sin(6.*R.x+3.*R.y)),8.);',
   'l+=.07*fres+.055*sin(3.*a)+.015*sin(381.*r)+.009*sin(112.*r+6.*a);',
   'l*=.51+.49*abs(N.z);l+=.29*pow(abs(sin(5.*R.x-4.*R.y)),22.);',
   'gl_FragColor=vec4(clamp(vec3(l*.992,l,l*1.012)+vec3(.028,.02,.008),.055,1.),1.);}'
   ].join('\n')
  });
  const basic=c=>new T.MeshBasicMaterial({color:c});
  const ink=basic(0x161512),edge=basic(0x57534b),shadow=basic(0x302c26),ivory=basic(0xffedcd),orange=basic(0xff501c);
  function add(geo,mat,z=0,x=0,y=0){
   const mesh=new T.Mesh(geo,mat);mesh.position.set(x,y,z);model.add(mesh);return mesh
  }
  function cylinder(r,h,z,mat){
   const c=new T.CylinderGeometry(r,r,h,96);c.rotateX(Math.PI/2);return add(c,mat,z)
  }
  function ring(r,t,z,mat){add(new T.TorusGeometry(r,t,8,108),mat,z)}
  const plate=new T.Shape();plate.absarc(0,0,1.064,0,Math.PI*2,false);
  for(let i=0;i<6;i++){
   const a=i*Math.PI/3,hole=new T.Path();
   hole.absarc(Math.cos(a)*.64,Math.sin(a)*.64,.253,0,Math.PI*2,true);plate.holes.push(hole)
  }
  const geo=new T.ExtrudeGeometry(plate,{depth:.029,bevelEnabled:true,bevelThickness:.018,bevelSize:.013,bevelSegments:3,curveSegments:32});
  add(geo,metal,-.184);cylinder(1.069,.02,-.208,shadow);
  const wound=new T.ShaderMaterial({
   vertexShader:'varying vec2 coord;void main(){coord=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:'varying vec2 coord;void main(){float r=length(coord),a=atan(coord.y,coord.x);float g=.078+.022*sin(r*250.)+.075*pow(max(0.,sin(2.*a+.2)),5.)+.018*cos(67.*r);gl_FragColor=vec4(g*1.08,g,g*.95,1.);}'
  });
  cylinder(.994,.242,-.009,wound);
  for(let j=1;j<8;j++)cylinder(.996,.005,-.125+j*.029,edge);
  add(geo,metal,.127);
  ring(1.033,.010,.173,edge);ring(1.013,.012,.178,metal);ring(.967,.003,.176,edge);
  ring(.317,.009,.175,edge);ring(.304,.014,.176,metal);
  cylinder(.279,.051,.196,ink);cylinder(.247,.051,.216,orange);
  ring(.243,.009,.236,ivory);ring(.141,.011,.245,shadow);
  cylinder(.123,.049,.257,metal);cylinder(.077,.022,.283,ink);
  for(let i=0;i<6;i++){
   let a=(i+.5)*Math.PI/3,x=.391*Math.cos(a),y=.391*Math.sin(a);
   add(new T.CircleGeometry(.038,20),shadow,.177,x,y);
   add(new T.CircleGeometry(.029,20),metal,.18,x,y);
   add(new T.BoxGeometry(.041,.009,.005),ink,.183,x,y).rotation.z=a+.35;
   const bar=add(new T.BoxGeometry(.022,.105,.009),i===1?orange:shadow,.176,.943*Math.cos(a),.943*Math.sin(a));bar.rotation.z=a+Math.PI/2
  }
 }
 function reel(el){
  stopReel();time=0;
  if(!el||broken)return;
  const board=el.closest('.map-board');
  try{if(!surface)setup()}catch(e){broken=true;return}
  el.append(surface.domElement);
  const canvas=surface.domElement;
  let nextPaint=0,pointer=null,targetX=.24,targetY=-.29,watching=true,raf=0,rendered=false,scroll=window.scrollY,closed=false;
  function cancel(){cancelAnimationFrame(raf);raf=0}
  function lost(ev){
   ev?.preventDefault();cancel();rendered=false;
   canvas.style.visibility='hidden';el.classList.remove('projecting')
  }
  function restored(){rendered=false;wake()}
  function run(t){
   raf=0;
   if(closed||!el.isConnected||!watching||document.hidden||surface.getContext().isContextLost())return;
   const dt=Math.min(65,Math.max(0,t-time));
   if(!rendered||t>=nextPaint-1.4){nextPaint=!rendered||t-nextPaint>18?t+16.4:nextPaint+16.4;
    if(pointer){applyAim(pointer);pointer=null}
    time=t;const a=1-Math.exp(-dt*.011);
    tiltX+=(targetX-tiltX)*a;tiltY+=(targetY-tiltY)*a;
    angle=(angle+dt*Math.max(.00022,.00037+impulse))%(Math.PI*2);
    impulse*=Math.exp(-dt*.0047);
    try{
     model.rotation.set(tiltX,tiltY,angle,'YXZ');
     surface.render(world,camera);
     if(!rendered){canvas.style.visibility='';el.classList.add('projecting');rendered=true}
    }catch(err){lost();return}
   }
   wake()
  }
  function wake(){if(!closed&&!raf&&watching&&!document.hidden)raf=requestAnimationFrame(run)}
  function resume(){cancel();wake()}
  function aim(e){pointer=e}
  function applyAim(e){
   const r=board.getBoundingClientRect();
   targetX=.25+(e.clientY-r.top-r.height/2)/r.height*.52;
   targetY=-.27+(e.clientX-r.left-r.width/2)/r.width*.68
  }
  const reset=()=>{pointer=null;targetX=.24;targetY=-.29};
  const scrollBy=()=>{if(watching)impulse=Math.min(.002,Math.max(-.002,impulse+(window.scrollY-scroll)*.000012));scroll=window.scrollY};
  const tap=()=>{impulse=.0033};
  const visible=new IntersectionObserver(entries=>{
   watching=entries[entries.length-1].isIntersecting;resume()
  });
  visible.observe(el);
  const events=[
   [board,'pointermove',aim],[board,'pointerleave',reset],[board,'click',tap],
   [window,'scroll',scrollBy],[window,'pageshow',resume],[window,'focus',resume],
   [document,'visibilitychange',resume],[document,'resume',resume],
   [canvas,'webglcontextlost',lost],[canvas,'webglcontextrestored',restored]
  ];
  for(const [node,type,fn] of events)node.addEventListener(type,fn);
  if(surface.getContext().isContextLost())lost();else wake();
  stopReel=()=>{closed=true;cancel();visible.disconnect();
   for(const [node,type,fn] of events)node.removeEventListener(type,fn)}

 }


 // 每格的空间位置固定。滑动只旋转共同父层，保留静止时的透视。
 let center=0;
// 一次页面加载取样一次。选题、收藏、卡片、画布等重绘都保留当前胶片。
 let batch=null;
 const filmHistory='studio.film.recent.v1';
 function shuffle(values){
  for(let i=values.length-1;i>0;i--){
   const j=Math.floor(Math.random()*(i+1));
   [values[j],values[i]]=[values[i],values[j]]
  }
  return values
 }
 function eligible(x){
  if(!deskTree.libraryMaterial(x))return false;
  if(x.g!==groups[1])return !!(poster(x)||x.video||special(x));
  const f=fxSamples[x.id];
  return !!(f&&(f.kind==='control'||f.kind==='wave'||f.kind==='compare'&&f.files?.length))
 }
 function drawBatch(){
  const old=load(filmHistory);
  const history=Array.isArray(old)?old.filter(Array.isArray).slice(-12):[];
  const recent=new Map();
  history.forEach((ids,i)=>ids.forEach(uid=>recent.set(uid,i)));
  // 每库先随机打散，再把近期看过的移到队尾，库变小时从最早用过的补位。
  const pools=shuffle(groups.map(group=>shuffle(items(group).filter(eligible))
    .sort((a,b)=>(recent.get(b.uid)??-1)-(recent.get(a.uid)??-1))));
  const picks=[],seen=new Set();
  while(picks.length<18){
   const before=picks.length;
   for(const pool of pools){
    let x;
    while(pool.length&&!x){
     const next=pool.pop();
     if(!seen.has(next.uid))x=next
    }
    if(!x)continue;
    seen.add(x.uid);picks.push(x);
    if(picks.length===18)break
   }
   if(picks.length===before)break
  }
  // 窗口对着队列中段，让正面连续四格覆盖四库，不受首尾衔接影响。
  const mid=Math.floor(picks.length/2);
  if(picks.length)save(filmHistory,[...history.slice(-11),picks.map(x=>x.uid)]);
  return picks.slice(mid).concat(picks.slice(0,mid))
 }
 // 几乎纯色的封面直接停在现有原片的具体时刻，不改动四库。
 const coverTime=new Map(Object.entries({"Koda 灵感|z52-claim-to-mark":4.404,"Koda 灵感|z54-dot-to-system":2.733,"Koda 灵感|p53-integrations-launch-arrow":1.733,"Koda 灵感|z65-intro-to-create-button":3.367,"效果与转场|builtin.eyedropper-fill@1":0,"效果与转场|builtin.color-link@1":0,"效果与转场|builtin.aux-channel-extract@1":0,"效果与转场|builtin.identifier@1":0,"MotionFace|49e6587c":20.5,"MotionFace|9242b5ee":10.167,"MotionFace|a589ef2a":97.967,"MotionFace|76e411c3":7.8,"MotionFace|e8855dfe":0,"MotionFace|0b5aea77":0,"MotionFace|6b84bbf5":0,"MotionFace|3fb9f446":0,"MotionFace|e54f5672":0,"MotionFace|9a9fa65f":0,"MotionFace|9e188013":0,"MotionFace|b8465a7b":10.167,"MotionFace|c7c779b1":6.0,"MotionFace|c6cf5711":5.733,"MotionFace|1e5c08ce":4.5,"MotionFace|88ad9830":2.3,"MotionFace|bdde2b16":2.167,"MotionFace|fcdd866d":7.88,"E 盘源码|035":29.0,"E 盘源码|062":13.6,"E 盘源码|128":14.433,"E 盘源码|244":8.7,"E 盘源码|256":12.3,"E 盘源码|266":13.783}));
 function stripStill(x){
  const fallback=x.g===groups[1]||poster(x)?still(x):'';
  if(!coverTime.has(x.uid)&&fallback)return fallback;
  const t=coverTime.get(x.uid)||(!fallback&&x.video?0.08:0);
  if(t&&x.video)return fallback+'<video class="coverStill" preload="auto" muted playsinline aria-hidden="true" disablepictureinpicture src="'+esc(x.video.split('#')[0])+'#t='+t+'"></video>';
  const f=fxSamples[x.id];
  if(x.g===groups[1]&&f?.kind==='compare')return '<span class="coverSplit"><img alt="" src="'+samplePath(f.files[0])+'">'+still(x)+'</span>';
  return fallback
 }
 function strip(){
  const choices=batch??(batch=drawBatch());
  if(choices.length<6)return '';
  return '<section class="strip" aria-label="四库随机胶片，可左右拖动"><div class="reelFrame"><div class="turntable">'+choices.map(x=>
   '<div class="cell"><article data-i="'+x.i+'" class="card"><button data-open="'+x.i+'" class="open" aria-label="'+esc(display(x.g)+'，'+x.t+'，'+sampleLabel(x))+'"><span class="pic">'+stripStill(x)+'<span class="peek"></span></span></button></article></div>').join('')+'</div></div>'+
   '<button class="previous" aria-label="上一张素材" title="上一张素材">←</button><button class="next" aria-label="下一张素材" title="下一张素材">→</button></section>'
 }
 function spin(){
  stopStrip();
  const root=document.querySelector('.strip');if(!root)return;
  for(const v of root.querySelectorAll('.coverStill')){
   v.addEventListener('error',()=>v.remove(),{once:true});
   if(v.error)v.remove()
  }
  const cells=Array.from(root.querySelectorAll('.cell')),frame=root.querySelector('.reelFrame'),wheel=root.querySelector('.turntable'),n=cells.length,unit=360/n;
  let ghost=null,drop=null;
  function resetDrag(){
   if(ghost)workShelf.edgeStop();
   ReelDrop.reset();
   ghost?.remove();ghost=null;drop?.classList.remove('receive');drop=null;
   root.classList.remove('pinning');frame.classList.remove('grabbing')
  }
  function hoverBranch(e){
   if(!ghost||!drag)return;
   const {clientX,clientY}=e;
   workShelf.edgeFollow(clientX,clientY,()=>hoverBranch({clientX,clientY}));
   const dest=workShelf.hit(e.clientX,e.clientY);
   const can=ReelDrop.hover(dest,all[+drag.tile.dataset.i]);
   if(dest!==drop){drop?.classList.remove('receive');drop=dest;if(can)drop?.classList.add('receive')}
   ghost.style.transform='translate3d('+(e.clientX+14)+'px,'+(e.clientY-45)+'px,0) rotate(-4deg)';
   ghost.lastElementChild.textContent=can&&drop?'松开放到「'+drop.querySelector('span').textContent+'」':'拖到思路树的分支上'
  }
  let width=0,raf=0,scroll=window.scrollY,drag,velocity=0,shown=center,dest=center,clickLock=false,spring=0,last=0,visible=false;
  const buttons=cells.map(el=>el.querySelector('button')),previous=new Int8Array(n).fill(-1);
  const map=document.querySelector('.map-board');
  const still=()=>map?.classList.contains('is-still');
  let radius=0,pending=0,priorShown=Infinity,gliding=false,mouse=null;
  const wrap=v=>((v%n)+n)%n;
  function layout(){
   width=cells[0].offsetWidth||1;
   radius=(width*.5)/Math.tan(Math.PI/n);
   cells.forEach((el,i)=>el.style.transform='rotateY('+(i*unit)+'deg) translateZ('+radius+'px)');
   priorShown=Infinity;paint()
  }
  function paint(){
   if(priorShown===shown)return;
   priorShown=shown;
   wheel.style.transform='translateZ('+(-radius)+'px) rotateY('+(-shown*unit)+'deg)';
   const front=wrap(Math.round(shown));
   for(let i=0;i<n;i++){
    const state=front===i?2:Math.abs(wrap(i-shown+n/2)-n/2)<3.8?1:0;
    if(previous[i]===state)continue;
    const el=cells[i];el.style.visibility=state?'visible':'hidden';
    buttons[i].tabIndex=state===2?0:-1;
    el.classList.toggle('front',state===2);previous[i]=state
   }
  }
  function batchPaint(){
   if(!pending)pending=requestAnimationFrame(()=>{pending=0;paint()})
  }
  function coast(on){
   if(gliding===on)return;gliding=on;wheel.classList.toggle('coasting',on);
   if(on){endPreview();return}
   if(mouse&&root.isConnected&&!drag&&!doc.open&&root.matches(':hover')&&!workShelf.busy()){
    const node=document.elementFromPoint(mouse[0],mouse[1])?.closest('article.card');
    if(node&&wheel.contains(node))startPreview(node)
   }
  }
  root.addEventListener('pointermove',e=>{if(e.pointerType!=='touch')mouse=[e.clientX,e.clientY]},{passive:true});
  root.addEventListener('pointerleave',()=>{mouse=null});
  function tick(t){
   raf=0;const dt=last?Math.min(.065,Math.max(.001,(t-last)*.001)):1/90;last=t;
   // 临界阻尼的解析解。低刷新率或丢帧后不反弹，快速反向可从当前位置续接。
   const z=20,off=shown-dest,acc=spring+z*off,damp=Math.exp(-z*dt);
   shown=dest+(off+acc*dt)*damp;spring=(spring-z*acc*dt)*damp;
   const done=still()||(Math.abs(dest-shown)<.0008&&Math.abs(spring)<.026);
   if(done){shown=dest;spring=0;last=0}
   else raf=requestAnimationFrame(tick);
   paint();
   if(done)coast(false)
  }
  function seek(v){
   dest=v;center=wrap(Math.round(v));coast(true);
   if(!raf){last=0;raf=requestAnimationFrame(tick)}
  }
  function move(dir){clearTimeout(wheelTimer);if(!drag)seek(Math.round(dest)+dir)}
  const watcher=new IntersectionObserver(([e])=>visible=e.isIntersecting);watcher.observe(root);
  const rs=new ResizeObserver(layout);rs.observe(root);layout();
  root.querySelector('.previous').onclick=()=>move(-1);
  root.querySelector('.next').onclick=()=>move(1);
  root.onkeydown=e=>{if(['ArrowRight','ArrowLeft'].includes(e.key)){
   e.preventDefault();move(e.key==='ArrowRight'?1:-1);
   cells[(Math.round(dest)%n+n)%n].querySelector('button').focus({preventScroll:true})
  }};
  frame.ondragstart=e=>e.preventDefault();
  frame.onpointerdown=e=>{
   if(e.button!==0)return;
   clearTimeout(wheelTimer);if(gliding&&!raf)seek(Math.round(shown));clickLock=false;drag={book:deskTree.branchView().id,tile:e.target.closest("article"),map:document.querySelector("#workspaceTree"),id:e.pointerId,x:e.clientX,last:e.clientX,y:e.clientY,s:shown,t:e.timeStamp};velocity=0
  };
  frame.onpointermove=e=>{
   if(!drag||drag.id!==e.pointerId)return;
   const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
   if(!clickLock&&Math.hypot(dx,dy)<7)return;
   if(!clickLock&&dy<-4&&Math.abs(dy)>Math.abs(dx)*1.15&&drag.tile&&!document.querySelector('#treeForm')){
    ghost=document.createElement('div');ghost.className='dragSample';
    const x=all[+drag.tile.dataset.i];
    ghost.innerHTML='<span class="sampleCover">'+stripStill(x)+'</span><b></b>';document.body.append(ghost);
    workShelf.guideFrom(drag.x);root.classList.add('pinning')
   }
   if(!clickLock){frame.setPointerCapture(e.pointerId);frame.classList.add('grabbing');clickLock=true;coast(true);endPreview();cancelAnimationFrame(raf);raf=last=spring=0}
   if(ghost){hoverBranch(e);return}
   const elapsed=Math.max(1,e.timeStamp-drag.t);
   const speed=(drag.last-e.clientX)*110/width/elapsed;
   velocity+=(speed-velocity)*(1-Math.exp(-elapsed/30));drag.last=e.clientX;drag.t=e.timeStamp;
   shown=drag.s-dx/width;batchPaint()
  };
  function release(e){
   if(!drag||e.pointerId!==drag.id)return;
   if(ghost){
    const target=workShelf.hit(e.clientX,e.clientY),index=+drag.tile.dataset.i,same=drag.map===document.querySelector('#workspaceTree')&&drag.book===deskTree.branchView().id;
    resetDrag();drag=null;coast(false);
    workShelf.afterStrip(same&&e.type==='pointerup'?target:null,index);
    return
   }
   if(clickLock){
    frame.classList.remove('grabbing');
    const speed=still()||e.type!=='pointerup'||e.timeStamp-drag.t>95?0:Math.max(-2.1,Math.min(2.1,velocity));
    spring=speed/.11;seek(Math.round(shown+speed))
   }
   drag=null
  }
  frame.addEventListener('lostpointercapture',e=>{if(drag?.id===e.pointerId)escape({})});
  frame.addEventListener('click',e=>{if(clickLock&&e.detail){e.preventDefault();e.stopPropagation();clickLock=false}},true);
  window.addEventListener('pointerup',release);window.addEventListener('pointercancel',release);
  const scrollShift=()=>{
   const diff=window.scrollY-scroll;scroll=window.scrollY;
   if(!visible||drag||still()||root.matches(':hover')||Math.abs(diff)>innerHeight||doc.open)return;
   seek(dest+diff*.0017)
  };
  // 横向触控板滚动只控制胶片；普通纵向滚动留给页面。
  let wheelTimer=0;
  function sideways(e){
   if(e.ctrlKey||drag||doc.open||!e.cancelable)return;
   const px=e.deltaMode===1?16:e.deltaMode===2?width:1;
   const dx=(e.shiftKey&&!e.deltaX?e.deltaY:Math.abs(e.deltaX)>Math.abs(e.deltaY)?e.deltaX:0)*px;
   if(!dx)return;
   e.preventDefault();clearTimeout(wheelTimer);cancelAnimationFrame(raf);raf=last=spring=0;
   coast(true);shown+=dx/width;dest=shown;center=wrap(Math.round(shown));batchPaint();
   wheelTimer=setTimeout(()=>{wheelTimer=0;if(!drag)seek(Math.round(shown))},115)
  }
  frame.addEventListener('wheel',sideways,{passive:false});
  window.addEventListener('scroll',scrollShift,{passive:true});
  function escape(e){if(drag&&(!e.key||e.key==='Escape')){if(e.key){e.preventDefault();e.stopImmediatePropagation()}if(ghost)workShelf.afterStrip(null);resetDrag();drag=null;seek(Math.round(shown))}}
  window.addEventListener('blur',escape);window.addEventListener('keydown',escape,true);
  stopStrip=()=>{clearTimeout(wheelTimer);cancelAnimationFrame(pending);frame.removeEventListener('wheel',sideways);resetDrag();window.removeEventListener('blur',escape);window.removeEventListener('keydown',escape,true);cancelAnimationFrame(raf);rs.disconnect();watcher.disconnect();window.removeEventListener('scroll',scrollShift);window.removeEventListener('pointerup',release);window.removeEventListener('pointercancel',release)}
 }
 function lift(i){
  let paused=false;try{paused=localStorage.getItem('studio.tree.motion')==='0'}catch{}
  if(document.querySelector('.map-board.is-still')||matchMedia('(prefers-reduced-motion: reduce)').matches||paused)return;
  const tile=opener?.closest('article[data-i]'),detail=doc.querySelector('video,.preview');
  if(!tile||!doc.open||+tile.dataset.i!==+i)return;
  const from=tile.querySelector('.pic').getBoundingClientRect(),to=(detail?.offsetHeight?detail:doc).getBoundingClientRect();
  if(!from.width||!to.width||!to.height)return;
  const dx=from.x-to.x+(from.width-to.width)/2,dy=from.y-to.y+(from.height-to.height)/2;
  const panel=doc.getBoundingClientRect(),origin=(to.x-panel.x+to.width/2)+'px '+(to.y-panel.y+to.height/2)+'px';
  doc.animate([{transformOrigin:origin,opacity:.46,transform:'translate('+dx+'px,'+dy+'px) scale('+Math.min(.8,from.width/to.width)+')'},{transformOrigin:origin,transform:'none',opacity:1}],{duration:390,easing:'cubic-bezier(.2,.82,.24,1)'})
 }
 return {reel,strip,spin,lift,busy:()=>!!document.querySelector('.strip .grabbing'),clear:()=>{stopReel();stopStrip()}}
})();

