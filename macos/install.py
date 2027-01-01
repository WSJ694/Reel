"""在用户目录安装四库并校验。不会创建草稿或改动旧工作区。"""
from pathlib import Path, PurePosixPath
import bisect
import hashlib
import io
import json
import os
import platform
import sys
import shutil
import subprocess
import tempfile
import zipfile

VERSION = '2.1.7'
MAN = '程序/发布清单.json'
ROOT = Path.home()/'Library/Application Support/Reel'
DATA = ROOT/'Workspace'
DEST = ROOT/'Versions'/VERSION
HERE = Path(__file__).resolve().parent
INDEX = 'Reel-2.1.4-Full.json'
PATCH = 'Reel-2.1.7-update.zip'
KEY = '技能/make-vertical-tutorial/'
SKIP = ('Reel.exe', '程序/Desk.dll', '程序/WebView2Loader.dll',
        '程序/Microsoft.Web.WebView2.', '程序/python/', '程序/node/',
        '程序/剪辑台/node_modules/openfilm/src/hevc-index.win32-x64.node',
        '程序/剪辑台/node_modules/openfilm/src/native-compose/openfilm-compose.exe',
        '程序/剪辑台/node_modules/openfilm/src/native-preview/openfilm-preview.exe',
        '程序/剪辑台/node_modules/openfilm/src/native-grade/openfilm-grade.exe')
def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def get_parts(cfg, cache, source, notify):
    names = [p['name'] for p in cfg['parts']]
    offline = source is not None and all((source/name).is_file() for name in names)
    cache.mkdir(parents=True,exist_ok=True)
    missing = [p for p in cfg['parts'] if not (cache/p['name']).is_file()]
    if shutil.disk_usage(cache).free < cfg['unpacked']+840_000_000+(0 if offline else sum(p['size'] for p in missing)):
        raise OSError('存储空间不足，请预留至少 13 GB 可用空间。')
    files = []
    for n, part in enumerate(cfg['parts'], 1):
        name = part['name']
        assert Path(name).name==name
        p = (source if offline else cache)/name
        label = f"四库数据  {n} / {len(names)}"
        notify(n-1, '校验'+label)
        if p.is_symlink():
            raise ValueError('请使用原始资源文件。')
        if not p.is_file() or p.stat().st_size!=part['size'] or digest(p)!=part['sha256']:
            if offline:
                raise ValueError(f'离线资源 {name} 不完整，请重新下载这一个分段。')
            notify(n-1, '下载'+label)
            url = cfg['baseUrl']+name
            if not url.startswith('https://github.com/WSJ694/Reel/releases/download/'):
                raise ValueError('资源地址不符。')
            with tempfile.TemporaryDirectory(dir=cache) as td:
                tmp=Path(td)/'download'
                try:
                    subprocess.run(['/usr/bin/curl','-q','--fail','--silent','--show-error','--location',
                                '--proto','=https','--proto-redir','=https','--connect-timeout','20',
                                '--max-time','1800','--retry','3','--max-filesize',str(part['size']),
                                '--output',str(tmp),url], check=True, capture_output=True,timeout=7600)
                except (subprocess.SubprocessError, OSError):
                    raise OSError('下载中断，已保留通过校验的分段。请检查 GitHub 网络后重新打开 Reel。') from None
                if tmp.stat().st_size!=part['size'] or digest(tmp)!=part['sha256']:
                    raise ValueError(f'{name} 未通过校验，请重试。')
                tmp.replace(p)
        files.append(p)
    return files,offline

class Volumes(io.RawIOBase):
    """把已验证的 57 个分段按顺序当作同一个 ZIP64 流读取，避免占用两份数据空间。"""
    def __init__(self,files):
        super().__init__()
        self.volumes = []
        self.offsets = [0]
        self.pos=0
        try:
            for p in files:
                self.volumes.append(p.open('rb'))
                self.offsets.append(self.offsets[-1]+p.stat().st_size)
        except Exception:
            self.close()
            raise
    def readable(self):return True
    def seekable(self):return True
    def tell(self):return self.pos
    def seek(self, offset, whence=0):
        new=(0,self.pos,self.offsets[-1])[whence]+offset
        if new<0:raise OSError('分段数据错误。')
        self.pos=new
        return new
    def readinto(self,buf):
        idx=bisect.bisect_right(self.offsets,self.pos)-1
        if idx>=len(self.volumes):return 0
        stream=self.volumes[idx]
        stream.seek(self.pos-self.offsets[idx])
        n=stream.readinto(buf)
        self.pos+=n
        return n
    def close(self):
        for f in self.volumes:f.close()
        super().close()

def unpack(files,cfg,patch,out,notify):
    with io.BufferedReader(Volumes(files),1024*1024) as stream, zipfile.ZipFile(patch) as update:
        notify(58,'核对四库总校验值')
        if stream.seek(0,2)!=cfg['size']:
            raise ValueError('资源包长度不符。')
        stream.seek(0)
        if hashlib.file_digest(stream,'sha256').hexdigest()!=cfg['sha256']:
            raise ValueError('资源包校验未通过，请核对分段文件。')
        stream.seek(0)
        with zipfile.ZipFile(stream) as z:
            if len(z.infolist())!=cfg['files']:
                raise ValueError('原始清单条目数异常。')
            rows=json.loads(update.read(MAN))
            patches=set(update.namelist())
            included={}
            for i,(name,(checksum,size)) in enumerate(rows.items()):
                if i % 256==0:
                    notify(60+39*i/len(rows), f'安装四库、技能和制作要求  {i:,} / {len(rows):,}')
                if name.startswith(SKIP):continue
                part=PurePosixPath(name)
                if part.is_absolute() or '..' in part.parts or '\\' in name or ':' in name:
                    raise ValueError('不支持的压缩包路径。')
                dst=out/name
                dst.parent.mkdir(parents=True,exist_ok=True)
                source,key=(update,name) if name in patches else (z,'Reel/'+name)
                if source.getinfo(key).file_size!=size:
                    raise ValueError(name+' 长度不符。')
                actual=hashlib.sha256()
                with source.open(key) as inp, dst.open('xb') as f:
                    for block in iter(lambda:inp.read(524288),b''):
                        actual.update(block)
                        f.write(block)
                if actual.hexdigest()!=checksum:
                    raise ValueError(name+' 校验未通过。')
                included[name]=[checksum,size]
            (out/MAN).write_text(json.dumps(included,ensure_ascii=False,separators=(',',':')),'utf-8')
            if not all((out/name).is_file() for name in (KEY+'SKILL.md',KEY+'assets/library.js',KEY+'scripts/test_continuity.py',
                        KEY+'references/锚点与模板.md','技能/fangmu-motion/SKILL.md','程序/worker.py')):
                raise ValueError('安装内容缺失。')
            notify(100, '安装校验完成')
            return len(included)

def install_node(directory,dest,cpu=None):
    cpu=cpu or platform.machine()
    if cpu not in ('arm64','x86_64'):
        raise ValueError('无法识别本机处理器。')
    source=directory/('node-'+cpu)
    expected=source.with_suffix('.sha256').read_text('ascii').strip()
    target=dest/'程序/node/node'
    if any(p.is_symlink() for p in (dest,dest/'程序',target.parent,target)):
        raise ValueError('剪辑运行库位置不正确。')
    if target.is_file() and digest(target)==expected:
        target.chmod(0o755)
        return
    target.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        candidate=Path(tmp)/'node'
        shutil.copyfile(source,candidate)
        if digest(candidate)!=expected:
            raise ValueError('内置 Node 校验未通过。')
        candidate.chmod(0o755)
        candidate.replace(target)

def install(directory=HERE, dest=DEST, local=None, notify=lambda n,t:None):
    cfg=json.loads((directory/INDEX).read_text('utf-8'))
    patch=directory/PATCH
    state=dest.parent.parent
    dest.parent.mkdir(parents=True,exist_ok=True)
    signature=digest(patch)
    stamp=dest/'.installed'
    if stamp.exists() and stamp.read_text('utf-8')==signature and (dest/MAN).is_file():
        if sys.platform=='darwin':install_node(directory,dest)
        return dest
    if dest.exists():
        raise ValueError('检测到同名的其他安装目录。已保留原文件，请在访达移走该安装目录后重试。')
    cache=state/'Cache'/cfg['sha256'][:12]
    files,offline=get_parts(cfg,cache,local,notify)
    with tempfile.TemporaryDirectory(dir=dest.parent,prefix='.install-') as t:
        temp=Path(t)/'Reel'
        temp.mkdir()
        unpack(files,cfg,patch,temp,notify)
        if sys.platform=='darwin':install_node(directory,temp)
        (temp/'.installed').write_text(signature,'utf-8')
        temp.rename(dest)
    if not offline:
        for f in files:
            if f.parent==cache and not f.is_symlink():
                try:f.unlink()
                except OSError:pass
    return dest
