/* 桌面本机入口。所有控制仅发给工作台本机助手。 */
(()=>{
const profiles=[
 ['codex','Codex','本机全局规则','现有总技能随新会话加载，无需再次安装。'],
 ['deepseek','DeepSeek','Harness · 本机全局规则','连接 Harness 的规则文件与技能目录。'],
 ['doubao','豆包','豆包工作 · 默认工作区','仅限工作模式，自动调用取决于客户端。'],
 ['claude','Claude','Claude Code · 本机全局规则','新的视频任务会先查阅总技能。'],
 ['antigravity','Antigravity','反重力 · Gemini 本机全局规则','写入 GEMINI.md 和全局技能目录。']
];
if(!FrameDesk.owner)profiles[0][3]='连接本机 Codex 的全局规则和技能目录。';
const picture=id=>'<img aria-hidden="true" alt="" class="ap-'+id+'" src="'+FrameDesk.assets+'assistants/'+id+'.svg" draggable="false">';
const entry=document.createElement('button');
entry.id='linkApps';entry.type='button';entry.title='连接助手 · Reel';
entry.setAttribute('aria-label','连接助手，Codex、DeepSeek、豆包、Claude、Antigravity');entry.setAttribute('aria-haspopup','dialog');
entry.innerHTML='<span class="ap-cluster">'+profiles.map(p=>picture(p[0])).join('')+'</span><strong>连接助手</strong>';
document.getElementById('keyHelp').before(entry);
const dlg=document.createElement('dialog');dlg.id='appLinkPane';dlg.setAttribute('aria-labelledby','ap-title');
dlg.innerHTML='<div class="ap-head"><h2 id="ap-title">连接助手</h2><button id="apReload" type="button"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 11a8 8 0 1 0-2 6m2-13v7h-7"/></svg>重新检测</button><button id="apExit" aria-label="关闭" autofocus><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>'+
'<p class="ap-deck">新视频对话先读制作要求和当前选材。这里显示本机入口及输出进度，不代表账号登录或模型已理解。</p>'+
'<div class="ap-grid">'+profiles.map(([id,title,sub,desc])=>
 '<article class="ap-tile" data-client="'+id+'"><div class="ap-identity">'+picture(id)+'<div><h3>'+title+'</h3><span>'+sub+'</span></div></div>'+
 '<div class="ap-actions"><span class="ap-state">正在检测</span><button class="ap-enable" disabled>连接</button></div>'+
 '<p class="ap-info">'+desc+'</p></article>').join('')+
 '<article class="ap-tile ap-others"><div class="ap-identity"><div class="ap-other-icon"><svg viewBox="0 0 24 24"><path d="M4 9V5a1 1 0 011-1h4m6 0h4a1 1 0 011 1v4m0 6v4a1 1 0 01-1 1h-4m-6 0H5a1 1 0 01-1-1v-4M7.5 12h9M12 7.5v9"/></svg></div><div><h3>其他助手</h3><span>支持读取本地文件的客户端</span></div></div><div class="ap-actions"><span class="ap-state">手动接入</span><button id="apCopy">复制规则</button></div><p class="ap-info">将规则粘贴到该助手的常驻指令中。</p></article></div>'+
 '<div class="ap-msg" role="status" aria-live="polite"></div>'+
 '<div class="ap-bottom"><div class="ap-meter"><i></i><span>本地工作台</span></div><button id="apMore" aria-expanded="false" aria-controls="apHelp">使用说明 <svg viewBox="0 0 24 24"><path d="m6 9 6 6 6-6"/></svg></button></div>'+
 '<div id="apHelp" hidden><p>仅修改对应助手的本地技能和规则，保留原有内容。断开只移除本工作台添加的部分。图标由 Reel 绘制，名称只说明对应客户端。Reel 与各服务独立。</p><p>入口已配置表示本地规则已写入并回读，使用其他视频规则时可在 Codex 专用工作区内单独连接。实际使用时，新开视频对话，按客户端提示允许访问本机文件。豆包请在“工作”默认工作区启用技能。普通网页聊天不在连接范围内。</p><p>工作台只记录规则输出的时间与段数，不保存聊天。输出完整也不等于模型已经理解。使用助手时，模型可能收到它所读取的内容。不能访问本机文件的助手无法自动读取。</p></div>';
document.body.append(dlg);
const el=q=>dlg.querySelector(q),msg=el('.ap-msg');
let pending=false,info=null;
const say=(s,bad=false)=>{msg.textContent=s;msg.classList.toggle('ap-bad',bad)};
function render(){
 for(const [id,name,,desc] of profiles){
  const card=el('[data-client="'+id+'"]'),res=info?.clients?.find(c=>c.id===id);
  const on=res?.state==='on',err=res?.state==='error',button=card.querySelector('button');
  card.dataset.state=res?.state||'unknown';
  const ready=res?.output;
  const label=on?(res.stale?'资料已变更':ready?(ready.done===ready.total?'本版已输出':'分段输出中'):'入口已配置'):err?'需检查':res?'未连接':'未检测';
  card.querySelector('.ap-state').textContent=label;
  if(id==='codex'&&res?.scoped)card.querySelector('.ap-identity span').textContent='Reel 独立工作区';
  card.dataset.progress=on&&ready&&ready.done===ready.total?'done':on&&ready?'partial':res?.stale?'stale':'idle';
  const act=res?.canRemove?'disconnect':on||err||!res?'status':'connect';
  button.dataset.action=act;button.textContent=act==='disconnect'?'断开':act==='connect'?(res?.scoped?'配置独立入口':'连接'):on?'核对入口':'重新检测';
  button.setAttribute('aria-label',name+' '+button.textContent);
  button.disabled=pending||!res;
  const out=res?.output;
  const extra=out?'本地已输出 '+out.done+' / '+out.total+' 段 · '+out.time:res?.stale?'选材或要求已更新，下一次新对话须重新读取。':on?(id==='doubao'?'打开豆包工作，用本地电脑新建任务。':'暂无输出记录。只读会话可能无法回写进度。'):res?.scoped?'检测到原有视频规则，另设目录，保留原配置。':desc;
  const hint=card.querySelector('.ap-info');hint.textContent=res?.note||extra;
  if(res?.scoped&&on){
   const open=document.createElement('button');open.type='button';open.className='reelFolder';open.textContent='打开专用工作区 ↗';
   open.onclick=async()=>{try{await FrameDesk.call('reelWorkspace');say('在 Codex 中打开这个目录，新视频对话使用分享版。其他目录仍用原设置。')}catch{say('请核对专用工作区目录是否存在。',true)}};
   hint.append(document.createElement('br'),open)
  }
  const meter=card.querySelector('.reelMeter')||document.createElement('i');
  meter.className='reelMeter';meter.setAttribute('aria-hidden','true');
  meter.style.setProperty('--progress',out&&out.total?Math.max(0,Math.min(100,out.done*100/out.total))+'%':'0%');
  card.append(meter)
 }
 const n=info?.clients?.filter(c=>c.state==='on').length;
 el('.ap-meter span').textContent=info?n+' / '+profiles.length+' 个本机入口已就绪  ·  '+info.count+(FrameDesk.local?' 项制作要求':' 份本机文档'):'等待本机助手';
 el('.ap-meter').classList.toggle('ap-live',!!info);
 el('#apReload').disabled=pending;
}
async function run(action='status',id=null,quiet=false){
 if(pending)return;if(!quiet){pending=true;render()}
 const profile=profiles.find(p=>p[0]===id);
 const focus=profile?el('[data-client="'+id+'"] button'):null;
 if(focus)focus.textContent=action==='disconnect'?'断开中…':action==='connect'?'连接中…':'检测中…';
 if(!quiet)say(action==='status'?'正在核对本地入口…':'正在核对本地配置…');
 try{
  const result=await FrameDesk.call('assistants',id?{action,id}:{action});
  if(!result.clients){info=null;say(result.error||'未能核实入口。',true);return}
  if(quiet&&(!dlg.open||pending||JSON.stringify(info)===JSON.stringify(result)))return;
  info=result;
  if(quiet){render();return}
  const res=info.clients.find(c=>c.id===id);
  if(action==='connect'&&res?.scoped&&res.state==='on'){
   say('专用入口已配置。在 Codex 中打开「Reel 工作区」，从该目录开始新对话。')
  }else if(action==='status'){
   say(profile?profile[1]+(res?.state==='on'?' 已核验本机入口。':' 当前未连通，请核对卡片说明。'):'连接仅设置本机入口。新对话读取的内容可能发送给对应的模型服务。',!!profile&&res?.state!=='on');
  }else{
   const ok=res?.state===(action==='disconnect'?'off':'on');
   say(profile[1]+' · '+(result.note||'请核查配置。')+(ok&&id==='doubao'&&action==='connect'?' 在豆包工作里核对启用状态。':''),!ok)
  }
 }catch{if(!quiet){info=null;say('暂时未能读到本机助手配置，请重试。',true)}}
 finally{if(!quiet){pending=false;render()}}
}
if(!FrameDesk.local){el('.ap-deck').textContent='新视频对话读取本机制作要求和思路树，每次明确开工前重读开场五秒。';el('#apHelp').lastElementChild.textContent='连接只写入本机文档的读取规则，不调用模型。客户端需要拥有文件访问权限。工作台无法确认其他模型实际读完了哪些内容。'}
entry.onclick=e=>{e.stopPropagation();endPreview();closeMenus();dlg.showModal();run()};
el('#apExit').onclick=()=>dlg.close();
el('#apReload').onclick=()=>run();
let refreshJob=0;
dlg.addEventListener('close',()=>{clearInterval(refreshJob);refreshJob=0});
const auto=()=>{if(dlg.open&&!pending&&!document.hidden&&info?.clients?.some(x=>x.state==='on'))run('status',null,true)};
window.addEventListener('focus',auto);
entry.addEventListener('click',()=>{clearInterval(refreshJob);refreshJob=setInterval(auto,6500)});

dlg.addEventListener('close',()=>entry.focus({preventScroll:true}));
dlg.addEventListener('click',e=>{
 e.stopPropagation();
 if(e.target===dlg){const b=dlg.getBoundingClientRect();if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)dlg.close();return}
 const btn=e.target.closest('.ap-enable');if(btn)run(btn.dataset.action,btn.closest('article').dataset.client)
});
dlg.addEventListener('keydown',e=>e.stopPropagation());
el('#apMore').onclick=e=>{const h=el('#apHelp');h.hidden=!h.hidden;e.currentTarget.setAttribute('aria-expanded',String(!h.hidden));if(!h.hidden)h.scrollIntoView({block:'nearest'})};
el('#apCopy').onclick=async()=>{
 const t=!FrameDesk.owner?info?.rule:!FrameDesk.local?'新视频对话先用本地文件工具读取 %LOCALAPPDATA%/FrameDesk/Shared 下的制作要求.md、开场五秒.md 和思路树.md，每次开工重读开场五秒，用户未明确制作或未确认画幅不开工。':'仅对视频相关的新会话，先运行 python -B -X utf8 "$HOME/Desktop/视频制作总技能/scripts/session_read.py" --part 1，按末尾提示读完所有段。每次开工、续做和返工先调用 python -B -X utf8 "$HOME/Desktop/视频制作总技能/scripts/guide.py" opening，重读开场五秒。未明确要求做片或未确认本期画幅不开工。不猜测、不上传私密资料，不能读取就说明原因。';
 if(!t){say('请先检测本机文档。',true);return}
 try{await navigator.clipboard.writeText(t);el('#apCopy').textContent='已复制';setTimeout(()=>el('#apCopy').textContent='复制规则',2300)}
 catch{el('#apHelp').hidden=false;el('#apMore').setAttribute('aria-expanded','true');let a=el('#apHelp textarea');if(!a){a=document.createElement('textarea');a.readOnly=true;el('#apHelp').append(a)}a.value=t;a.select()}
};
})();
