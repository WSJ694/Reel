/* Reel · 剪辑台。原生编辑器只在首次打开时启动，返回工作台保留播放头。 */
(()=>{
'use strict';
const mount=()=>{
 if(!window.FrameDesk?.call||document.getElementById('cutRoom'))return;
 const Q=s=>document.querySelector(s);
 const svg=(d,size=17)=>'<svg aria-hidden="true" width="'+size+'" height="'+size+'" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8"><path d="'+d+'"/></svg>';
 const glyph=svg('M3 5h8v5H3zM14 5h7v5h-7zM3 14h5v5H3zM11 14h10v5H11z');
 const native=window.ReelMacCut,mac=!!native||/Mac/.test(navigator.platform),keys=mac?'⌘ + ⌥ + E':'Ctrl + Alt + E';
 const layer=document.createElement('dialog');
 layer.id='cutRoom';layer.setAttribute('aria-label','剪辑台');
 layer.innerHTML='<div class="rcTop"><button id="cutBack" title="回到工作台 · '+keys+'">'+svg('M20 12H4m6-6-6 6 6 6')+'工作台</button><b>剪辑台</b><span class="rcCredit">基于 OpenFilm</span><button id="cutLibrary" title="查看工程列表，或从文件夹载入其他工程" hidden>工程列表</button><div class="rcGap"></div><span id="cutState" role="status"><i></i><span>准备就绪</span></span><button id="cutFocus" hidden>回到本期</button><button id="cutHold" hidden></button><button id="cutInfo" aria-label="剪辑台说明" aria-expanded="false">'+svg('M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M10.7 11H12v5h1.4M12 7.2v.3',19)+'</button></div><section id="cutGuide" hidden><b>本地剪辑 · OpenFilm 0.6.4</b><p>没有本期工程时进入自由剪辑，内容单独保存在本机，不会当作本期选材。载入其他工程请点「工程列表」。</p><p>确认开工和画幅后，本期工程会自动接入。你可以拖动片段、分割或微调参数，改动直接保存在本地工程里。</p><p>想先改完再交给 AI，可以暂停本期写入。此开关只限制 Reel 的时间线写入工具。重新允许后，AI 须读取最新版本。</p><p>切回工作台会保留编辑位置。这里的预览和快速导出不能替代正式交付验收。</p><small>采用 OpenFilm 的 MIT 许可代码，由 Reel 独立集成。</small></section><div class="rcStage"><div id="cutCover"><div><i></i><b>正在打开剪辑台</b><span>在本机加载编辑器</span><button hidden>重新连接</button></div></div></div>';
 document.body.append(layer);
 const back=Q('#cutBack'),guide=Q('#cutGuide'),info=Q('#cutInfo'),focus=Q('#cutFocus'),hold=Q('#cutHold'),cover=Q('#cutCover'),label=Q('#cutState span');
 const library=Q('#cutLibrary');
 const api=(action,extra={})=>FrameDesk.call('materials',{kind:'reel-studio',action,...extra});
 let scratchEdited=false,idleSince=0,frame,origin='',state={},project='',browser=false,session=0,pending=false,checking=false,ready=false,timer,heartbeat=0,lastFocus;
 const isBound=()=>!!state.active&&!!project&&project===state.target&&!browser;
 const isScratch=()=>!!project&&project===state.scratch&&!browser;
 const post=type=>{if(native)native.send(type);else if(frame&&origin)frame.contentWindow?.postMessage({from:'reel-host-v1',type},origin)};
 function layout(){
   if(!native)return;
   native.layout(!!(layer.open&&ready&&guide.hidden),Math.ceil(layer.querySelector('.rcTop').getBoundingClientRect().height))
 }
 if(native)new ResizeObserver(layout).observe(layer.querySelector('.rcTop'));
 function status(){
  const bound=isBound();
  hold.hidden=!bound||!ready;focus.hidden=(!state.active&&!browser&&!state.scratch)||bound||!ready||(!state.active&&isScratch());
  focus.textContent=state.active?'回到本期':'自由剪辑';
  library.hidden=!ready||browser;
  hold.textContent=state.paused?'允许 AI 写入':'暂停 AI 写入';
  hold.title=state.paused?'恢复本期时间线写入，AI 必须先重读最新版本':'保留手动编辑，暂时拒绝 Reel 的 AI 时间线提交';
  label.textContent=!ready?'正在连接':bound?(state.paused?'AI 写入已暂停':'本期同步中')+' · '+state.ratio:state.warning?'本期关联待核对':browser?'工程列表':isScratch()?'自由剪辑 · 本地保存':project?'独立工程':'本期已就绪';
  label.title=state.warning||(bound?state.name:'');
  label.parentNode.dataset.kind=!ready||state.warning||bound&&state.paused?'wait':bound?'live':'idle';
 }
 function showGuide(on){guide.hidden=!on;info.setAttribute('aria-expanded',String(on));layout()}
 function close(){
  if(!layer.open)return;
  showGuide(false);post('hide');layer.close();layout();document.documentElement.classList.remove('rcWithin');
  (lastFocus?.isConnected?lastFocus:Q('#cutOpen'))?.focus({preventScroll:true})
 }
 function problem(message){
  clearTimeout(timer);ready=false;pending=false;status();label.textContent='连接中断';layout();
  cover.hidden=false;cover.dataset.mode='error';cover.querySelector('b').textContent='剪辑台暂时不可用';
  cover.querySelector('span').textContent=message;
  cover.querySelector('button').hidden=false;
 }
 async function connect(){
  if(pending)return;
  pending=true;ready=false;showGuide(false);status();
  const turn=++session;
  cover.hidden=false;cover.dataset.mode='loading';cover.querySelector('b').textContent='正在打开剪辑台';
  cover.querySelector('span').textContent='在本机加载编辑器';cover.querySelector('button').hidden=true;
  try{
   const reply=await api('open');
   if(turn!==session)return;
   const u=new URL(reply.url);
   if(u.protocol!=='http:'||u.hostname!=='127.0.0.1'||!u.port||u.username||u.password)throw Error('本地剪辑地址无效。');
   delete reply.url;origin=u.origin;state=reply;
   if(native){frame=null;project='';browser=false;scratchEdited=false;idleSince=0;native.load(u.href,turn)}
   else{
   frame?.remove();frame=document.createElement('iframe');frame.title='OpenFilm 本地剪辑台';frame.referrerPolicy='no-referrer';
   frame.setAttribute('sandbox','allow-scripts allow-same-origin allow-downloads allow-modals allow-forms');
   frame.setAttribute('allow','fullscreen; clipboard-read; clipboard-write');frame.src=u.href;
   layer.querySelector('.rcStage').append(frame);project='';browser=false;scratchEdited=false;idleSince=0;
   }
   timer=setTimeout(()=>{if(turn===session&&!ready)problem('本地编辑器未响应。请重试，工程文件仍在本机。')},26000)
  }catch(err){problem(err.message)}
 }
 function editorMessage(m){
  if(m?.from!=='reel-editor-v1')return;
  if(m.type==='unavailable'){problem('本机剪辑页面无法打开，请重新连接。');return}
  if(m.type==='back'){close();return}
  if(m.type==='pong'){heartbeat=0;return}
  if(m.type==='activity'){idleSince=Date.now();if(isScratch()||isBound())scratchEdited=true;return}
  if(m.type==='home'){connect();return}
  if(m.type!=='ready'&&m.type!=='view')return;
  const id=String(m.project||'');
  if(id!==project){scratchEdited=false;idleSince=0}
  project=id;browser=!!m.browser;
  if(m.type==='ready'){
   clearTimeout(timer);cover.hidden=true;ready=true;pending=false;heartbeat=0;
   layout();if(layer.open)frame?.focus({preventScroll:true})
  }
  status();
 }
 if(native)native.receive=(turn,m)=>{if(turn===session)editorMessage(m)};
 else window.addEventListener('message',e=>{
  if(frame&&e.source===frame.contentWindow&&e.origin===origin)editorMessage(e.data)
 });
 async function check(){
  if(!layer.open||pending||checking||!ready)return;
  checking=true;
  const initial=session;
  try{
   const x=await api('status');
   if(initial!==session||!layer.open)return;
   if(!x.alive)throw Error('剪辑引擎已退出，重新连接可恢复本期工程。');
   if(++heartbeat>6&&!document.hidden)throw Error('预览页没有回应，请重新连接。');
   post('ping');
   const normal=isBound()||isScratch()||!!(project&&project===state.target);
   state=x;status();
   if(normal&&x.active&&!x.target&&!scratchEdited&&Date.now()-idleSince>3500)await connect()
  }catch(err){problem(err.message)}
  finally{checking=false}
 }
 function open(){
  if(layer.open)return;
  lastFocus=document.activeElement;
  if(typeof closeMenus==='function')closeMenus();
  document.documentElement.classList.add('rcWithin');
  layer.showModal();heartbeat=0;
  if((native||frame)&&ready&&!browser){layout();check();frame?.focus({preventScroll:true})}else connect();
 }
 back.onclick=close;
 library.onclick=()=>post('library');
 focus.onclick=()=>{if(!project||!idleSince||Date.now()-idleSince>2500||confirm('确认当前编辑已保存并切换时间线？'))connect()};
 hold.onclick=async()=>{
  if(hold.disabled||!isBound())return;
  hold.disabled=true;
  try{state=await api('pause',{key:state.active,value:!state.paused});status()}
  catch(err){label.textContent=err.message}
  finally{hold.disabled=false}
 };
 info.onclick=()=>showGuide(guide.hidden);
 layer.addEventListener('focusout',()=>setTimeout(()=>{if(!guide.contains(document.activeElement)&&document.activeElement!==info)showGuide(false)},0));
 layer.addEventListener('cancel',e=>{e.preventDefault();if(!guide.hidden)showGuide(false);else close()});
 cover.querySelector('button').onclick=()=>connect();
 function add(){
  const nav=Q('body>aside nav'),first=nav?.querySelector(':scope>button[data-go]');
  if(!first||Q('#cutOpen'))return;
  const btn=document.createElement('button');btn.id='cutOpen';btn.type='button';btn.setAttribute('aria-label','剪辑台');
  btn.title='剪辑台 · '+keys;btn.innerHTML=glyph+'<strong>剪辑台</strong>';
  btn.onclick=e=>{e.preventDefault();e.stopPropagation();open()};first.after(btn);
 }
 add();
 const nav=Q('body>aside nav');
 if(nav)new MutationObserver(add).observe(nav,{childList:true});
 document.addEventListener('keydown',e=>{
  if(e.defaultPrevented)return;
  if((e.ctrlKey||e.metaKey)&&e.altKey&&e.code==='KeyE'&&!e.repeat){
   if(!layer.open&&Q('dialog[open]'))return;
   e.preventDefault();e.stopImmediatePropagation();layer.open?close():open();return
  }
  if(layer.open)e.stopImmediatePropagation()
 },true);
 setInterval(()=>{if(!document.hidden&&layer.open)check()},1700);
 document.addEventListener('visibilitychange',()=>{heartbeat=0;if(!document.hidden)check()});
};
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',mount);else mount()
})();
