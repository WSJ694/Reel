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
