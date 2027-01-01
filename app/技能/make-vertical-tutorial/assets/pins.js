'use strict';
const pinBoard=(()=>{
 const sheet=document.getElementById('branchSheet');
 let drag=null,skip=null,noticeTimer=0,scrollRAF=0,record=null;
 const labelCount=n=>String(n).padStart(2,'0');
 const nodes=v=>v.nodes.flatMap(g=>g.children.map(n=>({...n,step:g.step,stage:g.title})));
 const selected=v=>nodes(v).find(n=>n.key===v.selected);
 const grip='<svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">'+[3,8,13].map(y=>'<circle cx="5" cy="'+y+'" r="1.5"/><circle cx="11" cy="'+y+'" r="1.5"/>').join('')+'</svg>';
 function card(uid,key,i,total,view){
  const x=deskTree.pinItem(uid),title=x?.t||'索引中暂未找到此素材';
  const meta=x?(ReelDrop.valid(x,key)?'正文指定 · '+display(x.g):'旧关联 · 待核'):'暂缺 · 保留原关联';
  return '<article class="pinCard '+(x?'card':'unresolved')+'" data-book="'+esc(view.id)+'" data-locked="'+view.locked+'" data-uid="'+esc(uid)+'" data-from="'+esc(key)+'" '+(x?'data-i="'+x.i+'"':'')+'>'+
   '<button class="open" type="button" '+(x?'data-open="'+x.i+'"':'aria-disabled="true"')+' aria-label="'+esc(title)+'">'+
   '<span class="pic">'+(x?still(x):'<b class="pinMissing">'+esc(uid)+'</b>')+'<span class="peek"></span></span>'+
   '<span class="pinCaption"><strong>'+esc(title)+'</strong><span>'+esc(meta)+'</span></span></button>'+
   '<div class="pinIndex" aria-hidden="true">'+grip+labelCount(i+1)+'</div>'+
   '<button class="unlinkPin" aria-label="取消关联 '+esc(title)+'" title="取消关联" data-pinact="remove">'+icon('close',15)+'</button>'+
   '<div class="pinActions"><button data-pinact="prev" title="往前移" aria-label="往前移" '+(!i?'disabled':'')+'>←</button>'+
   '<button data-pinact="next" title="往后移" aria-label="往后移" '+(i===total-1?'disabled':'')+'>→</button>'+
   '<button data-pinact="choose" title="移到其他分支" aria-label="移到其他分支">'+icon('arr',15)+'</button></div></article>'
 }
 function group(n,inside){
  const view=deskTree.branchView();
  return '<section class="pinGroup" style="--count:'+Math.min(n.pins.length,6)+'" data-group="'+esc(n.key)+'">'+
    '<div class="groupLine">'+(inside?'<b>分支选材</b>':'<button data-view-leaf="'+esc(n.key)+'"><em>'+labelCount(n.step+1)+'</em>'+esc(n.stage)+' <span>/</span> <b>'+esc(n.label)+'</b> '+icon('next',13)+'</button>')+
    '<small>'+n.pins.length+' 项</small></div>'+
    '<div class="gallery pinGrid">'+n.pins.map((key,i)=>card(key,n.key,i,n.pins.length,view)).join('')+'</div></section>'
 }
 function choices(view){
  return view.nodes.map(g=>'<optgroup label="'+esc(g.title)+'">'+g.children.map(n=>'<option value="'+esc(n.key)+'" '+(view.selected===n.key?'selected':'')+'>'+esc(n.label)+'</option>').join('')+'</optgroup>').join('')
 }
 function paintPins(){
  const view=deskTree.branchView(),gs=nodes(view).filter(n=>n.pins.length);
  const picks=gs.flatMap(n=>n.pins.filter(uid=>ReelDrop.valid(deskTree.pinItem(uid),n.key)));
  const count=picks.length,review=gs.reduce((s,n)=>s+n.pins.length,0)-count;
  const board=document.getElementById('pickedGroups');
  if(board){
   board.parentElement.style.setProperty('--pick-span',Math.max(1,Math.min(12,gs.reduce((s,n)=>s+n.pins.length,0))));
   const key=JSON.stringify([view.id,view.locked,gs.map(n=>[n.key,n.label,n.pins])]);
   if(board.__signature!==key){
    board.__signature=key;
    const old=new Map(Array.from(board.children,e=>[e.dataset.group,e]));
    for(const [idx,n] of gs.entries()){
     const sig=JSON.stringify([view.id,view.locked,n.label,n.pins]);
     let row=old.get(n.key);old.delete(n.key);
     if(row?.__pins!==sig){
      const temp=document.createElement('template');temp.innerHTML=group(n,false);
      const replacement=temp.content.firstElementChild;replacement.__pins=sig;
      if(row)row.replaceWith(replacement);
      row=replacement
     }
     if(board.children[idx]!==row)board.insertBefore(row,board.children[idx]||null)
    }
    old.forEach(row=>row.remove())
   }
   board.hidden=!gs.length;
   board.nextElementSibling.hidden=!!gs.length;
   const total=document.querySelector('.shelf-total');if(total)total.textContent=count+' 项'+(review?' · 待核 '+review:'');
  }
  const tabButton=document.querySelector('.shelf-tabs [data-tab="3"]');
  if(tabButton){
   const recent=picks.slice(-3);
   const key=JSON.stringify([view.id,count,recent,review]);
   if(tabButton.__picture!==key){
    const changed=tabButton.__picture!=null;tabButton.__picture=key;
    tabButton.classList.add('pickTab');
    const frames=recent.map(uid=>{
     const x=deskTree.pinItem(uid),im=x&&poster(x);
     return '<i>'+(im?'<img src="'+esc(im)+'" alt="" loading="lazy">':'<svg viewBox="0 0 24 16" width="20" height="14"><path d="M10 4l6 4-6 4z" fill="#fff"/></svg>')+'</i>'
    }).join('');
    tabButton.innerHTML=(count?'<span class="pickFan" aria-hidden="true">'+frames+'</span>':'')+'本人指定'+(count?'<b aria-hidden="true">'+count+'</b>':'');
    tabButton.setAttribute('aria-label','本人指定，'+count+' 项'+(review?'，另有 '+review+' 项待核':'')+'，按分支查看和排序');
    if(review)tabButton.insertAdjacentHTML('beforeend','<small>待核 '+review+'</small>');
    if(changed&&count&&!matchMedia('(prefers-reduced-motion: reduce)').matches)
     tabButton.querySelector('b').animate([{transform:'scale(.83)'},{transform:'scale(1.13)'},{transform:'none'}],{duration:240});
   }
  }
  {
   const note=document.querySelector('#thoughtMap .notesJump span');
   if(note)note.textContent=selected(view)?.label||'分支'
  }
  if(visible())follow();
  for(const canvas of document.querySelectorAll('.pinCard [data-letter]')){
   const x=all[+canvas.dataset.letter];
   try{window.drawLetterMotion(canvas,+x.id,.48,{标题:x.t,重点:'动效',词组:['观察','选择','验证']})}catch{canvas.outerHTML=paper(x)}
  }
 }
 function repaint(){
  endPreview();
  deskTree.drawSelection();
  paintPins();workShelf.sync()
 }
 function visible(){return !sheet.hidden&&sheet.isConnected}
 function follow(){
  if(!visible())return;
  const v=deskTree.branchView(),n=selected(v);
  if(!n){close();return}
  document.getElementById('sheetLeaf').innerHTML=choices(v);
  document.getElementById('sheetBranch').textContent=n.stage;
  deskTree.drawNote();
  const library=sheet.classList.contains('fromLibrary');
  const panel=document.getElementById('sheetPicks');
  if(library||panel.dataset.opened===n.key)panel.innerHTML=n.pins.length?group(n,true):'<div class="pinEmpty">该分支暂无选材</div>';
  else{panel.replaceChildren();delete panel.dataset.opened}
  const toggle=document.querySelector('.notesJump');toggle?.setAttribute('aria-expanded','true')
 }
 function open(key,locate=false,sidebar=false){
  if(doc.open||drag)return;
  const view=deskTree.branchView(),n=nodes(view).find(n=>n.key===(key||view.selected));
  if(!n||view.editing)return;
  const rail=document.querySelector('.branchBin');
  const map=(sidebar||visible()&&sheet.classList.contains('fromLibrary'))&&rail?null:document.querySelector('#thoughtMap .mapCard');
  if(visible()&&sheet.classList.contains('fromLibrary')===!!map)close();
  if(!map&&!rail)return;
  if(key&&view.selected!==key)deskTree.showBranch(n.step,n.key);
  endPreview();
  if(!visible()){
   sheet.dataset.book=view.id;sheet.classList.toggle('fromLibrary',!map);
   if(map)map.append(sheet);
   else{
    sheet.dataset.railScroll=rail.querySelector('.branches').scrollTop;
    sheet.dataset.railSelected=view.selected;
    rail.before(sheet)
   }
   sheet.hidden=false
  }
  deskTree.drawSelection();follow();workShelf.sync();
  sheet.querySelector('.sheetScroll').scrollTop=0;
  if(map){
   const r=sheet.getBoundingClientRect();
   if(locate||r.top>innerHeight-120||r.top<0)sheet.scrollIntoView({block:'start',behavior:'smooth'})
  }
 }
 function close(restore=false){
  stop();
  if(sheet.hidden)return;
  endPreview();
  const target=sheet.classList.contains('fromLibrary')?document.querySelector('[data-bin-notes]'):document.querySelector('.notesJump');
  target?.setAttribute('aria-expanded','false');
  const rail=sheet.classList.contains('fromLibrary')?sheet.nextElementSibling:null;
  sheet.hidden=true;sheet.classList.remove('fromLibrary');
  if(rail?.matches('.branchBin')){
   const list=rail.querySelector('.branches'),picked=list?.querySelector('[aria-pressed=true]');
   if(list&&picked){
    if(picked.dataset.node===sheet.dataset.railSelected)list.scrollTop=+sheet.dataset.railScroll||0;
    else list.scrollTop+=picked.getBoundingClientRect().top-list.getBoundingClientRect().top-list.clientHeight/2
   }
  }
  delete sheet.querySelector('#sheetPicks').dataset.opened;sheet.querySelector('#sheetPicks').replaceChildren();sheet.querySelector('#noteBody').replaceChildren();
  doc.before(sheet);
  if(rail)requestAnimationFrame(()=>workShelf.applyWidth());
  if(restore){
   target?.focus({preventScroll:true});
   if(target?.matches('.notesJump')&&document.querySelector('.work-map.whole'))document.querySelector('#thoughtMap').scrollTo({top:0,behavior:'smooth'})
  }
 }
 function showPicks(){
  const board=document.getElementById('sheetPicks');
  board.dataset.opened=deskTree.branchView().selected;
  follow();
  board.scrollIntoView({block:'nearest',behavior:'instant'});
  board.querySelector('.pinCard .open')?.focus({preventScroll:true})
 }
 document.getElementById('sheetLeaf').onchange=e=>open(e.target.value);
 document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&visible()&&!document.querySelector('dialog[open]')&&!drag&&!record&&!e.isComposing){
   if(e.target.closest('.noteManage[open]')){e.target.closest('details').open=false}
   else close(true);
   e.preventDefault();e.stopImmediatePropagation()
  }
 },true);

 function flash(text,undo){
  clearTimeout(noticeTimer);
  const toast=document.getElementById('pinFeedback')||document.createElement('div');
  toast.id='pinFeedback';toast.setAttribute('role','status');toast.replaceChildren();
  const t=document.createElement('span');t.textContent=text;toast.append(t);
  if(undo){
   const u=document.createElement('button');u.textContent='撤销';
   u.onclick=()=>{
    ReelDrop.dismiss();if(undo()){repaint();flash('已恢复原来的分支和顺序')}
    else flash('分支内容已改变，已保留最新顺序')
   };toast.append(u)
  }
  document.body.append(toast);
  noticeTimer=setTimeout(()=>toast.remove(),undo?5200:2600)
 }
 function alter(value){
  const result=deskTree.transfer(value);if(!result)return;
  if(result.error){flash(result.error);return}
  const hadFocus=document.activeElement?.closest('.pinCard,.pinDestinations');
  repaint();
  if(hadFocus){
   const dest=(visible()?sheet:document.getElementById('pickedGroups'))?.querySelectorAll('.pinCard')||[];
   const tile=[...dest].find(x=>x.dataset.from===value.to&&x.dataset.uid===value.uid)||dest[0];
   (tile?.querySelector('.open')||document.querySelector('.pickTab'))?.focus({preventScroll:true})
  }
  flash(result.text,result.undo);
  if(!value.remove&&value.from!==value.to)ReelDrop.commit(value.to,deskTree.pinItem(value.uid),value.book);
  
 }
 function targetMenu(){
  const v=deskTree.branchView(),picker=document.createElement('div');
  picker.className='pinDestinations';
  picker.innerHTML='<header class="pinDestTitle"><strong>移到分支</strong><small>Esc 取消</small></header><div class="destContent">'+v.nodes.map(g=>
   '<div class="destUnit"><div><em>'+labelCount(g.step+1)+'</em>'+esc(g.title)+'</div>'+g.children.map(n=>'<button type="button" data-pin-to="'+esc(n.key)+'" title="'+esc(n.label)+'">'+esc(n.label)+'</button>').join('')+'</div>').join('')+'</div>';
  document.body.append(picker);return picker
 }
 function clearMarkers(){
  document.querySelectorAll('.dropLeft,.dropRight,.pinTarget').forEach(x=>x.classList.remove('dropLeft','dropRight','pinTarget'))
 }
 function stop(){
  ReelDrop.reset();
  const old=drag;drag=null;record=null;cancelAnimationFrame(scrollRAF);scrollRAF=0;
  clearMarkers();document.body.classList.remove('pinMoving');
  document.querySelectorAll('.pinDestinations,#pinGhost,.pinSending').forEach(el=>el.matches('.pinSending')?el.classList.remove('pinSending'):el.remove());
  if(old?.source.hasPointerCapture(old.id))old.source.releasePointerCapture(old.id)
 }
 function action(btn){
  const c=btn.closest('.pinCard'),from=c.dataset.from,uid=c.dataset.uid,v=deskTree.branchView(),node=nodes(v).find(n=>n.key===from);
  if(v.locked||c.dataset.book!==v.id)return;
  const change={book:v.id,uid,from,to:from};
  if(!node)return;
  const kind=btn.dataset.pinact,at=node.pins.indexOf(uid);
  if(kind==='choose'){
   stop();endPreview();record=change;
   const picker=targetMenu();picker.classList.add('choiceMode');ReelDrop.tint(deskTree.pinItem(uid));
   const first=picker.querySelector('[data-pin-to].rdReady:not([data-pin-to="'+from+'"])')||picker.querySelector('.rdReady');
   if(first){first.focus({preventScroll:true});first.scrollIntoView({block:'nearest'})}return
  }
  if(kind==='remove'){alter({...change,remove:true});return}
  const forward=kind==='next',anchor=node.pins[at+(forward?1:-1)];
  if(anchor!=null)alter({...change,anchor,after:forward})
 }
 function locate(x,y){
  const elem=document.elementFromPoint(x,y);if(!elem)return;
  const target=elem.closest('[data-pin-to],#workspaceTree .twig,.targetLeaf');
  if(target)return {to:target.dataset.pinTo||target.dataset.leaf||target.dataset.node,el:target};
  const c=elem.closest('.pinCard');
  if(c){
   const r=c.getBoundingClientRect();return {to:c.dataset.from,anchor:c.dataset.uid,after:x>=r.left+r.width/2,el:c}
  }
  const group=elem.closest('.pinGroup');
  if(group)return {to:group.dataset.group,el:group}
 }
 function mark(){
  if(!drag?.ghost)return;
  const {x,y,ghost}=drag;
  if(drag.menu){
   const menu=drag.menu,offset=menu.classList.contains('leftSide')?x:innerWidth-x;
   const edge=menu.classList.contains('edgeOnly');
   if(edge&&offset<=44)menu.classList.remove('edgeOnly');
   if(!edge&&offset>menu.offsetWidth+20)menu.classList.add('edgeOnly')
  }
  const point=locate(x,y);
  const can=ReelDrop.hover(point?.el,deskTree.pinItem(drag.uid),point?.to);
  if(drag.last?.el!==point?.el||drag.last?.after!==point?.after){
   clearMarkers();
   if(can&&point&&point.el!==drag.source)point.el.classList.add(point.anchor?(point.after?'dropRight':'dropLeft'):'pinTarget');
   drag.last=point
  }
  const left=x>innerWidth-235?x-215:x+16;
  ghost.style.transform='translate3d('+Math.max(2,left)+'px,'+Math.max(4,Math.min(innerHeight-59,y-62))+'px,0)';
  const n=drag.labels.get(point?.to);
  ghost.querySelector('small').textContent=n?(point.anchor?(point.after?'插到后面':'插到前面')+' · '+n:'移至「'+n+'」'):'拖到卡片或分支';
  if(scrollRAF)return;
  const sc=document.elementFromPoint(x,y)?.closest('.destContent,.sheetScroll,.branches,#thoughtMap:has(.whole)')||document.scrollingElement;
  if(!sc)return;
  const r=sc===document.scrollingElement?{top:66,bottom:innerHeight}:sc.getBoundingClientRect();
  const dy=y<r.top+9?-9:y>r.bottom-9?9:0;
  if(!dy)return;
  scrollRAF=requestAnimationFrame(()=>{
   scrollRAF=0;
   if(!drag?.ghost)return;
   const before=sc.scrollTop;sc.scrollTop+=dy;if(sc.scrollTop!==before)mark()
  })
 }
 function down(e){
  if(e.button||e.isPrimary===false||doc.open)return;
  skip=null;
  if(record&&!e.target.closest('.pinDestinations'))stop();
  const source=e.target.closest('.pinCard');
  if(!source||e.target.closest('[data-pinact]'))return;
  const v=deskTree.branchView();
  if(v.editing||v.locked||source.dataset.book!==v.id)return;
  drag={book:v.id,uid:source.dataset.uid,from:source.dataset.from,source,id:e.pointerId,x:e.clientX,y:e.clientY,labels:new Map(nodes(v).map(n=>[n.key,n.label]))}
 }
 function move(e){
  if(!drag||e.pointerId!==drag.id)return;
  if(!drag.ghost){
   if(Math.hypot(e.clientX-drag.x,e.clientY-drag.y)<7)return;
   endPreview();
   drag.source.setPointerCapture(e.pointerId);drag.source.classList.add('pinSending');
   document.body.classList.add('pinMoving');
   const el=document.createElement('div');el.id='pinGhost';
   el.innerHTML='<b>'+esc(drag.source.querySelector('.pinCaption strong').textContent)+'</b><small></small>';
   document.body.append(el);drag.ghost=el;
   const r=document.querySelector('.map-viewport')?.getBoundingClientRect();
   if(!r||r.top<61||r.bottom>innerHeight||document.querySelector('jmexpander[aria-expanded=false]')){
    const menu=targetMenu();drag.menu=menu;menu.classList.add('edgeOnly');menu.classList.toggle('leftSide',drag.x>innerWidth*.55)
   }
  }
  e.preventDefault();drag.x=e.clientX;drag.y=e.clientY;mark()
 }
 function finish(e){
  if(!drag||e.pointerId!==drag.id)return;
  const d=drag;
  if(!d.ghost){drag=null;return}
  const end=e.type==='pointerup'?locate(e.clientX,e.clientY):null;
  skip=e.pointerId;stop();
  if(end)alter({book:d.book,from:d.from,uid:d.uid,to:end.to,anchor:end.anchor,after:end.after})
 }
 document.addEventListener('pointerdown',down,true);
 document.addEventListener('pointermove',move,true);
 document.addEventListener('dragstart',e=>{if(e.target.closest('.pinCard'))e.preventDefault()},true);
 for(const name of ['pointerup','pointercancel','lostpointercapture'])document.addEventListener(name,finish,true);
 document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&(drag?.ghost||record)){
   e.preventDefault();e.stopImmediatePropagation();if(drag)skip=drag.id;stop()
  }
 },true);
 document.addEventListener('click',e=>{
  if(skip!=null&&e.detail&&e.pointerId===skip){skip=null;e.stopImmediatePropagation();e.preventDefault();return}
  if(doc.open)return;

  const b=e.target.closest('button');if(!b)return;
  if(b.matches('.pinCard [data-open]')){
   const v=deskTree.branchView(),from=b.closest('.pinCard').dataset.from;
   const node=nodes(v).find(n=>n.key===from);
   if(node&&v.selected!==from&&deskTree.showBranch(node.step,from)){deskTree.drawSelection();follow();workShelf.sync()}
  }
  if(b.matches('[data-pinact],[data-pin-to],[data-view-leaf],[data-sheet-close],[data-show-picks],.notesJump')){
   e.preventDefault();e.stopImmediatePropagation();
   if(b.matches('[data-sheet-close]')||(visible()&&b.matches('.notesJump')))close(true);
   else if(b.matches('[data-show-picks]'))showPicks();
   else if(b.matches('[data-pinact]'))action(b);
   else if(b.matches('[data-pin-to]')){const op=record;stop();if(op)alter({...op,to:b.dataset.pinTo})}
   else open(b.dataset.viewLeaf,b.matches('[data-view-leaf]'));
   return
  }
  if(visible()&&b.closest('#branchSheet')&&b.matches('[data-go],[data-tree]'))close()
 },true);
 window.addEventListener('blur',stop);document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
 return {open,close,follow,paintPins,stop,busy:()=>!!drag||!!record,visible,refresh:repaint}
})();

