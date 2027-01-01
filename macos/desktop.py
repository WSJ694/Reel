"""macOS 的原生窗口和本机文件选择器。WebKit 只加载本地工作台。"""
from pathlib import Path
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from urllib.parse import unquote, urlsplit

RES = Path(__file__).resolve().parent
sys.path[:0] = [str(RES),str(RES/'bridge')]
import install
from install import ROOT, DATA, DEST
import AppKit as A
import WebKit as W
import Foundation as F
import objc
from PyObjCTools import AppHelper

def url(path):
    return F.NSURL.fileURLWithPath_(str(path))

def alert(title,message,confirm=False):
    d=A.NSAlert.alloc().init()
    d.setMessageText_(title)
    d.setInformativeText_(str(message))
    d.addButtonWithTitle_('确定' if confirm else '知道了')
    if confirm:d.addButtonWithTitle_('取消')
    return d.runModal()==A.NSAlertFirstButtonReturn

def chooser(folder):
    p=A.NSOpenPanel.openPanel()
    p.setCanChooseDirectories_(folder)
    p.setCanChooseFiles_(not folder)
    p.setCanCreateDirectories_(folder)
    p.setAllowsMultipleSelection_(not folder)
    if not folder:
        p.setAllowedFileTypes_(['mp4','webm','m4v','png','jpg','jpeg','webp','gif','bmp','avif'])
        p.setMessage_('保留原件位置，在本机工作区存预览副本。')
    p.setPrompt_('存放副本' if folder else '导入')
    if p.runModal()!=A.NSModalResponseOK:return []
    return [str(v.path()) for v in p.URLs()]

def previews(items):
    # WebKit 的读权限仅覆盖 Reel 目录。用户导入的媒体使用本机预览副本。
    dest=DATA/'Previews'
    dest.mkdir(exist_ok=True,parents=True)
    for row in items:
        field='video' if 'video' in row else 'img' if 'img' in row else None
        if field is None:continue
        src=Path(unquote(urlsplit(row[field]).path))
        p=dest/(row['id']+src.suffix.lower())
        try:
            st=src.stat()
            if not p.is_file() or (p.stat().st_mtime_ns,p.stat().st_size)!=(st.st_mtime_ns,st.st_size):
                with tempfile.TemporaryDirectory(dir=dest) as td:
                    tmp=Path(td)/'preview'
                    if subprocess.run(['/bin/cp','-c',str(src),str(tmp)],capture_output=True).returncode:
                        shutil.copyfile(src,tmp)
                    os.utime(tmp,ns=(st.st_atime_ns,st.st_mtime_ns))
                    tmp.replace(p)
            row[field]=p.as_uri()
        except OSError:
            row.pop(field,None)
            row['s']='无法读取预览，请检查原件与可用空间'
    return items

def dispatch(op,data,**options):
    import worker
    result=worker.handle(dict(op=op,data=data,**options))
    if op=='init':
        previews(result['files'])
    elif op=='materials' and isinstance(result,list):previews(result)
    elif op in ('import','remove'):
        previews(result['items'])
        if op=='remove' and isinstance(data,str) and len(data)==30 and data.startswith('local-') and data[6:].isalnum():
            for p in (DATA/'Previews').glob(data+'.*'):
                if p.suffix in worker.FORMATS and p.is_file() and not p.is_symlink():p.unlink()
    return result

stop_install=threading.Event()

def setup(notify):
    def status(x,t):
        if stop_install.is_set():
            raise InterruptedError('已取消安装，已验证的分段保留。')
        AppHelper.callAfter(notify,x,t)
    folder=RES.parents[2]
    # 也可将全部离线分段放到用户的下载目录 ReelFiles。
    local=None
    if not (DEST/'.installed').exists():
        local=next((p for p in (folder,Path.home()/'Downloads/ReelFiles') if (p/'Reel-2.1.4-Full.zip.001').is_file()),None)
    install.install(RES,DEST,local,status)
    DATA.mkdir(parents=True,exist_ok=True)
    os.environ.update(FD_DATA=str(DATA),FD_LIVE='')
    sys.path.insert(0,str(DEST/'程序'))
    return dispatch('init',None)

def link(raw):
    if not isinstance(raw,str):return False
    u=urlsplit(raw)
    if u.scheme=='https' and u.hostname and not (u.username or u.password):
        return bool(A.NSWorkspace.sharedWorkspace().openURL_(F.NSURL.URLWithString_(raw)))
    if u.scheme!='file' or u.netloc:return False
    path=Path(unquote(u.path)).resolve()
    import worker
    allowed={Path(unquote(urlsplit(i['links'][0][1]).path)).resolve() for i in worker.imported() if i.get('links')}
    if not path.is_relative_to(ROOT.resolve()) and path not in allowed:return False
    if path.is_dir():return bool(A.NSWorkspace.sharedWorkspace().openURL_(url(path)))
    if path.is_file():A.NSWorkspace.sharedWorkspace().activateFileViewerSelectingURLs_([url(path)])
    return True

class ReelDelegate(F.NSObject, protocols=[objc.protocolNamed(name) for name in (
        'NSWindowDelegate', 'NSApplicationDelegate', 'WKScriptMessageHandler', 'WKNavigationDelegate', 'WKUIDelegate')]):
    def applicationDidFinishLaunching_(self,note):
        self.done=False
        self.closing=False
        self.ready=False
        self.web=None
        self.editor=None
        self.cutTop=49
        self.turn=0
        self.jobs=concurrent.futures.ThreadPoolExecutor(max_workers=1)
        style=(A.NSWindowStyleMaskTitled|A.NSWindowStyleMaskClosable|A.NSWindowStyleMaskMiniaturizable|A.NSWindowStyleMaskResizable)
        self.window=A.NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
            F.NSMakeRect(0,0,540,176),style,A.NSBackingStoreBuffered,False)
        self.window.setTitle_('Reel')
        self.window.setReleasedWhenClosed_(False)
        self.window.setDelegate_(self)
        for text,y,font in [('Reel    /    四库完整版',111,20),('正在检查本机安装…',73,13)]:
            label=A.NSTextField.labelWithString_(text)
            label.setFont_(A.NSFont.systemFontOfSize_(font))
            label.setFrame_(F.NSMakeRect(32,y,482,31))
            self.window.contentView().addSubview_(label)
            self.label=label
        self.bar=A.NSProgressIndicator.alloc().initWithFrame_(F.NSMakeRect(32,37,476,16))
        self.bar.setIndeterminate_(False)
        self.bar.setMaxValue_(100)
        self.window.contentView().addSubview_(self.bar)
        self.window.center()
        self.window.makeKeyAndOrderFront_(None)
        A.NSApplication.sharedApplication().activateIgnoringOtherApps_(True)
        self.jobs.submit(setup,self.progress).add_done_callback(lambda f:AppHelper.callAfter(self.show,f))

    @objc.python_method
    def progress(self,value,text):
        self.bar.setDoubleValue_(float(value))
        self.label.setStringValue_(text)

    @objc.python_method
    def show(self,future):
        if stop_install.is_set():
            self.quit()
            return
        try:
            init=future.result()
            config=W.WKWebViewConfiguration.alloc().init()
            config.setMediaTypesRequiringUserActionForPlayback_(0)
            controller=config.userContentController()
            controller.addScriptMessageHandler_name_(self,'reel')
            src='window.__fdInit='+json.dumps(init,ensure_ascii=True,separators=(',',':'))+';\n'
            src+=(RES/'bridge.js').read_text('utf-8')+'\n'
            src+=(DEST/'程序/desktop.js').read_text('utf-8-sig').replace('chrome.webview','window.ReelBridge')
            controller.addUserScript_(W.WKUserScript.alloc().initWithSource_injectionTime_forMainFrameOnly_(src,W.WKUserScriptInjectionTimeAtDocumentStart,True))
            self.web=W.WKWebView.alloc().initWithFrame_configuration_(F.NSMakeRect(0,0,960,690),config)
            self.web.setNavigationDelegate_(self)
            self.web.setUIDelegate_(self)
            size=self.window.screen().visibleFrame().size
            self.window.setContentMinSize_(F.NSMakeSize(min(790,size.width-20),min(566,size.height-56)))
            self.window.setContentSize_(F.NSMakeSize(min(1540,size.width*.93),min(970,size.height*.89)))
            self.content=A.NSView.alloc().initWithFrame_(self.window.contentView().bounds())
            self.web.setFrame_(self.content.bounds())
            self.web.setAutoresizingMask_(A.NSViewWidthSizable|A.NSViewHeightSizable)
            self.content.addSubview_(self.web)
            self.window.setContentView_(self.content)
            self.window.center()
            self.web.loadFileURL_allowingReadAccessToURL_(url(DATA/'Reel.html'),url(ROOT))
        except Exception as e:
            alert('工作台未能打开',str(e))
            self.quit()

    # Studio uses first-party, HTTP-only local cookies. A cross-site file: iframe loses
    # WebSocket authentication in WebKit. Keep a sibling view in the same window.
    @objc.python_method
    def layoutEditor(self):
        if self.editor is None:return
        bounds=self.content.bounds()
        height=max(0,bounds.size.height-self.cutTop)
        self.editor.setFrame_(F.NSMakeRect(0,0,bounds.size.width,height))

    def windowDidResize_(self,note):
        if getattr(self,'editor',None) is not None:self.layoutEditor()

    @objc.python_method
    def editorControl(self,data):
        if not isinstance(data,dict):return
        kind=data.get('type')
        if kind=='load':
            import reel_studio
            engine=reel_studio.desk
            if type(data.get('turn'))!=int or not engine.alive() or not engine.origin or data.get('url')!=engine.open_url:return
            if self.editor is not None:
                self.editor.stopLoading()
                self.editor.setNavigationDelegate_(None)
                self.editor.configuration().userContentController().removeScriptMessageHandlerForName_('cut')
                self.editor.removeFromSuperview()
            self.editorOrigin=engine.origin
            self.editorChildren=engine.children
            self.turn=data['turn']
            cfg=W.WKWebViewConfiguration.alloc().init()
            cfg.setMediaTypesRequiringUserActionForPlayback_(0)
            cfg.userContentController().addScriptMessageHandler_name_(self,'cut')
            self.editor=W.WKWebView.alloc().initWithFrame_configuration_(F.NSMakeRect(0,0,960,580),cfg)
            self.editor.setNavigationDelegate_(self)
            self.editor.setUIDelegate_(self)
            self.content.addSubview_(self.editor)
            self.layoutEditor()
            self.editor.setHidden_(True)
            self.editor.loadRequest_(F.NSURLRequest.requestWithURL_(F.NSURL.URLWithString_(engine.open_url)))
        elif kind=='layout':
            self.cutTop=min(72,max(34,int(data.get('offset',49))))
            if self.editor is None:return
            self.layoutEditor()
            show=data.get('visible') is True
            self.editor.setHidden_(not show)
            if show:self.window.makeFirstResponder_(self.editor)
            else:self.window.makeFirstResponder_(self.web)
        elif self.editor is not None and kind in ('library','hide','ping'):
            packet=json.dumps(dict(type=kind,**{'from':'reel-host-v1'}))
            self.editor.evaluateJavaScript_completionHandler_('window.postMessage('+packet+',location.origin)',None)

    @objc.python_method
    def tellHost(self,payload):
        js='window.ReelMacCut.receive('+str(self.turn)+','+json.dumps(payload,ensure_ascii=True)+')'
        self.web.evaluateJavaScript_completionHandler_(js,None)

    @objc.python_method
    def origin(self,u):
        if not u or str(u.scheme())!='http' or str(u.host())!='127.0.0.1' or not u.port():return None
        return 'http://127.0.0.1:'+str(int(u.port()))

    def webView_decidePolicyForNavigationAction_decisionHandler_(self,view,action,reply):
        u=action.request().URL()
        if view==self.editor:
            target=action.targetFrame()
            allow=False
            if target is not None:
                if target.isMainFrame():allow=self.origin(u)==self.editorOrigin
                else:allow=self.origin(u) in self.editorChildren or str(u.scheme()) in ('blob','about','data')
            reply(W.WKNavigationActionPolicyAllow if allow else W.WKNavigationActionPolicyCancel)
            return
        page=u.isFileURL() and Path(str(u.path())).resolve()==(DATA/'Reel.html').resolve()
        reply(W.WKNavigationActionPolicyAllow if page else W.WKNavigationActionPolicyCancel)

    def webView_didFinishNavigation_(self,view,nav):
        if view==self.web:self.ready=True

    def webView_didFailProvisionalNavigation_withError_(self,view,nav,error):
        if view!=self.web:
            if view==self.editor and int(error.code())!=-999:self.tellHost({'from':'reel-editor-v1','type':'unavailable'})
            return
        alert('无法读取工作台',error.localizedDescription())
        self.quit()

    def webView_runJavaScriptConfirmPanelWithMessage_initiatedByFrame_completionHandler_(self,view,msg,frame,reply):
        reply(alert('Reel',msg,True))

    def webView_runJavaScriptAlertPanelWithMessage_initiatedByFrame_completionHandler_(self,view,msg,frame,reply):
        alert('Reel',msg)
        reply()

    @objc.python_method
    def send(self,serial,value=None,error=None):
        envelope=json.dumps(dict(serial=serial,result=value,error=error),ensure_ascii=True,separators=(',',':'))
        self.web.evaluateJavaScript_completionHandler_('window.ReelBridge.receive('+envelope+');',None)

    @objc.python_method
    def receipt(self,serial,f):
        try:self.send(serial,f.result())
        except Exception as e:self.send(serial,error=str(e))

    def userContentController_didReceiveScriptMessage_(self,controller,message):
        frame=message.frameInfo()
        if not frame.isMainFrame() or not self.web:return
        if str(message.name())=='cut':
            if self.editor is None or message.webView()!=self.editor or self.origin(self.editor.URL())!=self.editorOrigin:return
            try:
                value=json.loads(str(message.body()))
                if value.get('from')=='reel-editor-v1' and value.get('type') in ('back','activity','pong','ready','view'):
                    self.tellHost(value)
            except (ValueError,TypeError,AttributeError):pass
            return
        if str(message.name())!='reel' or message.webView()!=self.web:return
        u=self.web.URL()
        if not u or not u.isFileURL() or Path(str(u.path())).resolve()!=(DATA/'Reel.html').resolve():return
        serial=0
        try:
            req=json.loads(str(message.body()))
            serial=req['serial']
            if type(serial)!=int:return
            op=req['op']
            data=req.get('data')
            opts={}
            if op=='cutControl':
                self.editorControl(data)
                return
            if op=='flushed' and self.closing:
                self.quit()
                return
            if op=='link':
                self.send(serial,link(data))
                return
            folders={'files':DEST/'技能/make-vertical-tutorial','settings':DEST/'程序/声明',
                     'workspace':DATA,'reelWorkspace':DATA/'Reel 工作区'}
            if op in folders:
                self.send(serial,link(folders[op].as_uri()))
                return
            if op=='notes':
                dialog=A.NSSavePanel.savePanel()
                dialog.setNameFieldStringValue_('制作思路.md')
                dialog.setAllowedFileTypes_(['md'])
                if dialog.runModal()!=A.NSModalResponseOK:
                    self.send(serial,False)
                    return
                dest=Path(str(dialog.URL().path()))
                if dest.suffix.lower()!='.md':raise ValueError('请保存为 Markdown 文件。')
                with tempfile.TemporaryDirectory(dir=dest.parent) as td:
                    tmp=Path(td)/'notes.md'
                    tmp.write_text(data['text'],'utf-8')
                    tmp.replace(dest)
                self.send(serial,True)
                return
            if op in ('import','take'):
                selected=chooser(op=='take')
                if not selected:
                    self.send(serial)
                    return
                opts={'folder':selected[0]} if op=='take' else {'files':selected}
            elif op not in ('remove','materials','tree','assistants'):
                raise ValueError('该操作不可用。')
            if op=='assistants' and data.get('action') in ('connect','disconnect'):
                import full_link
                dest=full_link.paths(data['id'])[0]
                if not alert('确认更改本机助手入口',f'将按你的选择更新以下文件和对应技能入口。\n{dest}',True):
                    self.send(serial,error='已取消，未更改助手配置。')
                    return
            self.jobs.submit(dispatch,op,data,**opts).add_done_callback(lambda f:AppHelper.callAfter(self.receipt,serial,f))
        except Exception as e:self.send(serial,error=str(e))

    @objc.python_method
    def quit(self):
        self.done=True
        if 'reel_studio' in sys.modules:sys.modules['reel_studio'].desk.stop()
        A.NSApplication.sharedApplication().terminate_(None)

    @objc.python_method
    def lastcheck(self):
        if self.closing and not self.done:
            self.closing=False
            if alert('保存尚未确认','仍然关闭工作台吗？',True):self.quit()

    def windowShouldClose_(self,sender):
        if self.done:return True
        if not self.ready:
            if alert('退出 Reel','已校验的分段会保留。重新打开可继续安装。',True):
                if self.web is not None:self.quit()
                else:
                    stop_install.set()
                    self.label.setStringValue_('正在结束当前分段，保留已校验的文件…')
            return False
        if not self.closing:
            self.closing=True
            if self.editor is not None:self.editorControl({'type':'hide'})
            self.web.evaluateJavaScript_completionHandler_('window.FrameDesk && window.FrameDesk.close()',None)
            AppHelper.callLater(5.0,self.lastcheck)
        return False

    def applicationShouldTerminate_(self,app):
        if self.done:return A.NSTerminateNow
        self.windowShouldClose_(self.window)
        return A.NSTerminateCancel

def menus(app):
    top=A.NSMenu.alloc().initWithTitle_('Reel')
    for title, entries in [('Reel',[('退出 Reel','terminate:','q')]),('编辑',[('撤销','undo:','z'),('剪切','cut:','x'),
                  ('复制','copy:','c'),('粘贴','paste:','v'),('全选','selectAll:','a')]),
                  ('窗口',[('最小化','performMiniaturize:','m'),('关闭','performClose:','w')])]:
        item=A.NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(title,None,'')
        top.addItem_(item)
        sub=A.NSMenu.alloc().initWithTitle_(title)
        item.setSubmenu_(sub)
        for label,action,key in entries:sub.addItemWithTitle_action_keyEquivalent_(label,action,key)
    app.setMainMenu_(top)

if __name__=='__main__':
    app=A.NSApplication.sharedApplication()
    app.setActivationPolicy_(A.NSApplicationActivationPolicyRegular)
    app.setApplicationIconImage_(A.NSImage.alloc().initWithContentsOfFile_(str(RES/'Reel.icns')))
    menus(app)
    delegate=ReelDelegate.alloc().init()
    app.setDelegate_(delegate)
    AppHelper.runEventLoop(installInterrupt=False)
