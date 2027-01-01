'use strict';
const $=s=>document.querySelector(s),all=STUDIO.items,doc=$('#panel'),home='工作台',groups=['Koda 灵感','效果与转场','MotionFace','E 盘源码'],categories={'talking-head':'口播包装','product-demo':'产品与界面','ae-template':'AE 模板','brand':'品牌与标志','data-explainer':'数据讲解','typography':'标题与文字','photo-collage':'照片拼贴','animation-mv':'动画'};
const paths={home:'M3 10l9-7 9 7v11h-6v-7H9v7H3z',book:'M12 6Q6 2 2 5v15q5-3 10 0 5-3 10 0V5q-5-3-10 1v14',heart:'M12 21 3.8 13C-2 6 6 0 12 6 18 0 26 6 20.2 13Z',stack:'m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',fx:'m11 2 2.6 7L21 12l-7.4 2.6L11 22l-2.6-7.4L1 12l7.4-3zM19 2v5m-2.5-2.5h5',mf:'M5 20V5l7 8 7-8v15',code:'m7 7-5 5 5 5m10-10 5 5-5 5m-3-14-4 18',film:'M3 3h18v18H3ZM7 3v18M17 3v18M3 9h4m10 0h4M3 15h4m10 0h4',lesson:'M3 4h18v13H3zM9 21l3-4 3 4M10 8l5 2.5-5 2.5z',type:'M4 8V4h16v4M12 4v16m-4 0h8',tool:'M2 6h20M2 12h20M2 18h20M8 4v4m8 2v4m-9 2v4',box:'M3 7l9-5 9 5v10l-9 5-9-5zM3 7l9 5 9-5m-9 5v10',arr:'M5 12h14m-6-6 6 6-6 6',next:'m9 6 6 6-6 6',search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0Zm-2 5 6 6',close:'m5 5 14 14M5 19 19 5',copy:'M9 9h12v12H9zM4 16H3V3h13v1',grid:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',list:'M3 5h18M3 12h18M3 19h18',anchor:'M15 5a3 3 0 1 1-6 0 3 3 0 1 1 6 0ZM12 8v13M3 13q1 8 9 8t9-8M8 11h8',clock:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM12 6v6l4 2',ratio:'M5 19 19 5M9 6a3 3 0 1 1-6 0 3 3 0 1 1 6 0zm12 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0Z',send:'M6 18 18 6M7 6h11v11'};
Object.assign(paths,{edit:'m14 5 5 5m-16 11 5-1 13-13-5-5L3 15z',plus:'M12 5v14M5 12h14',fold:'M4 10V4h6M14 4h6v6M4 14v6h6M20 14v6h-6',unfold:'M10 4v6H4M14 4v6h6M4 14h6v6M20 14h-6v6',export:'M12 3v12M7 10l5 5 5-5M4 15v5h16v-5',columns:'M3 4h8v16H3zm10 0h8v16h-8z',fx:'M3 5h18M3 12h18M3 19h18M7 2v6m10 1v6M9 16v6',home:'M3 5h18v14H3ZM9 5v14M9 12h12'});
const icon=(i,w=19)=>'<svg width="'+w+'" height="'+w+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+paths[i]+'"/></svg>';
const names=['工作台','制作要求','长期记忆','禁止做','我的收藏',...groups,'参考片','教学片','字效','原件与工具','配套技能'],keys=['home','book','memory','ban','heart','stack','fx','mf','code','film','lesson','type','box','tool'],glyph=g=>keys[names.indexOf(g)]||'stack',display=g=>!FrameDesk.local&&groups.includes(g)?['灵感海报','效果对比','场景构图','矢量图形'][groups.indexOf(g)]:({'Koda 灵感':'灵感库','E 盘源码':'E 盘源码库','参考片':'桌面参考片','教学片':'制作方法课','字效':'文字动效'})[g]||g;
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),load=k=>{try{return JSON.parse(localStorage.getItem(k)||'[]')}catch{return []}},save=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch{}};
let family='';let fav=new Set(load('studio.favs')),recent=load('studio.history'),active=home,filter='',org='',query='',tab=0,list=load('studio.large').length>0,shown,prev=home,opener;
const tag=x=>categories[x.cat]||x.cat||x.g,by=(g,id)=>all.find(x=>x.g===g&&x.id===id),rule=id=>by('制作要求',id)?.i,items=g=>g==='我的收藏'?all.filter(x=>fav.has(x.uid)&&isActive(x)):all.filter(x=>x.g===g&&!x.ruleCard);
const reelLink=p=>typeof p==='string'&&/^(?:资源|程序|技能)\//.test(p)?window.__fdInit.base+p.split('/').map(encodeURIComponent).join('/'):p;
const reelName=s=>String(s||'').replace(/(?:Flova\s*)?Koda\s*(?:·\s*)?(?:本地)?灵感(?:图)?库/g,'灵感库').replace(/(?:Flova\s*)?Koda\s*效果与转场/g,'效果与转场').replace(/Koda 离线导出/g,'原库导出');
const reelTake=new Set(window.__fdInit.takeIds);
for(const x of all){
 x.t=reelName(x.t);x.d=reelName(x.d);
 if(x.origin)x.origin=reelName(x.origin);
 if(x.g==='Koda 灵感')x.key='灵感库 '+(x.key||'');
 if(x.g==='原件与工具'&&x.id==='koda')x.t='灵感库';
 const reg=window.ReelKits[x.g+'|'+x.id];
 if(reg&&FrameDesk.owner){
  const {c,...spec}=reg;Object.assign(x,spec);
  x.d=c.note+'。'+c.info+'\n\n原版记录 · '+spec.originalState+'\n'+x.d;
  x.key=(x.key||'')+' '+c.title+' '+c.note+' 独立实现';
  x.links=[['组件说明',spec.take+'/使用说明.md'],['组件目录',spec.take],...(x.links||[])];
 }
 x.takeable=reelTake.has(x.g+'|'+x.id);
 if(!FrameDesk.owner||reg){
  x.links=(x.links||[]).map(([k,u])=>[k,reelLink(u)]);
  if(x.video)x.video=reelLink(x.video);
  if(x.img)x.img=reelLink(x.img);
  if(x.cmd){
   const env=window.__fdInit;
   if(env.platform==='darwin'){
    const quote=v=>"'"+v.replaceAll("'","'\\''")+"'";
    x.cmd=x.cmd.replace(/^&\s+/,'').replace(/"(\{ROOT\}[^"]+)"/g,(_,v)=>quote(v==='{ROOT}/程序/python/python.exe'?env.python:v.replace('{ROOT}',()=>env.root)));
   }else{
   const root=window.__fdInit.root.replaceAll('\\','/').replaceAll("'","''");
   x.cmd=x.cmd.replace(/"(\{ROOT\}[^"]+)"/g,(_,s)=>"'"+s.replace('{ROOT}',()=>root)+"'");
   }
  }
  if(x.g==='原件与工具'&&x.id==='koda')x.links=x.links.filter(([k])=>k!=='原件');
 }
}
const memoGroup='长期记忆';
paths.ban='M12 2a10 10 0 1 0 0 20 10 10 0 1 0 0-20M5 5l14 14';paths.quote='M4 12c0-5 2-7 6-8M4 12h6v7H4zM14 12c0-5 2-7 6-8M14 12h6v7h-6z';
paths.memory='M12 7v5l3 2M3 11a9 9 0 1 1 2.15 7M3 4v7h7';
const archive=window.VIDEO_MEMORY;
const labels={'M0001':'anchor','M0002':'stack','M0003':'lesson','M0004':'fx','M0005':'tool','M0006':'box','M0007':'clock','M0008':'film','M0009':'code','M0010':'memory','M0011':'grid','M0012':'home'};
const fieldNames=['记录类型','应用','范围','禁止做','问题','原因','做法','举一反三','验证','换路','结果','凭据','来源'];
function recordItem(m){
 const ruleCard=m.记录类型==='制作要求';return {ruleCard,g:ruleCard?'制作要求':memoGroup,id:m.编号,t:m.标题,s:m.状态,cat:m.分类,d:fieldNames.map(k=>m[k]).filter(Boolean).join('\n'),key:[m.禁止做?'禁止做 禁项 不允许':'',...m.标签,...m.尝试.map(v=>v.方法+' '+v.失败原因+' '+v.换路)].join(' '),links:[],memory:m}
}
if(!FrameDesk.owner)all.push(...(window.WORK_RULES||[]).map(recordItem));
if(archive?.items)all.push(...archive.items.filter(x=>x.分类!=='工作台'&&x.应用!=='工作台').map(recordItem));
const memoItems=()=>all.filter(x=>x.memory&&!x.ruleCard);
const ruleCards=()=>all.filter(x=>x.ruleCard&&isActive(x));
let ruleView=false;
const memoClass=m=>m.记录类型==='制作要求'?'制作要求':m.记录类型==='经验'?'经验':'视频纠错';
const isActive=x=>x.s!=='已停用';
let memoryStatus='',memoryQuery='';
const stateName=m=>m.状态;
const banGroup='禁止做',drafts=new Map((archive?.negatives||[]).map(b=>[b.编号,b.退回稿]));
const examples=()=>memoItems().filter(x=>x.memory.记录类型==='纠错'&&x.memory.禁止做);
const returned=x=>drafts.get(x.id)||[];
const rounds=()=>examples().flatMap(x=>returned(x).map((d,j)=>({x,d,j,p:d.对照||{}})));
const draftUrl=(v,post=false)=>v&&!v.缺件&&/^[a-f0-9]{64}\.(?:png|jpe?g|webp|mp4|mov|webm|wav|m4a|ogg|mp3)$/.test(v.文件)?window.__fdInit.state+'禁止做/'+(post?'修改后/':'退回稿/')+v.文件:'';
const filled=r=>!!(draftUrl(r.d)&&draftUrl(r.p,true));
const pairState=r=>!isActive(r.x)?'已停用':filled(r)?r.p.状态||'待复验':'待补齐';
const roundRef=r=>esc(r.x.id)+' · 第 '+(r.j+1)+' 次';
let banFilter='',banQuery='',closeMini=null,closeWide=null;
function pairedPane(r,post,mode){
 const v=post?r.p:r.d,url=draftUrl(v,post),label=post?'修改后':'修改前',t=+r.p[post?'后起秒':'前起秒']||0;
 const side=post?'new':'old',source=(post?'改后':'原')+(r.x.cat==='声音'?'音频':'版本');
 let content='',note=v.缺件?'文件缺失':!url?'待补'+source:v.类型;
 if(url&&v.类型==='图片')content='<img src="'+url+'" alt="'+label+'原图" loading="'+(mode==='tile'?'lazy':'eager')+'">';
 else if(url&&['音频','视频'].includes(v.类型)){
    const tag=v.类型==='视频'?'video':'audio';
    if(tag==='audio'){
      const pts=v.波形||[];
      content=pts.length?'<svg class="peaks" viewBox="0 0 '+(pts.length*4)+' 120" preserveAspectRatio="none" aria-label="音频峰值波形">'+pts.map((value,k)=>{const h=Math.max(1,Math.min(100,Number(value)||0));return '<rect x="'+k*4+'" y="'+(60-h/2)+'" width="2.7" height="'+h+'" rx="1.3"/>'}).join('')+'</svg>':'<span class="pair-fallback">音频已归档，点击试听</span>';
    }
    if(tag==='video'||mode!=='tile')content+='<'+tag+' data-track="'+side+'" data-s="'+t+'" muted playsinline preload="'+(mode==='tile'?'metadata':'auto')+'" src="'+url+'#t='+t+'"></'+tag+'>';
 }else{
   content='<span class="pair-fallback"><small>'+(post?'计划改法 · 尚无实物':'原始反馈 · 仅文字')+'</small><b>'+esc(post?(r.p.做法||r.x.memory.做法||'待定位改法'):r.d.反馈)+'</b></span>';
 }
 if(mode==='detail'&&url&&v.类型==='图片')content='<a target="_blank" rel="noopener" href="'+url+'">'+content+'</a>';
 return '<span class="take '+side+'"><span class="take-label"><b>'+label+'</b><small>'+esc(note)+'</small></span><span class="take-media">'+content+'</span></span>'
}
function pairBody(r,mode){
 const live=mode!=='tile',playable=[r.d,r.p].some(v=>v.文件&&!v.缺件&&['视频','音频'].includes(v.类型));
 return '<div class="take-grid">'+pairedPane(r,false,mode)+pairedPane(r,true,mode)+'</div>'+
 (live&&playable?'<div class="time-track"><i></i></div><div class="pair-play">'+(mode==='detail'?'<button class="ghost" data-playpair>同步播放</button><input aria-label="同步位置" type="range" min="0" max="1000" value="0"><button class="ghost" data-hear="old">听修改前</button><button class="ghost" data-hear="new">听修改后</button>':'')+'<span class="time-text">载入中</span></div>':'')
}
function pairRead(r,full){
 const m=r.x.memory,p=r.p;
 const entries=[['错在哪里',p.问题||r.d.反馈],['为什么错',p.原因||'本轮原因待核实'],['应该怎么改',p.做法||m.做法||'待查'],['举一反三',p.举一反三||m.举一反三||'待查同类位置']];
 return '<div class="lesson-grid">'+entries.map(([title,t])=>'<div><strong>'+title+'</strong><p>'+esc(t)+'</p></div>').join('')+'</div>'+
 (full?'<div class="pair-log"><p><b>本轮反馈</b>'+esc(r.d.反馈)+'</p><p><b>禁止做</b>'+esc(r.d.禁止做)+'</p><p><b>适用范围</b>'+esc(r.d.范围)+'</p><p><b>怎样验证</b>'+esc(p.验证||m.验证||'尚待验证')+'</p>'+(p.凭据?'<p><b>复验依据</b>'+esc(p.凭据)+'</p>':'')+'</div>':'')
}
function pairHeading(r){
 return '<div class="pair-title"><strong>'+esc(r.x.t)+'</strong><small>'+esc(r.x.cat)+' · '+roundRef(r)+'</small><span class="pair-state">'+esc(pairState(r))+'</span></div>'
}
function rejectCard(r){
 return '<article class="card old-card split-card" data-i="'+r.x.i+'" data-turn="'+r.j+'"><button class="open" data-return="'+r.x.i+'" data-revision="'+r.j+'" aria-label="'+esc(r.x.t)+' 第 '+(r.j+1)+' 次前后对照">'+pairHeading(r)+pairBody(r,'tile')+
 '<div class="ban-caption">'+icon('ban',16)+'<span>'+esc(r.d.禁止做)+'</span><b>对照详情 '+icon('next',15)+'</b></div></button></article>'
}
function rejectPage(page){
 if(!archive?.negatives){page.innerHTML='<h2>退回索引未载入</h2>';return}
 const allRounds=rounds(),live=allRounds.filter(r=>isActive(r.x)),groups=[['','全部对照',live],['齐','前后齐全',live.filter(filled)],['缺','待补齐',live.filter(r=>!filled(r))],['史','已停用',allRounds.filter(r=>!isActive(r.x))]];
 const m=banQuery.trim().toLowerCase().split(/\s+/).filter(Boolean),found=groups.find(g=>g[0]===banFilter)[2].filter(r=>m.every(t=>(r.x.t+' '+r.x.cat+' '+r.x.id+' '+r.d.反馈+' '+r.d.禁止做+' '+[r.p.问题,r.p.原因,r.p.做法,r.p.举一反三,r.p.验证].join(' ')).toLowerCase().includes(t)));
 found.sort((a,b)=>b.d.登记.localeCompare(a.d.登记)||b.j-a.j);
 page.innerHTML='<div class="hrow"><div><h1>禁止做</h1><p class="lead">只收录视频制作中被退回的版本。悬停并排预览，点击查看原因、改法和同类检查。</p></div><div class="hrow"><div class="seg density">'+['标准卡片','大卡片'].map((k,i)=>'<button class="'+(!!i===list?'active':'')+'" data-view="'+i+'">'+k+'</button>').join('')+'</div><button class="ghost" id="banHelp">'+icon('book',16)+'归档说明</button></div></div>'+
 '<div class="ban-toolbar"><div class="filters">'+groups.map(([k,label,arr])=>'<button data-ban="'+k+'" class="'+(k===banFilter?'active':'')+'">'+label+' <span>'+arr.length+'</span></button>').join('')+'</div><label class="draft-search">'+icon('search',17)+'<input id="draftSearch" type="search" placeholder="搜索反馈、原因、改法或编号" aria-label="查找对照" value="'+esc(banQuery)+'"></label></div>'+
 (found.length?'<section class="grid gallery negatives">'+found.map(rejectCard).join('')+'</section>':'<div class="empty">没有匹配的视频修改记录。</div>');
 const field=$('#draftSearch');
 field.oninput=e=>{if(e.isComposing)return;banQuery=field.value;const a=field.selectionStart;endPreview();render();const input=$('#draftSearch');input.focus({preventScroll:true});input.setSelectionRange(a,a)}
}


function compareController(root,autoplay){
 const tracks=[...root.querySelectorAll('[data-track]')],label=root.querySelector('.time-text'),fill=root.querySelector('.time-track i'),toggle=root.querySelector('[data-playpair]'),slider=root.querySelector('.pair-play input');
 if(!tracks.length)return ()=>{};
 let dead=false,at=0,len=0,playing=false,frame=0,failed=false,started=false;
 function stop(){playing=false;tracks.forEach(el=>el.pause());if(toggle)toggle.textContent='同步播放';cancelAnimationFrame(frame)}
 function fail(){if(dead)return;failed=true;stop();label.textContent='媒体读入失败，请检查格式、起点和本机文件。'}
 function seek(t){at=t;for(const el of tracks)el.currentTime=t+Number(el.dataset.s)}
 function paint(){
    fill.style.width=(at/len*100)+'%';if(slider)slider.value=String(at/len*1000);
    label.textContent=(autoplay?'静音预览 · ':'')+at.toFixed(1)+' / '+len.toFixed(1)+' 秒'+(tracks.length===2?' · 同步区间':' · 单侧');
 }
 function step(){
   if(dead||!playing)return;
   at=Math.max(0,tracks[0].currentTime-Number(tracks[0].dataset.s));
   if(at>=len-.025||tracks.some(t=>t.ended)){
     seek(0);if(autoplay)tracks.forEach(t=>t.play().catch(fail));else stop()
   }
   for(const el of tracks.slice(1))if(!el.seeking&&Math.abs(el.currentTime-Number(el.dataset.s)-at)>.045)el.currentTime=Number(el.dataset.s)+at;
   paint();if(playing)frame=requestAnimationFrame(step)
 }
 function play(){
   if(!len||failed||dead)return;
   if(at>=len-.025)seek(0);
   playing=true;if(toggle)toggle.textContent='同步暂停';
   Promise.all(tracks.map(el=>el.play())).then(()=>{if(!dead&&playing){cancelAnimationFrame(frame);step()}}).catch(()=>{if(!dead&&playing){stop();label.textContent='请点击播放或检查媒体格式'}})
 }
 function start(){
   if(dead||failed||started||tracks.some(el=>el.readyState<2))return;
   len=Math.min(...tracks.map(t=>t.duration-Number(t.dataset.s)));
   if(!(len>0&&isFinite(len)))return fail();
   started=true;seek(0);paint();if(autoplay)play()
 }
 for(const el of tracks){
   el.muted=true;el.onloadeddata=start;el.oncanplay=start;el.onerror=fail;if(el.error)fail()
 }
 if(toggle)toggle.onclick=()=>playing?stop():play();
 if(slider)slider.oninput=()=>{if(len){seek(len*Number(slider.value)/1000);paint()}};
 for(const b of root.querySelectorAll('[data-hear]')){
   b.disabled=!tracks.some(t=>t.dataset.track===b.dataset.hear);
   b.onclick=()=>{
     const active=b.getAttribute('aria-pressed')!=='true';
     for(const btn of root.querySelectorAll('[data-hear]'))btn.setAttribute('aria-pressed',String(btn===b&&active));
     for(const t of tracks)t.muted=!(active&&t.dataset.track===b.dataset.hear);
     if(active&&!playing)play()
   }
 }
 start();
 return ()=>{dead=true;stop();for(const el of tracks){el.onloadeddata=el.oncanplay=el.onerror=null;el.removeAttribute('src');el.load()}}
}
function showMini(card,x){
 const j=Number(card.dataset.turn),d=returned(x)[j],r={x,j,d,p:d.对照||{}};
 const node=document.createElement('section');
 node.id='pairPeek';node.setAttribute('aria-hidden','true');
 node.innerHTML=pairHeading(r)+pairBody(r,'hover')+pairRead(r,false);
 document.body.append(node);
 const area=$('#page').getBoundingClientRect();
 node.style.left=Math.max(14,Math.min(innerWidth-node.offsetWidth-12,area.left+(area.width-node.offsetWidth)/2))+'px';
 const clear=compareController(node,true);
 closeMini=()=>{clear();node.remove();closeMini=null}
}
function quitWide(){
 if(closeWide){closeWide();closeWide=null}
 doc.classList.remove('paired')
}
function openReturn(x,idx){
 endPreview();quitWide();if(!doc.open)opener=document.activeElement;
 $('#dhead').innerHTML='<div class="dtitle"><b>'+icon('ban',17)+' 禁止做 · 修改对照</b><button class="square" id="close" aria-label="关闭详情">'+icon('close')+'</button></div>';
 if(!x){
  $('#inside').innerHTML='<h2>每次退回，单独对照</h2><p>只记录视频制作中真实发生的问题。每次按相同镜号、台词或动作保存前后版本。缺哪一侧就标明，不用其他素材代替。</p><h3>怎样看</h3><p>左边是修改前，右边是修改后。悬停同时静音预览，点击可同步播放和拖动。音频可切换左右试听，避免叠音。</p><h3>下一期怎样用</h3><p>按本期内容查适用的旧错。找出同类位置、对应改法和核查结果。退回稿与改后示例只用于复查。</p>';
 }else{
  doc.classList.add('paired');
  const versions=returned(x),j=idx??versions.length-1,d=versions[j],r={x,d,j,p:d.对照||{}};
  const nav=versions.length>1?'<div class="filters old-history">'+versions.map((item,i)=>'<button data-return="'+x.i+'" data-revision="'+i+'" class="'+(j===i?'active':'')+'">第 '+(i+1)+' 次</button>').join('')+'</div>':'';
  $('#inside').innerHTML=pairHeading(r)+nav+pairBody(r,'detail')+pairRead(r,true)+'<div class="actions"><button class="ghost" data-open="'+x.i+'">查看长期记忆 '+icon('next',16)+'</button></div>'
 }
 if(!doc.open)doc.showModal();doc.scrollTop=0;
 if(x)closeWide=compareController($('#inside'),false)
}
window.addEventListener('scroll',()=>{if(closeMini)endPreview()},{passive:true});
window.addEventListener('resize',()=>{if(closeMini)endPreview()});


function memoCard(x,detail){
 const m=x.memory,sign=labels[x.id]||'memory',n=(parseInt(x.id.slice(1),10)-1)%6;
 if(detail)return '<span class="paper excerpt hue'+n+'"><b>举一反三</b><span>'+esc(m.举一反三||m.问题)+'</span></span>';
 return '<span class="paper memo-paper hue'+n+'"><span class="paper-head">'+icon(sign,18)+'<small>'+esc(memoClass(m))+' · '+esc(m.分类)+'　'+esc(m.编号)+'</small></span><b>'+esc(m.标题)+'</b><span class="paper-foot">'+esc(m.问题)+'</span></span>'
}
function memoryPage(page){
 const data=memoItems(),counts=k=>data.filter(x=>x.s===k).length,live=data.filter(isActive),open=counts('待处理')+counts('待复验');
 if(!archive){page.innerHTML='<h2>长期记忆未载入</h2><p>请核对本机数据库与导出快照。暂时不要把当前状态当作空库。</p>';return}
 const matches=memoryQuery.trim().toLowerCase().split(/\s+/).filter(Boolean);
 const eligible=x=>memoryStatus==='已停用'?!isActive(x):isActive(x)&&(!memoryStatus||memoClass(x.memory)===memoryStatus||memoryStatus==='待跟进'&&['待处理','待复验'].includes(x.s)||x.s===memoryStatus);
 const subset=data.filter(x=>eligible(x)&&(!filter||filter===x.cat)&&matches.every(t=>x.txt.includes(t)));
 const sort={'待处理':0,'待复验':1,'用户要求':2,'已复验':3,'已停用':4};
 subset.sort((a,b)=>sort[a.s]-sort[b.s]||b.memory.更新.localeCompare(a.memory.更新)||a.id.localeCompare(b.id));
 const tagbutton=(k,t,n)=>'<button class="mstat ' +(memoryStatus===k?'picked':'')+'" data-ms="'+esc(k)+'"><span>'+t+'</span><b>'+n+'</b></button>';
 const menu=Array.from(new Set(data.filter(eligible).map(x=>x.cat)));
 page.innerHTML='<div class="hrow"><div><h1>长期记忆</h1><p class="lead">按反馈回看改法，追踪复验结果。</p></div><div class="hrow"><div class="seg density">'+['标准卡片','大卡片'].map((k,i)=>'<button class="'+(!!i===list?'active':'')+'" data-view="'+i+'">'+k+'</button>').join('')+'</div><button class="primary" id="howmemo">'+icon('book',17)+'怎么记一条</button></div></div>'+
 '<section class="recall"><div class="recall-note"><div class="note-title">'+icon('memory',22)+'改法与经验</div><p>按实际结果跟进。</p></div><div class="memory-counts">'+tagbutton('','全部有效',live.length)+tagbutton('视频纠错','视频纠错',live.filter(x=>memoClass(x.memory)==='视频纠错').length)+tagbutton('待跟进','待跟进',open)+tagbutton('已复验','已复验',counts('已复验'))+tagbutton('经验','经验',live.filter(x=>x.memory.记录类型==='经验').length)+tagbutton('已停用','已停用',counts('已停用'))+'</div></section>'+
 '<div class="memory-tools"><label>'+icon('search',17)+'<input id="memoSearch" type="search" placeholder="搜索改法、结果或编号" aria-label="搜索长期记忆" value="'+esc(memoryQuery)+'"></label><span>'+subset.length+' 条匹配 · '+data.reduce((a,x)=>a+(archive.history?.[x.id]||[]).length,0)+' 份历史版本</span></div>'+
 '<div class="bar"><div class="filters">'+['',...menu].map(k=>'<button data-filter="'+esc(k)+'" class="'+(k===filter?'active':'')+'">'+esc(k||'全部分类')+'</button>').join('')+'</div></div>'+
 (subset.length?catalog(subset):'<div class="empty">这组没有匹配的记录。<br><br><button class="ghost" data-ms="">清除筛选</button></div>');
 const search=$('#memoSearch');
 search.oninput=e=>{
   if(e.isComposing)return;
   memoryQuery=search.value;const a=search.selectionStart;render();
   const input=$('#memoSearch');input.focus({preventScroll:true});input.setSelectionRange(a,a)
 }
}
function memoryDetails(x){
 const m=x.memory,part=(k,label,cl='')=>m[k]?'<section class="memblock '+cl+'"><h3>'+label+'</h3><p>'+esc(m[k])+'</p></section>':'';
 const others=(x.ruleCard?ruleCards():memoItems()).filter(y=>y!==x&&isActive(y)&&y.memory.应用===m.应用).map(y=>({i:y.i,m:y.memory,score:(y.cat===x.cat?2:0)+y.memory.标签.filter(t=>m.标签.includes(t)).length})).filter(a=>a.score>0).sort((a,b)=>b.score-a.score).slice(0,3);
 const historyPanel=(archive.history?.[x.id]||[]).slice().reverse().map(h=>'<details><summary>第 '+Number(h.版本)+' 版 · '+esc(h.更新.slice(0,10))+' · '+esc(h.记录类型||h.状态)+' · '+esc(h.状态)+'</summary><p>'+esc(h.标题)+'<br>' +esc(h.做法||'')+(h.结果?'<br>当时结果　'+esc(h.结果):'')+'</p></details>').join('');
 const attempts=m.尝试.map(r=>'<div class="route"><b>试过的办法</b>　'+esc(r.方法)+'<br><b>失败原因</b>　'+esc(r.失败原因)+'<br><b>下一条路</b>　'+esc(r.换路)+(r.新条件?'<br><b>变化条件</b>　'+esc(r.新条件):'')+'</div>').join('');
 return '<div class="memline"><b>'+esc(stateName(m))+'</b><span>'+esc(memoClass(m))+' · '+esc(m.应用)+' · 第 '+Number(m.版本)+' 版 · '+esc(m.更新.slice(0,10))+'</span></div>'+
 part('范围','适用范围')+part('问题',x.ruleCard?'预防的风险':'实际反馈')+part('原因','原因与判断')+part('做法',x.ruleCard?'正确做法':'怎么改','solution')+part('举一反三','哪些地方也要查','related')+part('验证','怎么确认改好了')+part('换路','如果还不行','alternative')+
 (attempts?'<h3>失败记录</h3>'+attempts:'')+part('结果','实际结果')+part('凭据','复验依据')+part('来源',x.ruleCard?'要求来源':'原始依据')+
 (historyPanel?'<h3>历次修改</h3>'+historyPanel:'')+(others.length?'<h3>同类条目</h3><div class="actions">'+others.map(v=>'<button class="ghost" data-open="'+v.i+'">'+esc(v.m.标题)+icon('next',15)+'</button>').join('')+'</div>':'')+
 '<div class="actions">'+(m.记录类型==='纠错'?'<button data-return="'+x.i+'" class="ghost">'+icon('ban',16)+'查看修改前后</button>':'')+'<button id="memcopy" class="ghost">'+icon('copy',16)+'复制复查要点</button><button id="howmemo" class="ghost">补充或更正</button></div>'
}
function howMemory(){
 const id=doc.open&&shown?.memory?shown.id:'';
 if(!doc.open)opener=document.activeElement;
 $('#dhead').innerHTML='<div class="dtitle"><b>长期记忆</b><button class="square" id="close" aria-label="关闭">'+icon('close')+'</button></div>';
 $('#inside').innerHTML='<h2>直接告诉 Codex 就行</h2><p>仅记录视频制作中的问题。请指出具体版本和不合适的地方。Codex 会先查旧记录，逐条写清禁止做法、改法、同类检查和验证结果。仅介绍正向经验时不添加禁项。新说法会保留旧版本。</p><section class="memblock related"><h3>可以这样说</h3><p>'+esc(id?'更新 '+id+'，这次又发现……请把同类情况一起检查，记下改完的结果。':'转场音效不能盖住口播。降低音效，再查一遍其他转场和句尾。')+'</p></section><h3>什么会保留</h3><p>制作要求单独归档。这里记录已发生的错误、原始反馈、失败的尝试和真正有效的办法。待复验表示还没有足够的证据。过时的办法会停用，不再作为下一期的建议。</p><h3>按用户分开保存</h3><p>工作台只读取当前用户的制作纠错记录。记录随本机工作区单独保存。</p>';
 if(!doc.open)doc.showModal();doc.scrollTop=0
}

names.push('我的素材');keys.push('stack');
all.forEach(x=>{if(x.sample&&x.img)x.img=FrameDesk.assets+x.img.slice(7)});
all.push(...FrameDesk.files);
all.forEach((x,i)=>{x.i=i;x.uid=(x.memory?memoGroup:x.g)+'|'+x.id;x.txt=[x.t,x.id,x.g,x.key,x.s,tag(x),x.d].join(' ').toLowerCase()});
const needsCutReview=x=>x.g===groups[0]&&/硬切|跳切/.test(x.d||'');
const resourceHints=x=>{
 if(x.independent)return ['原版记录 · '+x.originalState+'。取用副本包含可编辑组件和使用说明。','自编部分要计入占比，原片、原仓和模板授权分别核实。'];
 if(x.sample)return ['这是内置的原创构图示例，未包含第三方模板或工程。'];
 if(x.userFile)return ['仅引用本机原件。移动文件后请重新导入。'];
 if(x.g===groups[0])return [needsCutReview(x)?'说明提到硬切或跳切。使用前逐处找前一镜的锚点，改完再看片。':'',x.origin==='独立组件'?'本机按提示词补写。实际可见的自编动画要计入占比。':x.origin==='补充输入'?'本机测试使用了示例素材，制作时要换成本期素材。':'', '接口测试只验证调用。另核模板、字体和音画授权。'].filter(Boolean);
 if(x.g===groups[2])return [x.s==='可直接调用'?'本地源码可以调用。制作时需实访站内，分别核对授权和素材。':x.s+'，不要当成可直接交付的工程。'];
 if(x.g===groups[3])return [x.s==='仅参考片'?'这条仅有参考片，不能作为已复用源码的依据。':'当前索引提供代码线索。实际使用前需检查依赖、许可和输出。'];
 if(x.g===groups[1])return [x.origin==='本地独立实现'?'根据效果参数独立实现，来源与原版导出不同。':'本地效果已测。若用于转场，仍需检查前后镜头的视觉锚点。'];
 return []
};
let cutOnly=false;
function nav(){
 const label=active==='检索'?'搜索结果':display(active);
 $('.crumb').innerHTML=(active===home?'<span>我的空间</span>':'<button data-go="工作台">工作台</button>')+icon('next',14)+'<b>'+esc(label)+'</b>';


 const link=i=>{
  const g=names[i];
  const n=g===banGroup?rounds().filter(r=>isActive(r.x)).length:g===memoGroup?items(g).filter(isActive).length:items(g).length;
  return '<button data-go="'+g+'" '+(g===active?'aria-current="page"':'')+' title="'+display(g)+'" aria-label="'+display(g)+'" class="'+(g===active?'active':'')+'">'+icon(keys[i])+'<strong>'+display(g)+'</strong>'+(i?'<span>'+n+'</span>':'')+'</button>'
 };
 const drop=(label,ids)=>'<div class="folder'+(ids.some(i=>names[i]===active)?' in':'')+'"><button class="fold-nav" aria-expanded="false">'+label+'<svg viewBox="0 0 16 16" width="14" height="14"><path d="m4 6 4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></button><div class="subnav">'+ids.map(link).join('')+'</div></div>';
 $('nav').innerHTML=FrameDesk.local?link(0)+drop('四库资源',[5,6,7,8,14])+drop('学习参考',[9,10,11])+drop('工具与技能',[12,13])+link(1)+link(2)+link(3)+link(4):link(0)+link(14)+drop('图形示例',[5,6,7,8])+link(1)+link(4);
 for(const folder of document.querySelectorAll('.folder')){
  const btn=folder.firstElementChild,open=()=>{closeMenus();btn.setAttribute('aria-expanded','true')};
  let focusWasHover=false;
  folder.onmouseenter=()=>{focusWasHover=true;open()};
  folder.onmouseleave=()=>{if(!folder.contains(document.activeElement)||!document.activeElement.matches(':focus-visible'))btn.setAttribute('aria-expanded','false');focusWasHover=false};
  folder.onfocusout=e=>{if(!folder.contains(e.relatedTarget))btn.setAttribute('aria-expanded','false')};
  btn.onclick=e=>{if(btn.matches('[aria-expanded=true]')&&(!e.detail||!focusWasHover))closeMenus();else open();focusWasHover=false};
  btn.onkeydown=e=>{if(e.key==='ArrowDown'){e.preventDefault();open();btn.nextElementSibling.firstElementChild.focus()}}
 }
}
function closeMenus(){for(const btn of document.querySelectorAll('.fold-nav[aria-expanded=true]'))btn.setAttribute('aria-expanded','false')}
document.addEventListener('keydown',e=>{if(e.key==='Escape'){document.querySelector('.fold-nav[aria-expanded=true]')?.focus();closeMenus()}});
document.addEventListener('pointerdown',e=>{if(!e.target.closest('.folder'))closeMenus()});
function dashboard(){return '<section id="thoughtMap">'+deskTree.treeHTML()+'</section>'+shelfHtml()}
function shelfHtml(){
 const pick=['g01-ink-scroll-title','g02-double-exposure-portrait','p67-savings-logo-orbit','b01-headline-card','p64-hud-loop-ring','p66-data-morph-sketch','b07-icon-caption','p04-syllable-slam','f13-pixel-hud-lyric-mv'].map(id=>by(groups[0],id)).filter(Boolean);
 const front=new Set(pick.map(x=>x.id));const library=!FrameDesk.local?all.filter(x=>x.sample):[...pick,...items(groups[0]).filter(x=>!front.has(x.id))];
 const cards=tab===3?deskTree.candidates():tab===1?recent.map(k=>all.find(x=>x.uid===k&&isActive(x))).filter(Boolean):tab===2?items('我的收藏'):library;
 return '<div class="shelf-heading"><div class="shelf-tabs">'+[FrameDesk.local?'本地模板':'内置示例','最近查看','我的收藏','本人指定'].map((v,i)=>'<button data-tab="'+i+'" aria-pressed="'+(tab===i)+'">'+v+'</button>').join('')+'</div><span class="shelf-total">'+cards.length+' 项</span></div>'+(tab===3?'<section class="pickAlbum" aria-label="本人指定的正文素材"><div id="pickedGroups" hidden></div><p class="picksEmpty" hidden>还没有指定素材。把卡片拖到思路树，或让 AI 自动选择。</p></section>':catalog(cards));
}
function heart(x){return '<button title="切换收藏" aria-label="收藏 '+esc(x.t)+'" aria-pressed="'+fav.has(x.uid)+'" class="heart '+(fav.has(x.uid)?'on':'')+'" data-fav="'+x.i+'">'+icon('heart',17)+'</button>'}
/* 每次只启用一个本地预览。移出、翻页、失焦、打开抽屉即停止。 */
document.documentElement.classList.toggle('big',list);
const previewData=window.LOCAL_DEMOS,mediaData=previewData.media,fxSamples=previewData.fx;
const mediaPath=n=>FrameDesk.previews+'media/'+encodeURIComponent(n);
const samplePath=n=>FrameDesk.previews+'samples/'+encodeURIComponent(n);
const special=x=>x.g===groups[0]&&!x.video&&previewData.templates[x.id];
const textClean=s=>String(s||'').replace(/https?:\/\/\S+/g,'').replace(/\[([^\]]+)\]\([^)]+\)/g,'$1').replace(/[~#*_\x60]/g,'').replace(/^[\-• ]+/gm,'').replace(/\s+/g,' ').trim();
const clock=n=>Math.floor(n/60)+':'+String(Math.floor(n%60)).padStart(2,'0');
const poster=x=>x.img||(mediaData[x.uid]?.poster?mediaPath(mediaData[x.uid].poster):'');
const titleFor=x=>textClean(x.t);
const sampleLabel=x=>x.independent?'原片对照':x.sample?'内置示例':x.g==='字效'?'字效演示':special(x)?(special(x).objects?'三维控制示意':'本地替代组件'):x.video?(x.g==='Koda 灵感'&&x.origin!=='原库配方'?'原库预览':x.g==='参考片'?'参考片段':'静音预览'):x.g===groups[1]?({compare:'测试图层对比',wave:'信号波形对比',control:'参数示意'}[fxSamples[x.id]?.kind]||'参数说明'):x.img?'查看原图':'内容提要';
function paper(x,detail=false){
 if(x.memory)return memoCard(x,detail);
 const t=titleFor(x),d=textClean(x.d),code=x.g==='配套技能',ix=x.i%6;
 let f=detail?'<b>'+esc(t)+'</b><span>'+esc(d.slice(0,180)||x.s)+'</span>':'<span class="paper-head">'+icon(glyph(x.g),20)+'<small>'+esc(x.g==='制作要求'?x.s:display(x.g))+'</small></span><b>'+esc(t)+'</b><span class="paper-foot">'+esc(code?x.s:d.slice(0,58))+'</span>';
 return '<span class="paper hue'+ix+(detail?' excerpt':'')+'">'+f+'</span>'
}
function bars(data,color){
 return data.map((v,i)=>'<rect x="'+(i*3+11)+'" y="'+(88-66*v/100)+'" width="2.1" height="'+Math.max(1,132*v/100)+'" rx="1" fill="'+color+'"/>').join('')
}
function waveform(a,b=false){
 return '<svg class="wave-demo" viewBox="0 0 320 180" preserveAspectRatio="none"><path stroke="#adbdff29" d="M0 88h320M0 44h320M0 132h320"/>'+bars(b?a.source:a.result,b?'#a3b1ea':'#80f1d6')+'</svg>'
}
function controlDemo(x,fx,live){
 const v=fx.value,param=typeof v==='object'?Object.entries(v).map(([k,v])=>k+' '+v).join('  '):String(v);
 const clr=x.id.includes('color')&&/^#[0-9a-fA-F]{6}$/.test(v)?v:'#6a59df';
 const start=Object.entries(fx.default).filter(([k])=>k!=='title').map(([k,v])=>String(v)).join(' / ');
 return '<span class="control-demo'+(live?' moving':'')+'"><b>'+esc(live?start+' → '+param:param)+'</b><i style="--c:'+clr+'"></i></span>'
}
function still(x){
 if(x.userFile&&x.video)return '<video class="fdPoster" muted playsinline preload="metadata" aria-hidden="true" src="'+esc(x.video)+'#t=0.04"></video>';
 const f=fxSamples[x.id],im=poster(x);
 if(x.g===groups[1]&&f){
  if(f.kind==='compare')return '<img class="testpic" alt="" loading="lazy" src="'+samplePath(f.files.at(-1))+'">';
  if(f.kind==='control')return controlDemo(x,f,false);
  return waveform(f)
 }
 if(x.g==='字效')return '<canvas class="motion-cover" data-letter="'+x.i+'" width="960" height="540"></canvas>';
 if(im)return '<img loading="lazy" alt="" src="'+esc(im)+'">';
 return paper(x)
}
function catalog(arr){
 return '<section class="grid gallery">'+(arr.length?arr.map(x=>{
 const m=mediaData[x.uid],duration=m?.duration>0?clock(m.duration):'',ft=x.g===groups[1]?x.family:special(x)?'本地组件':x.g==='Koda 灵感'?tag(x):x.g;
 const posterLabel=x.independent?(x.independent>=71?'动作样稿':'独立实现'):needsCutReview(x)?'复查转场':x.g===groups[3]&&x.s==='仅参考片'?'仅参考片':'';
 const label=posterLabel?'<span class="corner">'+esc(posterLabel)+'</span>':'';
 const meta=x.g===groups[1]?x.origin+' · '+x.family:(x.g==='Koda 灵感'?x.origin+' · '+tag(x):x.g==='制作要求'?(x.s==='操作手册'?x.id:'条目 '+x.id)+' · '+x.d.length+' 字':x.g==='配套技能'?x.id:x.g==='参考片'?clock(x.at||0)+' 起 · '+x.s:x.s);
 const mInfo=x.memory?'<span class="info"><span class="memo-caption"><span class="mstate" data-status="'+esc(x.s)+'">'+esc(stateName(x.memory))+'</span><small>'+esc(x.memory.应用)+' · '+esc(x.memory.更新.slice(0,10))+' · v'+x.memory.版本+'</small></span>'+'<span class="mem-summary"><b>'+(x.ruleCard?'正确做法':x.memory.做法?'怎么改':'待处理')+'</b>'+esc(x.memory.做法||x.memory.问题)+'</span></span>':'';
 return '<article class="card'+(x.memory?' memory-card':'')+'" data-i="'+x.i+'"><button class="open" data-open="'+x.i+'" aria-label="'+esc(x.t)+'，'+sampleLabel(x)+'"><span class="pic">'+still(x)+label+(duration?'<time>'+duration+'</time>':'')+'<span class="peek"></span></span>'+(mInfo||'<span class="info"><strong>'+esc(x.t)+'</strong><span class="meta">'+esc(meta)+'</span></span>')+'</button>'+heart(x)+'</article>'
 }).join(''):'<section class="empty shelfEmpty">'+icon(active==='我的收藏'?'heart':'search',36)+'<h3>'+(active==='我的收藏'&&!filter?'还没有收藏':'没有匹配的条目')+'</h3><p>'+(active==='我的收藏'&&!filter?'把喜欢的素材点亮爱心，就能在这里找到它。':'试试更短的关键词，或换一组筛选条件。')+'</p><button class="ghost" data-go="Koda 灵感">浏览本地模板 '+icon('arr',15)+'</button></section>')+'</section>'
}
let hot=null,token=0,delay=0,raf=0,loop=0;
function endPreview(){
 if(closeMini)closeMini();
 ++token;clearTimeout(delay);cancelAnimationFrame(raf);clearInterval(loop);
 if(hot){
  const peek=hot.querySelector('.peek'),v=peek?.querySelector('video');
  if(v){v.onerror=null;v.onplaying=null;v.pause();v.removeAttribute('src');v.load()}
  peek?.replaceChildren();hot.classList.remove('hovering','ready');hot.removeAttribute('data-play');hot=null
 }
}
function startPreview(card,instant=false){
 if(!card||(doc.open&&!doc.contains(card))||hot===card)return;
 endPreview();hot=card;const job=token;
 delay=setTimeout(()=>{
  if(job!==token||!card.isConnected||(doc.open&&!doc.contains(card)))return;
  const x=all[+card.dataset.i],peek=card.querySelector('.peek'),m=mediaData[x.uid],f=fxSamples[x.id];
  const valid=()=>token===job&&hot===card&&card.isConnected;
  const ready=kind=>{if(valid()){card.classList.add('ready');card.dataset.play=kind}};
  const reel=!!card.closest('.strip');
  const badge=label=>reel?'':'<span class="live-label">'+esc(label||sampleLabel(x))+'</span>';
  const fallback=()=>{if(!valid())return;
   if(m?.stills?.length){let i=0;peek.innerHTML='<img src="'+mediaPath(m.stills[0])+'" alt="">'+badge('原片分帧');loop=setInterval(()=>{if(valid())peek.firstChild.src=mediaPath(m.stills[++i%m.stills.length])},500);ready('stills')}
   else if(reel){peek.replaceChildren();card.classList.remove('ready')}
   else{peek.innerHTML=paper(x,true);ready('text')}
  };
  card.classList.add('hovering');
  if(card.classList.contains('old-card')){
    showMini(card,x);ready('pair');return
  }
  try{
   if(x.video){
    const v=document.createElement('video');v.muted=true;v.defaultMuted=true;v.playsInline=true;v.disablePictureInPicture=true;v.preload='auto';v.setAttribute('aria-hidden','true');
    let retries=0;
    const recover=()=>{
      if(!valid()||!v.isConnected)return;
      if(!retries++){setTimeout(()=>{if(valid()&&v.isConnected)v.load()},240);return}
      v.onerror=null;v.pause();fallback()
    };
    v.onerror=recover;
    v.onloadedmetadata=()=>{if(!valid())return;const t=Number(x.at)||0;
      if(t>0&&t<v.duration)v.currentTime=t;
      v.play().catch(e=>{if(e.name!=='AbortError')recover()})};
    v.onplaying=()=>ready('video');
    v.ontimeupdate=()=>{if(!valid()||v.seeking)return;const t=Number(x.at)||0;if(v.currentTime>=Math.min(t+8,v.duration-.055)||v.ended)v.currentTime=t<v.duration?t:0};
    v.onended=()=>{if(valid()){v.currentTime=+x.at||0;v.play().catch(()=>{})}};
    peek.innerHTML=badge();peek.prepend(v);v.src=x.video;return
   }
   if(x.g==='字效'||special(x)){
    const cc=document.createElement('canvas');cc.width=960;cc.height=540;peek.innerHTML=badge();peek.prepend(cc);
    const item=special(x),engine=item?window.cardTemplate(item,cc):null;
    let begin=performance.now(),last=0;
    const play=now=>{if(!valid())return;
      if(now-last>=32){
       try{let t=(now-begin)/1000;
        if(engine)engine.frame((t+.26)%item.defaults.duration);
        else window.drawLetterMotion(cc,+x.id,(t/2.7+.09)%1,{标题:x.t,重点:'动效',词组:['观察','选择','验证']});
        last=now;ready(engine?'component':'type')
       }catch(e){fallback();return}
      }
      raf=requestAnimationFrame(play)
    };raf=requestAnimationFrame(play);return
   }
   if(x.g===groups[1]&&f){
    if(f.kind==='control')peek.innerHTML=controlDemo(x,f,true)+badge();
    else{
     const wave=f.kind==='wave',files=f.files;
     const sides=wave?[waveform(f,true),waveform(f)]:[files[0],files.at(-1)].map(t=>'<img class="testpic" alt="" src="'+samplePath(t)+'">');
     peek.innerHTML='<span class="side">'+sides[1]+'</span><span class="side reveal">'+sides[0]+'</span><i class="compare-line"></i>'+badge(wave?'输入 / 输出波形':'原图 / 效果');
     if(!wave&&files.length===3){let k=2;loop=setInterval(()=>{if(valid()){k=k===2?1:2;peek.querySelector('.side img').src=samplePath(files[k])}},1250)}
    }
    ready(f.kind);return
   }
   if(x.img){peek.innerHTML='<img class="still-full" src="'+esc(x.img)+'" alt="">'+badge();ready('image');return}
   fallback()
  }catch(e){console.warn('预览',x.id,e.message);fallback()}
 },instant?0:130)
}
function fitCards(g){
 if(!g||!g.isConnected)return;
 const cards=[...g.querySelectorAll(':scope > article')],n=cards.length;
 if(!n)return;
 const width=g.clientWidth,gap=parseFloat(getComputedStyle(g).columnGap)||0;
 const maxCols=g.classList.contains('negatives')?Math.max(1,Math.floor(width/(list?840:525))):document.documentElement.classList.contains('big')?Math.max(1,Math.floor((width+gap)/482)):Math.max(1,Math.floor((width+gap)/(g.closest(".binWorkspace")?305:340)));
 let cols=Math.min(n,maxCols);
 // 素材墙只改父级网格。末行按旧版分配，避免剩一张孤卡。
 if(g.closest('.binWall')&&g.firstElementChild?.hasAttribute('data-source')&&cards.every(c=>c.hasAttribute('data-source'))&&gap===0&&cols<=16){
  const unit=innerWidth<=740?65:70;
  const sig=[width,cols,n,unit,cols===1||cols===2?innerWidth:0].join(':');
  if(g.__fitted===sig&&g.__lead===g.firstElementChild)return;
  g.__fitted=sig;g.__lead=g.firstElementChild;
  const h=k=>{const line=width/k*9/16;
   return (k===1?Math.min(line,Math.max(210,Math.min(innerWidth*.32,470))):line)+unit+'px'};
  const gcd=(a,b)=>b?gcd(b,a%b):a;
  let full=Math.floor(n/cols),tail=n%cols,extra=[];
  if(tail===1&&cols>=3){full--;extra=[cols-1,2]}
  else if(tail)extra=[tail];
  const tracks=extra.reduce((p,k)=>p/gcd(p,k)*k,cols);
  if(tracks<=960){
   const rule=String(tracks/cols);
   g.dataset.units=rule;
   g.style.gridTemplateColumns='repeat('+tracks+',minmax(0,1fr))';
   g.style.gridTemplateRows=(full?'repeat('+full+','+h(cols)+') ':'')+extra.map(h).join(' ');
   g.classList.toggle('soloGrid',cols===1);
   const offsets=new Map();let first=full*cols;
   for(const k of extra)for(let j=0;j<k;j++)offsets.set(cards[first++],k);
   for(const tile of (g.__tail||[]))if(!offsets.has(tile)){
    tile.style.removeProperty('grid-column');tile.classList.remove('single')
   }
   for(const [tile,k] of offsets){tile.style.gridColumn='span '+tracks/k;tile.classList.toggle('single',k===1)}
   g.__tail=Array.from(offsets.keys());
   return
  }
 }


 if(g.closest('.binWall')){
  if(g.__fitted===width+':'+cols+':'+n)return;
  g.__fitted=width+':'+cols+':'+n;
  const pitch=width/cols*9/16;
  const height=(cols===1?Math.min(pitch,Math.max(210,Math.min(innerWidth*.32,470))):pitch)+(innerWidth<=740?61:69);
  g.style.setProperty('--tile-h',height+'px')
 }
 const plan=[];
 for(let left=n;left>0;){
   let k=Math.min(cols,left);
   if((left===cols+1)&&cols>=3)k=cols-1;
   plan.push(k);left-=k
 }
 let start=0;
 for(const k of plan){
   const basis='calc((100% - '+(gap*(k-1))+'px) / '+k+')';
   for(let i=0;i<k;i++){
    const card=cards[start++];
    if(card.style.getPropertyValue('--entry-width')!==basis)card.style.setProperty('--entry-width',basis);
    card.classList.toggle('single',k===1)
   }
 }
}
let layoutFrame=0;
const gutterWatch=new ResizeObserver(entries=>{
 if(!entries.some(e=>e.target===lastWall)||layoutFrame)return;
 layoutFrame=requestAnimationFrame(()=>{
  layoutFrame=0;
  if(lastWall?.isConnected)fitCards(lastWall)
 })
});
let lastWall;
function attachGrid(){
 const g=pageRoot.querySelector('.grid.gallery');
 if(lastWall!==g){if(lastWall)gutterWatch.unobserve(lastWall);lastWall=g;if(g)gutterWatch.observe(g)}
 if(g)fitCards(g)
}

function setupPreviews(){
 attachGrid();
 for(const canvas of document.querySelectorAll('[data-letter]')){
  const x=all[+canvas.dataset.letter];
  try{window.drawLetterMotion(canvas,+x.id,.48,{标题:x.t,重点:'动效',词组:['观察','选择','验证']})}catch{canvas.outerHTML=paper(x)}
 }
}
const pageRoot=$('#page');
new MutationObserver(()=>{if(hot&&!hot.isConnected)endPreview();setupPreviews()}).observe(pageRoot,{childList:true});
pageRoot.addEventListener('pointerover',e=>{if(workShelf.busy()||e.pointerType==='touch'||e.target.closest('.grabbing,.coasting'))return;const c=e.target.closest('article.card');if(c&&!c.contains(e.relatedTarget))startPreview(c)});
pageRoot.addEventListener('pointerout',e=>{const c=e.target.closest('article.card');if(c&&!c.contains(e.relatedTarget)&&hot===c)endPreview()});
let restoringFocus=false;
pageRoot.addEventListener('focusin',e=>{if(!workShelf.busy()&&!restoringFocus&&e.target.matches('.open:focus-visible'))startPreview(e.target.closest('article.card'),true)});
pageRoot.addEventListener('focusout',e=>{if(hot&&hot.contains(e.target)&&!hot.contains(e.relatedTarget))endPreview()});
window.addEventListener('blur',endPreview);document.addEventListener('visibilitychange',()=>{if(document.hidden)endPreview()});
document.addEventListener('keydown',e=>{if(e.key==='Escape')endPreview()});

const cat=x=>query||active==='我的收藏'?x.g:x.cat||x.s;
function render(){
 pinBoard.close();workShelf.clear();
 renderPage();
 workShelf.mount()
}
function renderPage(){
 endPreview();filmDesk.clear();deskTree.detach();
 nav();
 const page=$('#page');if(active===banGroup&&!query)return rejectPage(page);if(active===memoGroup&&!query)return memoryPage(page);if(active===home&&!query){page.innerHTML=dashboard();deskTree.bind();filmDesk.spin();return}
 let base=query?all.filter(x=>isActive(x)&&query.toLowerCase().split(/\s+/).every(w=>x.txt.includes(w))):active==='制作要求'&&ruleView?ruleCards():items(active);
 let cats=[...new Set(base.map(cat))],orig=[...new Set(base.map(x=>x.origin).filter(Boolean))];
 let a=base.filter(x=>(!cutOnly||needsCutReview(x))&&(!family||x.family===family)&&(!filter||cat(x)===filter)&&(!org||x.origin===org));
 if(query)a.sort((x,y)=>Number(y.t.toLowerCase().includes(query.toLowerCase())||y.id===query)-Number(x.t.toLowerCase().includes(query.toLowerCase())||x.id===query));
 const showCounts=!query&&[groups[2],groups[3]].includes(active);
 const chip=v=>'<button class="'+(filter===v?'active':'')+'" data-filter="'+esc(v)+'">'+esc(categories[v]||display(v)||'全部')+(showCounts?' '+base.filter(x=>!v||cat(x)===v).length:'')+'</button>';
 const opts=(a,id,s,def)=>'<select id="'+id+'" aria-label="'+def+'"><option value="">'+def+'</option>'+a.map(v=>'<option value="'+esc(v)+'" '+(s===v?'selected':'')+'>'+esc(categories[v]||v)+'</option>').join('')+'</select>';
 const brief={'Koda 灵感':'「复查转场」按说明中的硬切或跳切字样筛选，仍需看片确认。','效果与转场':'按用途选用，来源分原库导出与本地独立实现。','制作要求':'从画幅确认、视觉锚点到交付验收，按条查看当前规则。','参考片':FrameDesk.owner?'按时码回看动作与剪点。':'47 份拆解笔记，含动作、转场、声音和讲解。原片另备。','E 盘源码':'273 份原包、7 个独立组件和 2 个动作样稿。悬停看原片，点开看组件。','教学片':FrameDesk.owner?'点开后选择时间段，回看七条课程和 MotionFace 补充课。':'7 节方法课与 MotionFace 补充课，保留时码和笔记。','MotionFace':'47 个原工程入口和 63 个独立组件。悬停看原片，点开可对照。'};
 page.innerHTML='<div class="hrow"><div><h1>'+(query?'搜索结果':active==='制作要求'&&ruleView?'制作要求 · 规则速查':display(active))+'</h1><p class="lead">共 '+a.length+' 项　'+(query?'全库匹配 “'+esc(query)+'”':active==='制作要求'&&ruleView?'按适用范围查找制作标准和执行方法。':active==='我的素材'?'原文件保留在原位置。可拖入“实录与素材”指定给正文。':(!FrameDesk.local&&groups.includes(active)?'内置示例，悬停预览或拖到思路树。':brief[active]||''))+'</p></div>'+(active==='制作要求'&&!query&&ruleCards().length?'<button class="primary" data-rule="'+(ruleView?'0':'1')+'">'+(ruleView?'返回全部制作要求':'规则速查 · '+ruleCards().length)+'</button>':'')+'<div class="seg density">'+['grid','columns'].map((k,i)=>'<button title="'+['标准卡片','大卡片'][i]+'" class="'+(!!i===list?'active':'')+'" data-view="'+i+'">'+icon(k,16)+['标准卡片','大卡片'][i]+'</button>').join('')+'</div></div><div class="bar"><div class="filters">'+(cats.length>10?opts(cats,'kind',filter,'全部分类'):chip('')+cats.map(chip).join(''))+'</div>'+'<div class="filters">'+(active===groups[1]?opts([...new Set(base.filter(x=>!filter||x.cat===filter).map(x=>x.family))],'family',family,'按用途筛选'):'')+(FrameDesk.local&&active===groups[0]?'<button data-reviewcut aria-pressed="'+cutOnly+'" class="cut-filter '+(cutOnly?'active':'')+'" title="说明提到硬切或跳切，需回看实际画面">复查转场 '+base.filter(x=>needsCutReview(x)&&(!filter||cat(x)===filter)&&(!org||x.origin===org)).length+'</button>':'')+(orig.length>1&&!query?opts(orig,'origin',org,'全部来源'):'')+'</div>'+'</div>'+catalog(a,list);
}
function body(x){
 const text=esc(x.d).replace(/\*\*(.+?)\*\*/g,'<b>$1</b>').replace(/^#{1,4} (.+)$/gm,'<h3>$1</h3>');
 if(x.g==='教学片')return text.replace(/^([\d.]+) – ([\d.]+) 秒/gm,'<button data-at="$1">$1 – $2 秒</button>');
 if(x.g==='参考片')return '<button data-at="'+(Number(x.at)||0)+'">回到参考动作</button><br>'+text;
 return text
}
function details(i){
 quitWide();
 endPreview();
 const x=all[i];if(!x)return;shown=x;recent=[x.uid,...recent.filter(k=>k!==x.uid)];save('studio.history',recent);
 $('#dhead').innerHTML='<div class="dtitle"><button class="link" data-go="'+x.g+'">'+icon(glyph(x.g))+display(x.g)+'</button><div class="hrow"><button data-fav="'+i+'" class="square '+(fav.has(x.uid)?'on':'')+'" aria-label="切换收藏">'+icon('heart')+'</button><button class="square" id="close" aria-label="关闭详情">'+icon('close',22)+'</button></div></div>';
 if(x.memory){
  $('#inside').innerHTML='<h2>'+esc(x.t)+'</h2>'+memoryDetails(x);
  if(!doc.open){opener=document.activeElement;doc.showModal()}doc.scrollTop=0;return
 }
 const src=x.video?'<video controls playsinline preload="metadata" '+(x.img?'poster="'+esc(x.img)+'"':'')+' src="'+esc(x.video)+'"></video>':x.img?'<img class="preview" alt="本地参考图" src="'+esc(x.img)+'">':(x.g===groups[1]||x.g==='字效'||special(x))?'<div class="gallery inlinePreview"><article class="card" data-i="'+x.i+'"><span class="pic">'+still(x)+'<span class="peek"></span></span></article></div>':'';
 const hints=resourceHints(x),note=hints.length?'<div class="resource-notes">'+hints.map(v=>'<p>'+esc(v)+'</p>').join('')+'</div>':'';
 let cmd=x.cmd||'';
 if(cmd&&(x.g==='Koda 灵感'||x.g==='效果与转场'))cmd=cmd.replace(/ --params$/,'') +(window.__fdInit.platform==='darwin'?' --out "./':' --out ".\\')+x.id.replace(/[^\w.-]/g,'-')+'"';
 $('#inside').innerHTML='<h2>'+esc(x.t)+'</h2><p class="lead">'+esc(x.s)+'　'+esc(x.id)+'</p>'+(x.independent?reelPreviewHTML(src):src)+note+deskTree.pinControl(x)+'<div class="actions">'+(x.takeable?'<button class="primary" data-fd="take">'+icon('copy',16)+'取用副本</button>':'')+(cmd?'<button id="copy" class="ghost">'+icon('copy',16)+'复制命令</button>':'')+x.links.filter(([,u])=>/^(file:|https:\/\/)/.test(u)).map(([s,u])=>'<a target="_blank" rel="noopener noreferrer" class="ghost" href="'+esc(u)+'">'+esc(s)+icon('send',14)+'</a>').join('')+'</div>'+(cmd?'<code>'+esc(cmd)+'</code>':'')+'<div class="body">'+body(x)+'</div>';
 if(!doc.open){opener=document.activeElement;doc.showModal()}doc.scrollTop=0;
 filmDesk.lift(i);
 if(x.independent)mountReelPreview(x);
 const demo=$('#inside .inlinePreview .card');if(demo)startPreview(demo,true);
 const v=$('#inside video');if(v)v.onloadedmetadata=()=>{if(+x.at>0)v.currentTime=+x.at};
}
const address=g=>g===home?'':g===memoGroup?'#memory':g===banGroup?'#bans':'#section-'+names.indexOf(g);
function go(g,mode=false,back=false){
 if(!names.includes(g))g=home;
 deskTree.reset();ruleView=mode;cutOnly=false;
 const hash=mode?'#rule-bans':address(g);
 if(!back&&location.hash!==hash)history.pushState(null,'',location.href.split('#')[0]+hash);
 if(doc.open)doc.close();$('aside').classList.remove('show');banQuery=banFilter=memoryQuery=memoryStatus='';active=prev=g;family=filter=org=query=$('#q').value='';render();window.scrollTo(0,0)
}
$('#date').textContent='索引日期　'+STUDIO.updated;$('#search span').innerHTML=icon('search');$('#menu').innerHTML=icon('home',18);
$('#keyHelp').innerHTML='<svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.6" fill="none"><rect x="2" y="5" width="20" height="14" rx="3"/><path d="M5 9h2m2 0h2m2 0h2m2 0h2M5 12h2m2 0h2m2 0h2m2 0h2M8 15h8"/></svg>';
$('#q').oninput=e=>{query=e.target.value.trim();if(query&&active===home)deskTree.reset();active=query?'检索':prev;cutOnly=false;family=filter=org='';render();window.scrollTo(0,0)};
document.onchange=e=>{if(e.target.id==='family')family=e.target.value;else if(e.target.id==='kind')filter=e.target.value;else if(e.target.id==='origin')org=e.target.value;else return;render()};
document.onclick=async e=>{
 const b=e.target.closest('button');if(!b){if(e.target===doc){const box=doc.getBoundingClientRect();if(e.clientX<box.left||e.clientX>box.right||e.clientY<box.top||e.clientY>box.bottom)doc.close()}if(!e.target.closest('aside'))$('aside').classList.remove('show');return}
 const d=b.dataset;
 if(deskTree.click(d,b))return;
 if(b.id==='treeSubmit')return;
 if(b.id==='keyHelp'){quitWide();endPreview();opener=b;$('#dhead').innerHTML='<div class="dtitle"><b>工作台快捷键</b><button class="square" id="close" aria-label="关闭">'+icon('close')+'</button></div>';$('#inside').innerHTML='<div class="help-list"><p><kbd>Ctrl K</kbd>　或　<kbd>/</kbd>　搜索全库</p><p><kbd>Tab</kbd>　切换焦点，聚焦卡片时预览</p><p><kbd>Enter</kbd>　打开当前条目</p><p><kbd>Esc</kbd>　关闭详情或退出搜索</p><p><kbd>Alt ←</kbd>　返回上一栏目</p><p>思路树可拖动平移，按住 Ctrl 滚轮缩放，双击空白复位，按 Esc 退出大图。分支旁数字表示已关联的素材数。</p><p>点分支高亮路径，点画布下沿的「分支记录」可就地展开笔记，按 Esc 收起。点击中央片盘恢复整图。选题由 Codex 根据本期内容命名，待定选题可直接选材。拖动选材卡片到另一张卡片前后即可排序，拖到其他分支即可移动。拖动时，靠近「移到分支」可展开分支列表。也可用卡片下方的箭头，操作后可撤销。请从桌面快捷方式进入，显示「已存本地」后，Codex 就能按分支、顺序和笔记读取本期选材。</p><p>四库素材可直接拖到右侧思路树的分支上。在收藏、搜索和首页模板中也能拖。点卡片左上角的六点按钮，点亮起的分支即可指定给正文。重复添加会自动去重。选中后可在工作台取消关联。</p><p>每次重新打开或刷新工作台，胶片带会从四库随机抽取一批素材。悬停可看预览，按方向键或左右拖动可切换。把素材向上拖到亮起的分支，可指定给五秒后的正文。松开前按 Esc 可取消。</p><p>片盘与胶片带　<a href="'+FrameDesk.assets+'vendor/three-0.160.1/LICENSE" class="link" target="_blank" rel="noopener">Three.js · MIT</a>　<a href="'+FrameDesk.assets+'vendor/codrops-3dcarousel/LICENSE" class="link" target="_blank" rel="noopener">Codrops 3DCarousel · MIT</a></p><p>导图组件 <a href="'+FrameDesk.assets+'vendor/jsmind-0.9.1/LICENSE" class="link" target="_blank" rel="noopener">jsMind 0.9.1 · BSD-3-Clause</a></p></div><p>本地索引已加载　'+esc(STUDIO.updated)+'</p><p>笔记保存在本机。导入个人文件时只记录原件位置。</p>';doc.showModal();return}
 if('return' in d)return openReturn(all[+d.return],d.revision==null?null:+d.revision);
 if(b.id==='banHelp')return openReturn(null);
 if('ban' in d){banFilter=d.ban;render();return}
 if('rule' in d)return go('制作要求',d.rule==='1');
 if('ms' in d){memoryStatus=d.ms;filter='';render();return}
 if(b.id==='howmemo'){howMemory();return}
 if(b.id==='memcopy'){const m=shown.memory;const contents=[m.编号+' '+m.标题,...fieldNames.filter(k=>m[k]).map(k=>k+'　'+m[k])].join('\n');
 try{await navigator.clipboard.writeText(contents);b.textContent='已复制'}catch{const r=new Range();r.selectNodeContents($('#inside'));getSelection().removeAllRanges();getSelection().addRange(r);b.textContent='已选中，请按 Ctrl+C'}return}
 if(b.id==='menu'){if(innerWidth<=1000)$('aside').classList.toggle('show');else document.documentElement.classList.toggle('rail-off');return}
 if(b.id==='close')return doc.close();
 if(b.id==='copy'){try{await navigator.clipboard.writeText($('code').textContent);b.textContent='已复制'}catch{const r=new Range();r.selectNodeContents($('code'));getSelection().removeAllRanges();getSelection().addRange(r);b.textContent='已选中，请按 Ctrl+C'}return}
 if('go'in d)return go(d.go);
 if('reviewcut'in d){cutOnly=!cutOnly;render();return}
 if('open'in d)return details(+d.open);
 if('at'in d){const v=$('#inside video');if(v){v.currentTime=+d.at;v.scrollIntoView({block:'center'});v.play().catch(()=>{})}return}
 if('fav'in d){let k=all[+d.fav].uid;if(fav.has(k))fav.delete(k);else fav.add(k);save('studio.favs',[...fav]);if(doc.open){b.classList.toggle('on',fav.has(k));b.setAttribute('aria-pressed',String(fav.has(k)));nav()}
 else if(active!=='我的收藏'&&!(active===home&&tab===2)){
    b.classList.toggle('on',fav.has(k));b.setAttribute('aria-pressed',String(fav.has(k)));nav();return
 }}
 else if('filter'in d){family='';filter=d.filter}
 else if('tab'in d){
  if(tab===+d.tab)return;
  const y=bTabY(),heading=document.querySelector('.shelf-heading');
  if(!heading)return;
  endPreview();tab=+d.tab;
  let after=heading.nextElementSibling;
  if(after?.matches('.grid.gallery,.pickAlbum'))after.remove();
  heading.insertAdjacentHTML('afterend',shelfHtml());heading.remove();
  pinBoard.paintPins();workShelf.mount();setupPreviews();
  const current=document.querySelector('.shelf-tabs [data-tab="'+tab+'"]');
  if(current){
   window.scrollBy({top:bTabY()-y,behavior:'instant'});
   current.focus({preventScroll:true});
  }
  function bTabY(){return document.querySelector('.shelf-heading')?.getBoundingClientRect().top||0}
  return
 }
 else if('view'in d){list=!!Number(d.view);document.documentElement.classList.toggle('big',list);save('studio.large',list?['yes']:[])}

 else return;
 render()
};
doc.onclose=()=>{endPreview();quitWide();$('#inside').innerHTML='';restoringFocus=true;opener?.focus({preventScroll:true});restoringFocus=false;if(active===home&&tab===3){pinBoard.refresh()}else if(active===home&&tab||active==='我的收藏')render();else{workShelf.sync();for(const h of document.querySelectorAll('#page [data-fav]')){let on=fav.has(all[+h.dataset.fav].uid);h.classList.toggle('on',on);h.setAttribute('aria-pressed',String(on))}}};
document.addEventListener('keydown',e=>{
 if(doc.open||document.querySelector('dialog[open]')||e.isComposing||e.defaultPrevented)return;
 const writing=e.target.matches('input,textarea,select,[contenteditable=true]');
 if(e.key==='Escape'){
  if(e.target.id==='q')e.target.blur();
  // 搜索时画布可能已经被卸载。先退出检索，避免浏览器只清掉输入框而结果仍留在页面上。
  if(query){e.preventDefault();go(prev,ruleView);return}
  if(deskTree.cancel())return;
  $('aside').classList.remove('show');return
 }
 if((e.key==='/'&&!writing)||(e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){
  e.preventDefault();
  if(document.querySelector('.work-map.whole')){
   if(pinBoard.visible())pinBoard.close();
   deskTree.cancel()
  }
  $('#q').select()
 }
});
document.addEventListener('error',e=>{if(e.target.tagName==='IMG'&&e.target.closest('.strip')){e.target.remove();return}if(e.target.tagName==='IMG')e.target.replaceWith(document.createTextNode('本地预览待核'))},true);
function readRoute(){
 const k=location.hash;
 if(k==='#memory')go(memoGroup,false,true);
 else if(k==='#bans')go(banGroup,false,true);
 else if(k==='#rule-bans')go('制作要求',true,true);
 else if(/^#section-\d+$/.test(k))go(names[+k.slice(9)],false,true);
 else go(home,false,true)
}
window.addEventListener('hashchange',readRoute);readRoute();

// 可编辑组件在本地运行，原片始终留在对照页。
function mountReelPreview(x){
 const wrap=document.querySelector('#kitView');
 const cfg=window.ReelKits[x.g+'|'+x.id].c;
 const stage=wrap.querySelector('canvas'),v=wrap.querySelector('video'),original=wrap.querySelector('.kitOriginal'),bar=wrap.querySelector('input'),timer=wrap.querySelector('.kitClock'),switcher=wrap.querySelector('.kitSwitch'),play=wrap.querySelector('.kitPlay'),pane=wrap.querySelector('.kitPane');
 const k=Math.min(1,948/Math.max(cfg.width,cfg.height));
 stage.width=Math.round(cfg.width*k);stage.height=Math.round(cfg.height*k);
 let preview=true,on=true,start=performance.now(),q=0,raf=0,disposed=false;
 function paint(){
  ReelDraw(stage,q,cfg);
  bar.value=String(q*1000);
  timer.textContent=(q*cfg.seconds).toFixed(1)+' / '+cfg.seconds.toFixed(1)+' s'
 }
 function tick(t){
  raf=0;
  if(disposed||!wrap.isConnected||!doc.open){dispose();return}
  if(!preview||!on)return;
  if(t-start>32){q=(q+Math.min(160,t-start)/1000/cfg.seconds)%1;paint();start=t}
  raf=requestAnimationFrame(tick)
 }
 function resume(){
  if(raf)cancelAnimationFrame(raf);
  start=performance.now();
  play.textContent=on?'暂停预览':'继续预览';
  if(on&&preview&&!disposed)raf=requestAnimationFrame(tick)
 }
 function dispose(){
  disposed=true;
  if(raf)cancelAnimationFrame(raf);
  v?.pause();doc.removeEventListener('close',dispose);
  observer.disconnect()
 }
 const observer=new MutationObserver(()=>{if(!wrap.isConnected)dispose()});
 observer.observe(document.getElementById('inside'),{childList:true});
 doc.addEventListener('close',dispose);
 switcher.onclick=()=>{preview=!preview;pane.hidden=!preview;original.hidden=preview;
  if(preview)v?.pause();
  switcher.textContent=preview?'原片对照':'返回组件';
  wrap.querySelector('.kitCaption').textContent=preview?'独立组件 · 实时运行':'原片 · 仅作对照';
  resume()
 };
 play.onclick=()=>{on=!on;resume()};
 bar.oninput=()=>{q=Number(bar.value)/1000;on=false;paint();resume()};
 wrap.querySelector('.kitDesc').textContent=cfg.note+'。'+cfg.info;
 paint();resume()
}
function reelPreviewHTML(src){
 return '<section id="kitView"><div class="kitTop"><strong class="kitCaption">独立组件 · 实时运行</strong><button class="ghost kitSwitch">原片对照</button></div><div class="kitPane"><canvas></canvas><div class="kitTime"><button class="ghost kitPlay">暂停预览</button><input type="range" min="0" max="1000" value="0" aria-label="查看组件进度"><span class="kitClock"></span></div></div><div class="kitOriginal" hidden>'+src+'</div><p class="kitDesc"></p></section>'
}
