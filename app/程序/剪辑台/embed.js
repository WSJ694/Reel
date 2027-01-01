// Runs in the editor origin. No access to the Reel host, filesystem, or window bridge.
(()=>{
 const $=q=>document.querySelector(q);
 const manager='[class*="_dialog_1t1xc_"]';
 let last='',ready=false;
 const send=(type,more={})=>{
   const msg={from:'reel-editor-v1',type,...more};
   if(parent===window&&window.webkit?.messageHandlers?.cut)window.webkit.messageHandlers.cut.postMessage(JSON.stringify(msg));
   else parent.postMessage(msg,'*');
 };


 function inspect(){
   const root=$(manager);
   const project=(location.pathname.match(/^\/projects\/([^/]+)/)||[])[1]||'';
   const key=project+'|'+!!root;
   if(key!==last && (root||project)){
     last=key;
     send('view',{project,browser:!!root});
   }
   const main=document.querySelector('main[class*="_main_1t1xc_"]');
   if(main&&root){
     for(const b of main.querySelectorAll('button'))if(/^(新建项目|New project)$/i.test(b.textContent.trim()))b.hidden=true;
     const starts=main.querySelector('[class*="_starts_"]');
     if(starts&&starts.children.length>=3){
       const open=starts.children[1];
       if(!starts.classList.contains('rcWelcome')){
         starts.classList.add('rcWelcome');
         const box=document.createElement('div');box.className='rcIntro';
         box.innerHTML='<div class="rcKicker"><i></i>本地时间线</div><h1>工程列表</h1><p>双击下方工程即可继续编辑。其他工程可从含有 film.html 的文件夹载入。</p>';
         starts.prepend(box);
         open.classList.add('rcOpen');
         open.title='选择已有 film.html 的工程文件夹';
         open.setAttribute('aria-label','从文件夹载入');
       }
     }
     const heading=main.querySelector('[class*="_listTitle_"]');
     if(heading)heading.setAttribute('aria-label','本地工程');
   }
   if(!ready&&(root?.querySelector('main .rcWelcome')||(project&&document.querySelector('[aria-label="切换项目"],[aria-label="Switch project"],button[title="播放"],button[title="Play"]')))){
     ready=true;send('ready',{project,browser:!!root});
   }
 }
 let queued=false;
 const update=()=>{if(!queued){queued=true;requestAnimationFrame(()=>{queued=false;inspect()})}};
 new MutationObserver(update).observe(document.body,{childList:true,subtree:true});
 window.addEventListener('popstate',update);
 window.addEventListener('message',e=>{
   if(e.source!==parent||e.data?.from!=='reel-host-v1')return;
   const op=e.data.type;
   if(op==='hide'){
     const pause=$('button[aria-label="暂停"],button[title="暂停"],button[aria-label="Pause"],button[title="Pause"]');
     if(pause)pause.click();
     for(const media of document.querySelectorAll('video,audio'))if(!media.paused)media.pause();
   }else if(op==='library'){
     const btn=$('button[aria-label="切换项目"],button[aria-label="Switch project"],button[title="切换项目"],button[title="Switch project"]');
     const list=()=>[...document.querySelectorAll('button,[role=menuitem]')].find(n=>/^(全部项目|All projects)/i.test(n.textContent.trim())&&n.offsetWidth);
     const b=list();
     if(b)b.click();
     else if(btn){btn.click();requestAnimationFrame(()=>{list()?.click()})}
   }else if(op==='ping')send('pong');
 });
 for(const event of ['pointerdown','input','keydown','drop'])window.addEventListener(event,()=>send('activity'),true);
 window.addEventListener('keydown',e=>{
   if((e.ctrlKey||e.metaKey)&&e.altKey&&e.code==='KeyE'){e.preventDefault();send('back')}
 },true);
 inspect();
})();
