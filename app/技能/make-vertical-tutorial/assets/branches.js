'use strict';
/* 只操作当前工作台的索引，不读取外部拖入的文件或链接。 */
const workShelf=(()=>{
 let drag=null,picking=null,cancelClick=null,hideTimer=0,edgeFrame=0,minimized=matchMedia('(max-width:899px)').matches,autoFold=minimized,returnTarget=null;
 const seq=n=>String(n).padStart(2,'0');
 const kit={'我的素材':['个人选材','我的素材','bank'],
  '制作要求':['制作手册','执行标准','rules'],
  '长期记忆':['制作手册','改法与经验','memory'],
  '禁止做':['制作手册','退回稿对照','reject'],
  '参考片':['学习参考','参考片库','reference'],
  '教学片':['学习参考','制作方法','reference'],
  '字效':['学习参考','字体与排版','letters'],
  '原件与工具':['工具与技能','本地原件','tools'],
  '配套技能':['工具与技能','工作流','tools'],
  '我的收藏':['我的空间','收藏夹','saved'],
  '检索':['我的空间','全库检索','query']
 };
 function material(x){return deskTree.libraryMaterial(x)}
 function edgeIcon(){return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" width="21" height="21" aria-hidden="true"><path d="M6 6v9q0 3 3 3h6M6 10h5q3 0 3-3V6"/><circle cx="6" cy="4" r="2.1"/><circle cx="14" cy="4" r="2.1"/><circle cx="18" cy="18" r="2.5"/></svg>'}
 function signature(){
  const idx=groups.indexOf(active),data=kit[active]||['四库资源','素材库','bank'];
  const bar=document.createElement('div');bar.className='folio';
  const count=document.querySelectorAll('#page .gallery>article').length;
  const label=idx>=0?(FrameDesk.local?'四库资源':'图形示例'):data[0],k=idx>=0?groups:label==='学习参考'?['参考片','教学片','字效']:label==='制作手册'?(FrameDesk.local?['制作要求','长期记忆','禁止做']:['制作要求']):label==='工具与技能'?['原件与工具','配套技能']:[];
  bar.innerHTML='<div class="folioLabel"><i></i>'+label+'</div>'+
  '<div class="folioTabs">'+k.map((g,i)=>'<button data-go="'+g+'" '+(active===g?'aria-current="page"':'')+'><em>'+seq(i+1)+'</em>'+esc(display(g))+'</button>').join('')+'</div>'+
  '<div class="capacity"><span aria-hidden="true"></span><b>'+String(count).padStart(3,'0')+'</b> '+(active==='禁止做'?'组':active==='长期记忆'?'条':'项')+'</div>';
  return bar
 }
 function receipt(view){
  const leaf=view.nodes.flatMap(g=>g.children).find(n=>n.key===view.selected);
  const uid=leaf?.pins.at(-1),card=uid&&deskTree.pinItem(uid);
  if(!card||view.locked||!ReelDrop.valid(card,view.selected))return '';
  const thumb=card.img?'<img alt="" draggable="false" src="'+esc(card.img)+'">':icon(glyph(card.g),15);
  return '<button type="button" class="binReceipt" data-bin-notes title="'+esc(leaf.label+' · '+card.t)+'" aria-label="查看'+esc(leaf.label)+'的选材，末项为'+esc(card.t)+'">'+thumb+'<span>'+esc(card.t)+'</span>'+icon('next',13)+'</button>'
 }


 function railMarkup(view,overlay){
  return '<div class="binTop">'+edgeIcon()+'<h2>制作思路树</h2>'+
   '<button class="foldBin" data-collapse title="收起思路树" aria-label="收起思路树">'+icon('next',17)+'</button></div>'+
   '<div class="binProject"><select aria-label="素材关联的选题" id="targetBook" '+(picking?'disabled':'')+'>'+view.books.map(([id,name])=>'<option value="'+esc(id)+'" '+(id===view.id?'selected':'')+'>'+esc(name)+'</option>').join('')+'</select></div>'+
   '<div class="binHint">'+receipt(view)+'<span class="binTip">'+(view.locked?'已归档 · 仅供查看':picking?'点选一个分支，按 Esc 取消':'拖入亮起的分支，指定正文素材')+'</span></div>'+
   '<div class="branches">'+view.nodes.map(g=>'<div class="branchCluster"><div class="branchStem"><em>'+seq(g.step+1)+'</em><strong>'+esc(g.title)+'</strong></div><div class="destinations">'+
    g.children.map(n=>'<button class="targetLeaf" type="button" data-node="'+esc(n.key)+'" data-phase="'+g.step+'" aria-pressed="'+(n.key===view.selected)+'" title="'+esc(n.label)+' · '+n.pins.length+' 项关联"><span>'+esc(n.label)+'</span><small>'+(n.pins.length||'')+'</small></button>').join('')+
    '</div></div>').join('')+'</div>'+
   '<div class="binBottom"><button data-bin-notes title="查看当前分支笔记与素材">分支选材</button><button data-to-tree>画布 '+icon('arr',13)+'</button><button data-candidates>本人指定 <b>'+deskTree.approvedCount()+'</b></button></div>'
 }
 function buildRail(overlay=false,side=''){
  const root=document.createElement('section'),v=deskTree.branchView();
  root.className='branchBin'+(overlay?' floating '+side:'');
  root.setAttribute('aria-label','思路树分支与素材关联');root.dataset.book=v.id;
  root.innerHTML=railMarkup(v,overlay);root.querySelector('select').title=v.status;return root
 }
 function sync(){
  const box=document.querySelector('.branchBin'),d=deskTree.branchView();
  const chosen=new Set(),any=new Set();
  for(const g of d.nodes)for(const n of g.children)for(const uid of n.pins){any.add(uid);if(n.key===d.selected)chosen.add(uid)}
  if(box&&!drag){
   const pos=box.querySelector('.branches').scrollTop;
   const focused=box.contains(document.activeElement)?document.activeElement.dataset.node:null;
   box.dataset.book=d.id;box.innerHTML=railMarkup(d,box.classList.contains('floating'));
   box.querySelector('.branches').scrollTop=pos;box.querySelector('select').title=d.status;
   if(focused)Array.from(box.querySelectorAll('.targetLeaf')).find(b=>b.dataset.node===focused)?.focus({preventScroll:true})
  }
  for(const tile of document.querySelectorAll('#page .gallery [data-source]')){
   const x=all[tile.dataset.i];
   tile.classList.toggle('inBook',any.has(x.uid));tile.classList.toggle('inLeaf',chosen.has(x.uid));
   const btn=tile.querySelector('.grabTab');
   if(btn)btn.title=(chosen.has(x.uid)?'当前分支已指定':any.has(x.uid)?'本期已指定':'拖动整张素材卡片')+' · 点击选择分支'
  }
 }
 // 侧栏独立于拖动生命周期。重绘同一页时保留位置，跨库不留重复的目标。
 let lastPage='',railTop=0,homeOpen=false,edge='',peek=false;
 let flights=[],outgoing=null,firstCard=null;
 const narrow=matchMedia('(max-width:899px)');
 const reduce=matchMedia('(prefers-reduced-motion: reduce)');
 const pane=()=>document.querySelector('.binWorkspace,.railPocket');
 function grip(){
  const b=document.createElement('button');
  b.type='button';b.className='restoreBin';b.innerHTML=edgeIcon()+'思路树';
  b.setAttribute('aria-label','展开思路树');b.setAttribute('data-restore','');return b
 }
 function homePane(){
  let tray=document.querySelector('.railPocket');
  if(!tray){
   tray=document.createElement('div');tray.className='railPocket compactRail';
   tray.append(grip());document.body.append(tray)
  }
  return tray
 }
 function rememberRail(){
  const list=pane()?.querySelector('.branches');
  if(list)railTop=list.scrollTop
 }
 function attach(place,overlay){
  const rail=buildRail(overlay,edge);
  place.classList.toggle('onLeft',edge==='left');
  place.classList.add('hasRail');place.append(rail);
  rail.querySelector('.branches').scrollTop=railTop;
  return rail
 }
 function settle(){
  const grip=pane()?.querySelector('.restoreBin.flying');
  if(grip){grip.classList.remove('flying');grip.inert=false}

  for(const a of flights)a.cancel();
  flightPanel?.classList.remove('railMoving');flights=[];outgoing?.remove();outgoing=null;flightPanel=null
 }
 // 只在存在可见接收区时才把卡片交给主画布。小窗及折叠分支使用侧栏。
 let transient=null,flightPanel=null;
 const rectOf=e=>e?.getBoundingClientRect();
 function guideFrom(x){
  settle();ReelDrop.dismiss();
  if(document.querySelector('#branchSheet.fromLibrary'))pinBoard.close();
  if(document.querySelector('.branchBin'))return;
  const canvas=document.querySelector('.map-viewport'),r=rectOf(canvas);
  const top=document.querySelector('.work-map.whole')?0:(rectOf(document.querySelector('aside'))?.bottom||60);
  const fit=r&&r.top>=top-1&&r.bottom<=innerHeight&&
    !canvas.querySelector('jmexpander[aria-expanded=false]')&&
    Array.from(canvas.querySelectorAll('.twig')).every(btn=>{
     const a=rectOf(btn);return a.width&&a.top>=r.top&&a.bottom<=r.bottom-30&&a.left>=r.left&&a.right<=r.right
    });
  if(!fit)placeRail(x>innerWidth*.65?'left':'')
 }
 function placeRail(side=''){
  if(document.querySelector('.branchBin'))return;
  settle();
  const previous=pane();
  transient={home:!previous,edge,auto:autoFold,minimized};
  const place=previous||homePane();
  edge=side;
  if(active===home)homeOpen=true;else peek=true;
  const rail=attach(place,true);
  // 接收区从首帧就能命中。动画只改变遮罩，不移动鼠标下的按钮。
  flights.push(rail.animate([
    {clipPath:'inset(0 '+(side==='left'?'56% 0 0':'0 0 56%')+' round 12px)',opacity:.3},
    {clipPath:'inset(0 0 0 0 round 0px)',opacity:1}
   ],{duration:275,easing:'cubic-bezier(.2,.67,.22,1)'}))
 }
 function alignGallery(place,mark){
  const grid=place.querySelector('.binWall .gallery');
  if(grid&&typeof fitCards==='function')fitCards(grid);
  if(mark&&mark[0].isConnected){
   const r=rectOf(mark[0]);
   window.scrollBy({top:r.top+r.height*mark[2]-mark[1],behavior:'instant'})
  }
 }
 function settleGuide(entry){
  const prev=transient;if(!prev)return;
  transient=null;
  const place=pane(),rail=place?.querySelector('.branchBin.floating');
  if(!rail)return;
  if(!entry||entry.where!=='rail'){
   toggleBin(true,false);
   autoFold=prev.auto;minimized=prev.minimized;edge=prev.edge;
   if(prev.home)place.remove();
   else place.classList.toggle('onLeft',edge==='left');
   return
  }
  if(active===home)return;
  // 松手时让同一块接收栏就地停靠。折叠、展开与同页重绘都沿用此边。
  const start=rectOf(rail),mark=galleryAnchor(place),list=rail.querySelector('.branches'),scroll=list.scrollTop;
  const view=visibleCards(place.querySelector('.binWall'),mark);
  settle();pendingWidth=false;autoFold=false;minimized=false;peek=false;
  edge=rail.classList.contains('left')?'left':'';
  place.classList.toggle('onLeft',edge==='left');
  place.classList.remove('compactRail');rail.classList.remove('floating','left');
  alignGallery(place,mark);list.scrollTop=scroll;
  const finish=rectOf(rail);
  if(!reduce.matches){
   const dx=start.left-finish.left,dy=start.top-finish.top;
   flights.push(rail.animate([{transform:'translate3d('+dx+'px,'+dy+'px,0)'},{transform:'none'}],{duration:255,easing:'cubic-bezier(.2,.72,.23,1)'}));
   if(view)glideCards(view,274,false)
  }
 }
 function afterStrip(entry,index){
  const real=entry&&locate(entry,deskTree.branchView().id);
  const ok=real&&!deskTree.branchView().locked&&ReelDrop.valid(all[index],real.key);
  settleGuide(ok?real:null);
  if(real)feedback(real,index,deskTree.changePin(real,index))
 }
 function revealSelected(){
  const list=document.querySelector('.branchBin .branches'),n=list?.querySelector('[aria-pressed=true]');
  if(!n||!list.clientHeight)return;
  const r=rectOf(n),b=rectOf(list);
  if(r.top<b.top+1||r.bottom>b.bottom-1)list.scrollTop+=r.top+r.height/2-b.top-b.height/2
 }


 function makeRoom(){
  applyWidth();
  const wall=document.querySelector('#page>.gallery');
  if(!wall)return;
  const workspace=document.createElement('div');workspace.className='binWorkspace';
  const area=document.createElement('div');area.className='binWall';
  const elements=Array.from(wall.parentElement.children).filter(el=>!el.classList.contains('folio'));
  document.querySelector('#page').append(workspace);area.append(...elements);workspace.append(area,grip());
  workspace.classList.toggle('compactRail',minimized);
  workspace.classList.toggle('onLeft',edge==='left');
  if(!minimized||peek)attach(workspace,peek)
 }
 // 用可见卡片作滚动锚点，侧栏收放时不丢失图库中的浏览位置。
 function galleryAnchor(place){
  const grid=place.querySelector('.gallery');
  if(!grid||place.classList.contains('railPocket'))return;
  const bounds=grid.getBoundingClientRect(),top=document.querySelector('aside').getBoundingClientRect().bottom+8;
  if(bounds.top>=top||bounds.bottom<top+25)return;
  let tile=document.elementFromPoint(bounds.left+14,top)?.closest('.gallery>article');
  // 临时接收栏可能覆盖首列，仍以这一行的首张卡片保持阅读位置。
  if(!tile&&grid.firstElementChild){
   const r=rectOf(grid.firstElementChild);
   if(r.height>0&&r.width>0)tile=grid.children[Math.max(0,Math.floor((top-r.top)/r.height))*Math.max(1,Math.round(bounds.width/r.width))]
  }
  if(!tile)return;
  if(firstCard?.isConnected&&Math.abs(firstCard.getBoundingClientRect().top-tile.getBoundingClientRect().top)<1)tile=firstCard;
  firstCard=tile;
  const r=tile.getBoundingClientRect();
  return [tile,top,(top-r.top)/r.height]
 }
 // 面板以原尺寸沿边缘进出。反向沿当前屏幕坐标续接，文字不作缩放。
 function toggleBin(close,interactive=true){
  const place=pane();if(!place)return;
  const tab=place.querySelector('.restoreBin'),rail=place.querySelector('.branchBin');
  if(!!rail!==close||!tab)return;
  const homeRail=place.classList.contains('railPocket');
  const live=flightPanel?.isConnected&&flightPanel.getAnimations().some(a=>a.playState==='running')?flightPanel:null;
  const current=live?rectOf(live):null;
  const previous=tab.isConnected&&getComputedStyle(tab).display!=='none'?getComputedStyle(tab):null;
  const tabAlpha=previous?Number(previous.opacity):0,tabFrom=previous?.transform||'none';
  const wasLeft=edge==='left';
  const from=rectOf(rail||tab);
  const mark=homeRail?null:galleryAnchor(place);
  const wall=place.querySelector('.binWall');
  const view=interactive&&wall?visibleCards(wall,mark):null;
  rememberRail();
  let css='';
  if(close){
   const style=getComputedStyle(rail);
   css='--inset:'+style.getPropertyValue('--inset')+';background:'+style.backgroundColor+';left:'+from.left+'px;top:'+from.top+'px;width:'+rail.offsetWidth+'px;height:'+rail.offsetHeight+'px'
  }
  settle();ReelDrop.dismiss();
  if(homeRail)homeOpen=!close;
  else{minimized=close;peek=false;place.classList.toggle('compactRail',close)}
  let panel=rail;
  if(close){
   place.classList.remove('hasRail');place.classList.toggle('onLeft',wasLeft);
   rail.inert=true;rail.setAttribute('aria-hidden','true');rail.className='railMotion'+(wasLeft?' foldLeft':'');
   rail.querySelector('select')?.removeAttribute('id');
   for(const btn of rail.querySelectorAll('.targetLeaf'))btn.removeAttribute('data-node');
   if(interactive){
    rail.style.cssText=css;document.body.append(rail);outgoing=rail;
   }else rail.remove()
  }else panel=attach(place,homeRail);
  alignGallery(place,mark);
  if(close&&interactive)rail.querySelector('.branches').scrollTop=railTop;
  if(!close&&panel.querySelector('.binReceipt'))revealSelected();
  const to=rectOf(close?tab:panel),full=close?from:to;
  if(!full?.height||!interactive){settle();return}
  const sign=wasLeft?-1:1,inside=close?(current?.left??from.left):to.left;
  const out=wasLeft?-full.width-18:innerWidth+18;
  const delta=(out-inside);
  const start=current?current.left-inside:close?0:delta,finish=close?delta:0;
  const prog=Math.min(1,Math.abs(finish-start)/Math.max(1,full.width+(homeRail?16:Math.min(80,innerWidth*.036))+18));
  const lite=reduce.matches;
  const duration=(lite?340:404)*Math.max(.38,prog);
  const ease=close?'cubic-bezier(.32,.08,.23,1)':'cubic-bezier(.19,.72,.23,1)';
  const tx=n=>'translate3d('+n.toFixed(2)+'px,0,0)';
  panel.classList.add('railMoving');
  flightPanel=panel;
  const mot=panel.animate([{transform:tx(start)},{transform:tx(finish)}],{duration,easing:ease,fill:'both'});
  flights.push(mot);
  mot.onfinish=()=>{
   if(flightPanel!==panel)return;
   if(close){panel.remove();if(outgoing===panel)outgoing=null}
   else panel.classList.remove('railMoving');
   mot.cancel();flightPanel=null;
  };
  if(close){
   const tabDuration=Math.min(192,duration*.57);
   flights.push(tab.animate([{opacity:tabAlpha,transform:tabAlpha>.02?tabFrom:tx(22*sign)},{opacity:1,transform:tx(0)}],{delay:tabAlpha>.02?0:duration-tabDuration,duration:tabDuration,easing:'cubic-bezier(.16,.74,.24,1)',fill:'backwards'}))
  }else if(tabAlpha>.01){
   tab.inert=true;tab.classList.add('flying');
   const fade=tab.animate([{opacity:tabAlpha,transform:tabFrom},{opacity:0,transform:tx(22*sign)}],{duration:Math.min(146,duration*.45),easing:'ease-in',fill:'both'});
   flights.push(fade);
   fade.onfinish=()=>{if(!flights.includes(fade))return;tab.classList.remove('flying');tab.inert=false;fade.cancel()}
  }
  if(view)glideCards(view,duration,lite);
  (close?tab:panel.querySelector('.foldBin'))?.focus({preventScroll:true});
 }
 function visibleCards(wall,mark){
  const g=wall.querySelector('.gallery');if(!g)return null;
  const a=g.firstElementChild,r=a?.getBoundingClientRect();if(!a||!r.width||r.top>=innerHeight)return null;
  const count=Math.max(1,Math.round(g.clientWidth/r.width)),start=Math.max(0,(Math.floor(-r.top/r.height)-1)*count);
  const cells=[];
  for(let i=start;i<Math.min(g.childElementCount,start+42);i++){
   const node=g.children[i],p=node.getBoundingClientRect();
   if(p.top>innerHeight+70)break;
   if(p.bottom>0)cells.push([node,p]);
  }
  return {cells,g}
 }
 function glideCards(view,duration,lite){
  if(!view.cells.length)return;
  const pairs=view.cells.map(([node,r])=>[node,r,node.getBoundingClientRect()]);
  for(const [node,old,next] of pairs){
   if(!next.width||next.top>innerHeight||next.bottom<0)continue;
   const dx=old.left-next.left,dy=old.top-next.top;
   if(Math.abs(dx)+Math.abs(dy)<2&&Math.abs(old.width-next.width)<1)continue;
   const near=Math.abs(dx)<next.width*.87&&Math.abs(dy)<next.height*.86;
   const initial=near?'translate3d('+dx+'px,'+dy+'px,0) scale('+(old.width/next.width)+','+(old.height/next.height)+')':'translate3d(0,8px,0)';
   flights.push(node.animate([{transformOrigin:'0 0',transform:initial,opacity:near?1:.08},{transformOrigin:'0 0',transform:'none',opacity:1}],{duration:duration*.94,easing:'cubic-bezier(.24,.75,.26,1)'}))
  }
 }


 // 手动收起后不因离开素材页或调整窗口而重开。拖动和分支记录结束后再应用最后一次窗口变化。
 let pendingWidth=false;
 function applyWidth(){
  if(!pendingWidth||drag||picking||pinBoard.visible()||peek||transient)return;
  pendingWidth=false;
  const small=narrow.matches;
  if(small===minimized||(!small&&!autoFold))return;
  autoFold=small;
  if(document.querySelector('.binWorkspace'))toggleBin(small,false);
  else minimized=small
 }
 narrow.addEventListener('change',()=>{
  settle();pendingWidth=true;applyWidth()
 });


 function mount(){
  if(lastPage!==active){
   firstCard=null;
   document.querySelector('.railPocket')?.remove();homeOpen=false;edge='';peek=false;railTop=0;
   lastPage=active
  }
  if(active===home&&homeOpen&&!document.querySelector('.branchBin'))attach(homePane(),true);
  const el=document.querySelector('#page'),g=el.querySelector('.grid.gallery');if(!el)return;
  el.dataset.section=active===home?'home':kit[active]?.[2]||'bank';
  if(active!==home){
   el.prepend(signature());
   const title=el.querySelector(':scope>.hrow h1');
   if(title)title.insertAdjacentHTML('beforeend','<span class="fullStop" aria-hidden="true">.</span>');
   const hint=el.querySelector(':scope>.hrow .lead');
   if(hint)hint.textContent=hint.textContent.replace(/^共 \d+ 项\s*/,'').trim();
   if(hint&&!hint.textContent)hint.remove()
  }
  if(!g)return;
  let found=0,i=0;
  for(const card of g.querySelectorAll(':scope>article[data-i]')){
   const x=all[card.dataset.i];i++;
   if(!x||x.memory||card.classList.contains('old-card'))continue;
   const paper=card.querySelector('.pic>.paper');
   if(paper&&!x.memory){
    const m=paper.querySelector('.paper-head');
    if(m)m.insertAdjacentHTML('afterbegin','<em class="entryNo">'+(x.g==='制作要求'&&/^\d+$/.test(x.id)?esc(x.id):String(i).padStart(2,'0'))+'</em>')
   }
   if(!material(x))continue;
   found++;card.dataset.source=String(x.i);
   const handle=document.createElement('button');handle.type='button';handle.className='grabTab';
   handle.setAttribute('aria-label','把「'+x.t+'」关联到思路树分支');
   handle.innerHTML='<svg width="15" height="15" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><circle cx="5" cy="3" r="1.45"/><circle cx="11" cy="3" r="1.45"/><circle cx="5" cy="8" r="1.45"/><circle cx="11" cy="8" r="1.45"/><circle cx="5" cy="13" r="1.45"/><circle cx="11" cy="13" r="1.45"/></svg>';
   card.append(handle)
  }
  if(active!==home&&(groups.includes(active)||found))makeRoom();
  if(found||document.querySelector('.branchBin'))sync()
 }
 function message(content,action=null){
  clearTimeout(hideTimer);
  const toast=document.getElementById('linkedToast')||document.createElement('div');
  toast.id='linkedToast';toast.setAttribute('role','status');toast.replaceChildren();
  const label=document.createElement('span');label.textContent=content;toast.append(label);
  if(action){const btn=document.createElement('button');btn.textContent='撤销';btn.onclick=()=>{toast.remove();action()};toast.append(btn)}
  document.body.append(toast);
  hideTimer=setTimeout(()=>toast.remove(),action?5200:2500)
 }
 function feedback(to,index,res){
  if(res?.error){ReelDrop.dismiss();message(res.error);return}
  if(!res){message('选题或分支已变化，请重新选择。');return}
  sync();
  if(!res.remove&&to.where==='rail')revealSelected();
  if(res.changed&&!res.remove)ReelDrop.commit(to.key,all[index],to.book,to.where);
  else ReelDrop.dismiss();
  const desc=deskTree.branchView(),tip=desc.status.includes('仅存')?' · 仅存浏览器':desc.status.match(/未保存|分歧/)?' · '+desc.status:'';
  const text=(res.remove?'已撤销关联':res.changed?'已加入':'已在该分支')+'　'+res.label+' · '+res.count+' 项'+tip;
  message(text,res.changed&&!res.remove?()=>{
   if(deskTree.branchView().id!==to.book){message('选题已切换，请回到原选题管理候选。');return}
   feedback(to,index,deskTree.changePin(to,index,true,res.expected))
  }:null)
 }
 function clearTarget(){
  document.querySelectorAll('.targetLeaf.receive,.twig.receive').forEach(n=>n.classList.remove('receive'))
 }
 function resetPass(){
  ReelDrop.reset();
  edgeStop();clearTarget();
  const moving=drag;drag=null;picking=null;
  moving?.card.classList.remove('sliding');
  if(moving?.card.hasPointerCapture(moving.id))moving.card.releasePointerCapture(moving.id);
  document.querySelector('#shelfGhost')?.remove();
  document.body.classList.remove('movingTile','pickingTile');
  const picker=document.querySelector('.branchBin select');if(picker)picker.disabled=false;
  document.querySelector('.sourcePicked')?.classList.remove('sourcePicked');
  const prompt=document.querySelector('.branchBin .binTip');if(prompt)prompt.textContent=deskTree.branchView().locked?'已归档 · 仅供查看':'拖入亮起的分支，指定正文素材'
 }
 function cancel(restore=false,entry=null,index=null){
  const from=returnTarget;
  resetPass();returnTarget=null;
  if(pendingWidth)requestAnimationFrame(applyWidth);
  if(transient)settleGuide(entry&&!deskTree.branchView().locked&&ReelDrop.valid(all[index],entry.key)?entry:null);
  if(restore&&from?.isConnected)from.focus({preventScroll:true})
 }
 function clear(){rememberRail();settle();ReelDrop.dismiss();cancel();document.querySelector('#linkedToast')?.remove()}
 function locate(button,book){
  if(!button)return null;
  const rail=button.closest('.branchBin');
  if(rail&&rail.dataset.book!==book)return null;
  return {book,where:rail?'rail':'map',key:rail?button.dataset.node:button.dataset.leaf,step:Number(rail?button.dataset.phase:button.dataset.step)}
 }
 function hit(x,y){
  const el=document.elementFromPoint(x,y);
  return el?.closest('.branchBin .targetLeaf,#workspaceTree button.twig')
 }
 function previewGhost(d){
  const card=d.card,item=all[d.index],posterEl=card.querySelector('.pic>img,.pic>.control-demo,.pic>svg.wave-demo');
  const ghost=document.createElement('div');ghost.id='shelfGhost';ghost.setAttribute('aria-hidden','true');
  const cover=document.createElement('div');cover.className='sourceCover';
  if(posterEl){
   const copy=posterEl.cloneNode(true);copy.removeAttribute('loading');cover.append(copy)
  }else cover.innerHTML=icon(glyph(item.g),26);
  const title=document.createElement('div');title.innerHTML='<strong>'+esc(item.t)+'</strong><span></span>';
  ghost.append(cover,title);document.body.append(ghost);d.ghost=ghost;d.badge=title.querySelector('span')
 }
 function over(){
  if(!drag?.ghost)return;
  const {x,y,ghost}=drag,target=hit(x,y);
  const can=ReelDrop.hover(target,all[drag.index]);
  if(drag.target!==target){
   clearTarget();if(can)target?.classList.add('receive');drag.target=target;
   ghost.classList.toggle('land',can)
  }
  const edge=drag.x>innerWidth-220;
  const bin=target?.closest('.branchBin')?.getBoundingClientRect();
  const previewX=bin?(bin.left>218?bin.left-208:bin.right+12):edge?x-211:x+15;
  ghost.style.transform='translate3d('+Math.max(4,Math.min(innerWidth-205,previewX))+'px,'+Math.max(5,Math.min(innerHeight-72,y-37))+'px,0) rotate('+(target?0:-3)+'deg)';
  drag.badge.textContent=can&&target?'松开加入「'+target.querySelector('span').textContent+'」':'拖到思路树的分支上';
  edgeFollow(x,y,over)
 }
 let tracker=null;
 function edgeStop(){
  if(edgeFrame)cancelAnimationFrame(edgeFrame);
  tracker=null;edgeFrame=0
 }
 function edgeFollow(x,y,refresh){
  const list=document.querySelector('.branchBin .branches');
  if(!list){edgeStop();return}
  const rect=list.getBoundingClientRect();
  if(x<rect.left-8||x>rect.right+8||y<rect.top-24||y>rect.bottom+24){edgeStop();return}
  const dir=y<rect.top+8?-1:y>rect.bottom-8?1:0;
  const when=performance.now(),last=tracker?.last||when;
  tracker={refresh,dir,last:dir&&dir===tracker?.dir?last:when};
  if(!dir||edgeFrame)return;
  edgeFrame=requestAnimationFrame(t=>{
   edgeFrame=0;
   if(!tracker?.dir||!list.isConnected||!(drag?.ghost||filmDesk.busy()))return;
   const prev=list.scrollTop,speed=Math.min(16,Math.max(2,(t-tracker.last)*.48));
   tracker.last=t;
   list.scrollTop+=tracker.dir*speed;
   if(list.scrollTop!==prev)tracker.refresh()
  })
 }


 function start(e){
  if(e.button!==0||e.isPrimary===false||drag||doc.open)return;
  cancelClick=null;
  const card=e.target.closest('#page .gallery article[data-source]');
  if(!card||e.target.closest('.pinCard,.heart,[data-fav],input,select,a'))return;
  if(picking)cancel();
  settle();ReelDrop.dismiss();
  const index=Number(card.dataset.i),view=deskTree.branchView();
  if(!material(all[index]))return;
  drag={card,index,id:e.pointerId,x:e.clientX,y:e.clientY,book:view.id}
 }
 function move(e){
  if(!drag||e.pointerId!==drag.id)return;
  if(!drag.ghost&&Math.hypot(e.clientX-drag.x,e.clientY-drag.y)<7)return;
  if(!drag.ghost){
   if(deskTree.branchView().editing){cancel();message('请先保存或取消正在编辑的名称。');return}
   if(document.querySelector('#branchSheet.fromLibrary'))pinBoard.close();
   endPreview();document.querySelector('#linkedToast')?.remove();
   drag.card.setPointerCapture(e.pointerId);drag.card.classList.add('sliding');
   document.body.classList.add('movingTile');
   guideFrom(drag.x);
   previewGhost(drag)
  }
  e.preventDefault();drag.x=e.clientX;drag.y=e.clientY;over()
 }
 function finish(e){
  if(!drag||e.pointerId!==drag.id)return;
  if(!drag.ghost){drag=null;return}
  const entry=e.type==='pointerup'?locate(hit(e.clientX,e.clientY),drag.book):null;
  const idx=drag.index;
  cancelClick={until:performance.now()+450,id:drag.id};cancel(false,entry,idx);
  if(entry)feedback(entry,idx,deskTree.changePin(entry,idx))
 }
 function click(e){
  if(cancelClick&&e.detail&&performance.now()<cancelClick.until&&(e.pointerId===cancelClick.id||e.target.closest('[data-source]'))){e.preventDefault();e.stopImmediatePropagation();cancelClick=null;return}
  const b=e.target.closest('button');
  if(!b||doc.open)return;
  if(b.matches('.grabTab')){
   if(document.querySelector('#branchSheet.fromLibrary'))pinBoard.close();
   e.preventDefault();e.stopImmediatePropagation();cancel();
   const v=deskTree.branchView();
   if(v.editing){message('请先保存或取消正在编辑的名称。');return}
   const card=b.closest('[data-source]');returnTarget=b;
   picking={index:+card.dataset.i,book:v.id};
   endPreview();card.classList.add('sourcePicked');document.body.classList.add('pickingTile');
   placeRail(edge);const box=document.querySelector('.branchBin');
   ReelDrop.tint(all[picking.index]);
   box.querySelector('select').disabled=true;
   box.querySelector('.binTip').textContent='选择可用分支，按 Esc 取消';
   const option=box.querySelector('.targetLeaf.rdReady[aria-pressed=true]')||box.querySelector('.targetLeaf.rdReady')||box.querySelector('.targetLeaf[aria-pressed=true]');
   if(option){
    const list=box.querySelector('.branches'),r=option.getBoundingClientRect(),clip=list.getBoundingClientRect();
    if(r.bottom>clip.bottom||r.top<clip.top)list.scrollTop+=(r.top+r.bottom-clip.top-clip.bottom)/2;
    option.focus({preventScroll:true})
   }
   return
  }
  if(!b.closest('.branchBin,.restoreBin')&&!(picking&&b.matches('#workspaceTree .twig'))){if(picking)cancel();return}
  e.stopImmediatePropagation();e.preventDefault();
  if(b.matches('[data-collapse]')){pendingWidth=false;transient=null;if(picking||drag)cancel();autoFold=false;toggleBin(true);return}
  if(b.matches('[data-restore]')){pendingWidth=false;if(picking||drag)cancel();autoFold=false;toggleBin(false);return}
  if(b.matches('[data-bin-notes]')){transient=null;cancel();ReelDrop.dismiss();pinBoard.open(null,false,true);return}
  if(b.matches('[data-candidates],[data-to-tree]')){
   const onCandidates=b.matches('[data-candidates]');cancel();
   if(active===home){document.querySelector('.railPocket')?.remove();homeOpen=false;edge=''}
   tab=onCandidates?3:0;go(home);
   if(onCandidates)document.querySelector('.shelf-heading')?.scrollIntoView({block:'start'});
   return
  }
  if(!b.matches('.targetLeaf,.twig'))return;
  const entry=locate(b,picking?.book||deskTree.branchView().id);
  if(!entry)return;
  if(picking){
   const {index}=picking;cancel(true,entry,index);feedback(entry,index,deskTree.changePin(entry,index))
  }else if(deskTree.showBranch(entry.step,entry.key)){ReelDrop.dismiss();deskTree.drawSelection();sync()}
 }
 document.addEventListener('pointerdown',start,true);
 document.addEventListener('dragstart',e=>{if(e.target.closest('#page .gallery [data-source]'))e.preventDefault()},true);
 document.addEventListener('pointermove',move,true);
 document.addEventListener('pointerup',finish,true);
 document.addEventListener('pointercancel',finish,true);
 document.addEventListener('lostpointercapture',finish,true);
 document.addEventListener('click',click,true);
 document.addEventListener('change',e=>{
  if(e.target.id!=='targetBook')return;
  const id=e.target.value;cancel();ReelDrop.dismiss();deskTree.chooseBook(id);railTop=0;
  const list=document.querySelector('.branchBin .branches');if(list)list.scrollTop=0;
  if(active===home)render();else sync();revealSelected();document.getElementById('linkedToast')?.remove()
 },true);
 document.addEventListener('keydown',e=>{
  if(document.querySelector('dialog[open]'))return;
  if(e.key==='Escape'&&(drag?.ghost||picking)){
   e.stopImmediatePropagation();e.preventDefault();
   if(drag)cancelClick={until:performance.now()+1800,id:drag.id};
   cancel(true)
  }else if(e.key==='Escape'&&!document.querySelector('dialog[open]')&&!pinBoard.visible()&&!e.target.closest('select,input,textarea')&&document.querySelector('.branchBin.floating')){
   e.stopImmediatePropagation();e.preventDefault();toggleBin(true)
  }
 },true);
 window.addEventListener('blur',()=>cancel());
 document.addEventListener('visibilitychange',()=>{if(document.hidden)cancel()});
 document.addEventListener('wheel',e=>{
  if(!drag?.ghost&&!filmDesk.busy())return;
  const area=document.querySelector('.branchBin .branches');
  if(!area||!e.target.closest('.branchBin'))return;
  e.preventDefault();
  area.scrollTop+=e.deltaY*(e.deltaMode===1?16:1);
  if(tracker)tracker.refresh();else if(drag?.ghost)over()
 },{passive:false,capture:true});
 return {mount,clear,sync,applyWidth,feedback,message,guideFrom,afterStrip,hit,edgeFollow,edgeStop,busy:()=>!!drag||!!picking||pinBoard.busy()}
})();

