"""Local editor bridge. Only the Reel main window can reach the desktop worker."""
import sys,subprocess,os,json,threading,queue,shutil,atexit
from pathlib import Path
import reel_cut as cut
ROOT=Path(__file__).resolve().parent
BIN=ROOT/'剪辑台'

HOME=Path(os.environ['FD_DATA'])/'Editor'
class Engine:
    def __init__(self):
        self.child=None
        self.bound_key=None
        self.bound_folder=None
        self.bound_id=''
        self.origin=''
        self.scratch_id=''
    def alive(self):
        return self.child is not None and self.child.poll() is None
    def start(self):
        if self.alive():return
        self.stop()
        node=ROOT/'node/node.exe'
        if sys.platform=='darwin':node=ROOT/'node/node'
        exe=str(node) if node.exists() else shutil.which('node')
        if not exe or not (BIN/'node_modules/openfilm/studio/ui/dist/index.html').is_file():
            raise ValueError('剪辑台尚未安装完整，请检查本地运行组件。')
        HOME.mkdir(parents=True,exist_ok=True)
        env={k:v for k,v in os.environ.items() if not k.upper().startswith(('OPENFILM_', 'NODE_', 'FD_')) and
             not any(s in k.upper() for s in ('TOKEN','SECRET','PASSWORD','API_KEY'))}
        env.update(OPENFILM_HOME=str(HOME/'Settings'),OPENFILM_LIBRARY=str(HOME/'Projects'),OPENFILM_EXPORTS=str(HOME/'Exports'))
        self.child=subprocess.Popen([exe,'studio.mjs'],env=env,cwd=BIN,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        self.answers=queue.Queue()
        def read_pipe(child,answers):
            try:
                for b in child.stdout:
                    if b.startswith(b'REEL '):answers.put(json.loads(b[5:].decode('utf-8')))
            finally:answers.put(None)
        threading.Thread(target=read_pipe,args=(self.child,self.answers),daemon=True).start()
    def open(self,active,library=False):
        self.start()
        root=str(active['root']) if active else ''
        if not root and not library:
            # A separate, reusable editor buffer. Never bind it to a story or a delivery.
            buf=HOME/'自由剪辑'
            if not cut.direct(buf) or not cut.direct(buf/'film.html'):
                raise ValueError('自由剪辑目录已被重定向，已停止加载。')
            buf.mkdir(exist_ok=True)
            f=buf/'film.html'
            if not f.exists():
                if any(buf.iterdir()):raise ValueError('自由剪辑缺少时间线，请先核对原件。')
                with f.open('x',encoding='utf-8') as fp:
                    fp.write('<!doctype html>\n<html lang="zh-CN"><head><meta charset="utf-8"></head><body>\n</body></html>\n')
            root=str(buf)
        try:
            self.child.stdin.write((json.dumps({'folder':root})+'\n').encode())
            self.child.stdin.flush()
            info=self.answers.get(timeout=68)
            if not info:raise OSError('exit')
        except (OSError,queue.Empty):
            self.stop()
            raise ValueError('剪辑引擎启动失败。请重试，或检查 Node 与本地剪辑组件。')
        if info.get('error'):raise ValueError(info['error'])
        self.bound_key=active['key'] if active else ''
        self.bound_folder=root
        self.bound_id=info['id']
        self.open_url=info['url']
        self.origin=self.open_url.split('/',3)[0]+'//'+self.open_url.split('/',3)[2]
        self.children=frozenset([self.origin,*info.pop('children',[])])
        if not active and self.bound_id:self.scratch_id=self.bound_id
        return info
    def stop(self):
        child=self.child
        self.child=None
        self.bound_key=None
        self.origin=''
        if not child:return
        try:
            child.stdin.close()
            child.wait(timeout=5)
        except subprocess.TimeoutExpired:
            child.terminate()
        except OSError:pass
desk=Engine()
atexit.register(desk.stop)
def handle(data):
    action=data.get('action')
    if action=='stop':
        desk.stop()
        return {'ok':True}
    if action not in ('open','status','pause','list'):raise ValueError('无效的剪辑台指令。')
    if action=='pause':
        cut.pause(data.get('key'),data.get('value'))
    try:
        a=cut.active()
        warning=''
    except (ValueError,KeyError,TypeError,OSError):
        a=None
        warning='本期目录或画幅记录已变动，请先核对。'
    key=a['key'] if a else ''
    info={'active':key,'name':a['name'] if a else '', 'paused':a['paused'] if a else False,
          'alive':desk.alive(),'warning':warning, 'ratio':a['ratio'] if a else ''}
    if a:
        stat=(a['root']/'film.html').stat()
        info['stamp']=str(stat.st_mtime_ns)
    if action in ('open','list'):
        info.update(desk.open(a if action=='open' else None,library=action=='list'))
        info['alive']=True
    info['scratch']=desk.scratch_id
    info['target']=desk.bound_id if a and key==desk.bound_key and str(a['root'])==desk.bound_folder else ''
    return info
