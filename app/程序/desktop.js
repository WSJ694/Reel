(()=>{
 const init=window.__fdInit,local=init.personal,owner=init.owner;
 let next=0;
 const waiting=new Map();
 function call(op,data=null){
  return new Promise((resolve,reject)=>{
   const serial=++next;
   waiting.set(serial,{resolve,reject});
   chrome.webview.postMessage({serial,op,data})
  })
 }
 chrome.webview.addEventListener('message',({data:m})=>{
  const job=waiting.get(m.serial);if(!job)return;
  waiting.delete(m.serial);
  if(m.error||m.result?.error)job.reject(new Error(m.error||m.result.error));
  else job.resolve(m.result)
 });
 const files=init.files;
 const fd=window.FrameDesk={local,owner,call,files,assets:init.assets,previews:init.previews,
  exportNotes:async(title,text)=>{
   try{if(await call('notes',{title,text}))notify('制作思路已保存。')}catch(e){notify(e.message)}
  },
  close:async()=>{
   try{
    const saved=await deskTree.finish();
    if(saved)chrome.webview.postMessage({serial:++next,op:'flushed'})
   }catch{}
  }
 };
 const el=q=>document.querySelector(q);
 function notify(text){
  let b=el('#fdNotice');if(!b){b=document.createElement('div');b.id='fdNotice';b.setAttribute('role','status');document.body.append(b)}
  b.textContent=text;b.hidden=false;clearTimeout(notify.timer);notify.timer=setTimeout(()=>b.hidden=true,4300)
 }
 function sync(list){
  for(let i=all.length-1;i>=0;i--)if(all[i].userFile)all.splice(i,1);
  files.splice(0,files.length,...list);
  for(const x of files){
   x.i=all.length;x.uid=x.g+'|'+x.id;x.txt=[x.t,x.cat,x.g,x.d].join(' ').toLowerCase();all.push(x)
  }
  deskTree.reindex()
 }
 async function command(act){
  try{
   if(act==='import'){
    const result=await call('import');if(!result)return;
    sync(result.items);go('我的素材');notify(result.count?'已加入 '+result.count+' 项素材，原件保留在原位置。':'这些素材已在库中。')
   }else if(act==='remove'){
    const it=shown;if(!it?.userFile)return;
    if(!window.confirm('从素材列表移除“'+it.t+'”？原文件将保留。'))return;
    const result=await call('remove',it.id);doc.close();sync(result.items);render();notify('已移出列表，原文件保留。')
   }else if(act==='take'){
    const x=shown;if(!x?.takeable||fd.taking)return;
    fd.taking=true;try{
      const dest=await call('take',{g:x.g,id:x.id});if(dest)notify('副本已保存在 '+dest)
    }finally{fd.taking=false}
   }else if(act==='help')el('#keyHelp').click();
   else if(act==='library')go('我的素材');
   else if(act==='info')el('#fdAbout').showModal();
   else if(['files','settings','samples','workspace'].includes(act))await call(act)
  }catch(e){notify(e.message)}
 }
 const glyph={
  menu:'M4 6h16M4 12h16M4 18h16',
  import:'M12 3v12m-5-5 5 5 5-5M4 14v5a2 2 0 002 2h12a2 2 0 002-2v-5',
  workspace:'M3 8h18v12H3zM8 8V4h8v4M3 12h18M10 12v2h4v-2',library:'M3 5h18v14H3zM3 15l5-5 5 5 3-3 5 5M15 8h1',
  files:'M3 6a2 2 0 012-2h5l2 3h7a2 2 0 012 2v10H3z',
  samples:'M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z',
  help:'M2 5h20v14H2zM6 10h1m3 0h1m3 0h1m3 0h.2M8 15h8',
  info:'M12 3a9 9 0 100 18 9 9 0 100-18M12 11v5m0-9v.2'
 };
 const svg=k=>'<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+glyph[k]+'"/></svg>';
 document.addEventListener('DOMContentLoaded',()=>{
  const brand=el('.brand'),key=el('#keyHelp');
  const logo='<img class="fdIcon" alt="" src="'+fd.assets+'framedesk.png">';
  brand.querySelector('svg')?.remove();brand.insertAdjacentHTML('afterbegin',logo);
  const links=[['import','导入图片或视频'],['library','我的素材'],['files','打开总技能目录'],['workspace','我的工作区'],...(owner?[['samples','打开独立版']]:[]),['help','键盘快捷键'],['info','关于软件']];
  key.style.display='none';
  key.insertAdjacentHTML('afterend','<button id="fdMenuBtn" title="软件菜单 · 导入素材与工作区" aria-haspopup="true" aria-expanded="false" aria-label="软件菜单">'+svg('menu')+'</button><section hidden id="fdMenu"><div>'+logo+'<span>Reel<small>'+(owner?'本机工作台':'四库完整版')+'　2.1.7 · 剪辑台</small></span></div>'+links.map(([k,t])=>'<button data-fd="'+k+'">'+svg(k)+t+'</button>').join('')+'</section>');
  const about=document.createElement('dialog');about.id='fdAbout';
  about.innerHTML=logo+'<h2>Reel</h2><p>'+(init.platform==='darwin'?'macOS':'Windows')+' 桌面版　2.1.7 · 剪辑台</p><p>灵感库 363 项　·　效果与转场 328 项<br>MotionFace 110 项　·　E 盘源码库 282 项<br>72 个独立组件（含 2 个动作样稿）<br>52 项制作要求　·　58 项配套技能</p><p>'+(owner?'已连接本机总技能，原有笔记和项目继续使用。':'你的导入素材、选材、笔记和助手连接保存在自己的电脑上。')+'</p><p>源工程与预览可用范围请看各条目说明。</p><button data-fd="settings">第三方许可</button><button id="fdClose">知道了</button>';
  document.body.append(about);
  el('#fdClose').onclick=()=>about.close();
  const button=el('#fdMenuBtn'),menu=el('#fdMenu');
  function show(on){menu.hidden=!on;button.setAttribute('aria-expanded',String(on))}
  button.onclick=e=>{e.stopPropagation();closeMenus();show(menu.hidden)};
  document.addEventListener('pointerdown',e=>{if(!e.target.closest('#fdMenu,#fdMenuBtn'))show(false)},true);
  document.addEventListener('keydown',e=>{if(!menu.hidden&&e.key==='Escape'){show(false);button.focus();e.stopImmediatePropagation()}},true);
  document.addEventListener('click',e=>{
   const b=e.target.closest('[data-fd]');if(!b)return;
   e.preventDefault();e.stopImmediatePropagation();show(false);command(b.dataset.fd)
  },true);
  function tools(){
   if(active===home&&!query){
    const h=el('.shelf-heading');
    if(h&&!h.querySelector('.fdTools'))h.insertAdjacentHTML('beforeend','<span class="fdTools"><button data-fd="import">'+svg('import')+'导入素材</button></span>')
   }else if(active==='我的素材'&&!query){
    const h=el('.hrow');if(h&&!h.querySelector('.fdTools'))h.insertAdjacentHTML('beforeend','<span class="fdTools"><button data-fd="import">'+svg('import')+'导入素材</button></span>');
    const empty=el('.shelfEmpty');
    if(empty&&!empty.dataset.fdEmpty){empty.dataset.fdEmpty='1';empty.innerHTML='<h3>把喜欢的素材放进来</h3><p>选择本机图片和视频，就可以预览、收藏或拖到思路树。</p><button data-fd="import" class="primary">选择文件</button>'}
   }
   const controls=el('#inside .actions');
   if(controls&&shown?.userFile&&!controls.querySelector('[data-fd]'))controls.insertAdjacentHTML('beforeend','<button class="ghost" data-fd="remove">从库中移除</button>')
  }
  for(const target of [el('#page'),el('#inside')])new MutationObserver(tools).observe(target,{childList:true});
  tools();

  if(!local)document.documentElement.classList.add('fdShared');
  const signature=list=>JSON.stringify(list.map(x=>[x.id,x.img,x.video,x.s]));
  const before=signature(files);
  call('materials').then(latest=>{
   if(before===signature(files)&&before!==signature(latest)){sync(latest);render()}
  }).catch(e=>notify(e.message))
 })
})();
