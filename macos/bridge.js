// 只注入受信的本机主页面。素材内容与外部链接不能直接调用桌面操作。
(function () {
  'use strict';
  let receive;
  const post = msg => window.webkit.messageHandlers.reel.postMessage(JSON.stringify(msg));
  window.ReelBridge = {
    postMessage: post,
    addEventListener(type, callback) { if(type === 'message') receive = callback; },
    receive(data) { if(receive) receive({data}); }
  };
  document.addEventListener('click', e => {
    const link = e.target.closest && e.target.closest('a[href]');
    if(!link || !/^(https:|file:)$/.test(link.protocol)) return;
    e.preventDefault();
    if(e.isTrusted) post({op:'link', serial:0, data:link.href});
  },true);
  document.addEventListener('DOMContentLoaded',()=>{
    const shortcut = document.querySelector('#search kbd');
    if(shortcut) shortcut.textContent='⌘ K';
    document.body.style.fontFamily='"PingFang SC",-apple-system,BlinkMacSystemFont,sans-serif';
  });
})();
// 让剪辑器作为独立的第一方 WebKit 视图运行，保留工作台的顶栏。
// 原生层只允许该工作台请求装入本机引擎已签发的地址。
window.ReelMacCut={
  send(type){window.webkit.messageHandlers.reel.postMessage(JSON.stringify({op:'cutControl',serial:0,data:{type}}))},
  layout(visible,offset){window.webkit.messageHandlers.reel.postMessage(JSON.stringify({op:'cutControl',serial:0,data:{type:'layout',visible,offset}}))},
  load(url,turn){window.webkit.messageHandlers.reel.postMessage(JSON.stringify({op:'cutControl',serial:0,data:{type:'load',url,turn}}))}
};
