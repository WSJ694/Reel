"""构建 Intel 和 Apple 芯片共用的 Reel.app，不读取本机工作区。"""
from pathlib import Path
import argparse
import hashlib
import io
import json
import plistlib
import struct
import tarfile
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
META = json.loads((HERE/'runtimes.json').read_text('utf-8'))
VERSION='2.1.7'
def obtain(d,cache):
    path=cache/d['name']
    if not path.exists():
        with urllib.request.urlopen(d['url'],timeout=180) as stream:
            data=stream.read(d['size']+1)
    else:
        data=path.read_bytes()
    if len(data)!=d['size'] or hashlib.sha256(data).hexdigest()!=d['sha256']:
        raise ValueError(d['name']+' 与固定摘要不符。')
    if not path.exists():path.write_bytes(data)
    return data

def add(archive,loc,raw,executable=False,store=False):
    n='Reel.app/Contents/'+loc
    if '..' in loc.split('/') or loc.startswith('/') or n in archive.NameToInfo:
        raise ValueError(n)
    entry=zipfile.ZipInfo(n,(2026,12,31,12,0,0))
    entry.create_system=3
    entry.external_attr=(0o100755 if executable else 0o100644)<<16
    archive.writestr(entry,raw,compress_type=zipfile.ZIP_STORED if store else zipfile.ZIP_DEFLATED)

def package(cache):
    cache.mkdir(parents=True,exist_ok=True)
    path=REPO/'dist/Reel-macOS.zip'
    path.parent.mkdir(exist_ok=True)
    plist=dict(CFBundleName='Reel', CFBundleDisplayName='Reel',
        CFBundleIdentifier='io.github.wsj694.reel', CFBundleVersion=VERSION,
        CFBundleShortVersionString=VERSION,CFBundleExecutable='Reel',CFBundleIconFile='Reel.icns',
        CFBundleInfoDictionaryVersion='6.0',CFBundlePackageType='APPL',
        LSMinimumSystemVersion='13.5',LSMultipleInstancesProhibited=True,
        NSAppTransportSecurity=dict(NSAllowsLocalNetworking=True),
        NSHighResolutionCapable=True,NSPrincipalClass='NSApplication',
        NSDownloadsFolderUsageDescription='读取你放入 ReelFiles 的离线资源分段。',
        NSDocumentsFolderUsageDescription='读取你选择的图片视频，保存取用的素材与笔记。',
        NSDesktopFolderUsageDescription='读取你选择的素材或保存工作副本。')
    with zipfile.ZipFile(path,'w') as z:
        def resource(name,data,**kw):add(z,'Resources/'+name,data,**kw)
        add(z,'Info.plist',plistlib.dumps(plist))
        add(z,'MacOS/Reel',(HERE/'Reel').read_bytes(),executable=True)
        img=(REPO/'app/技能/make-vertical-tutorial/assets/framedesk.png').read_bytes()
        assert struct.unpack('>II',img[16:24])==(256,256)
        resource('Reel.icns',struct.pack('>4sI4sI',b'icns',16+len(img),b'ic08',8+len(img))+img)
        for f in ['desktop.py','install.py','bridge.js','runtimes.json','LICENSE-pyobjc-core.txt']:
            resource(f,(HERE/f).read_bytes())
        for f in ['Reel-2.1.4-Full.json','Reel-2.1.7-update.zip']:
            resource(f,(REPO/'distribution'/f).read_bytes(),store=f.endswith('.zip'))
        for dep in META:
            data=obtain(dep,cache)
            if dep['name'].startswith('node-v'):
                cpu='arm64' if 'arm64' in dep['name'] else 'x86_64'
                root=dep['name'].removesuffix('.tar.gz')
                with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as runtime:
                    node=runtime.extractfile(root+'/bin/node').read()
                    if struct.unpack_from('<II',node)!=(0xfeedfacf,0x0100000c if cpu=='arm64' else 0x01000007):
                        raise ValueError('Node 架构不匹配')
                    resource('node-'+cpu,node,executable=True)
                    resource('node-'+cpu+'.sha256',hashlib.sha256(node).hexdigest().encode())
                    resource('LICENSE-node-'+cpu+'.txt',runtime.extractfile(root+'/LICENSE').read())
                continue
            if dep['name'].endswith('.whl'):
                with zipfile.ZipFile(io.BytesIO(data))as wheel:
                    for p in wheel.namelist():
                        if p.endswith('/'):continue
                        raw=wheel.read(p)
                        if p.endswith('.so'):
                            assert raw[:4]==b'\xca\xfe\xba\xbe'
                            cpus={struct.unpack_from('>I',raw,8+j*20)[0] for j in range(struct.unpack_from('>I',raw,4)[0])}
                            assert {0x01000007,0x0100000c}<=cpus
                        resource('bridge/'+p,raw,executable=p.endswith('.so'))
            else:
                cpu='arm64' if 'aarch64' in dep['name'] else 'x86_64'
                with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as runtime:
                    executable=runtime.extractfile('python/bin/python3.13').read(16)
                    assert executable[:4]==b'\xcf\xfa\xed\xfe'
                    assert struct.unpack_from('<I',executable,4)[0]==(0x0100000c if cpu=='arm64' else 0x01000007)
                    assert runtime.getmember('python/lib/python3.13/zipfile/__init__.py')
                    assert any('LICENSE' in p for p in runtime.getnames())
                resource(cpu+'.tar.gz',data,store=True)
                resource(cpu+'.sha256',(dep['sha256']+'  '+cpu+'.tar.gz\n').encode())
    with zipfile.ZipFile(path)as z:
        assert z.testzip() is None
        assert z.getinfo('Reel.app/Contents/MacOS/Reel').external_attr>>16 == 0o100755
        assert z.read('Reel.app/Contents/MacOS/Reel').startswith(b'#!/bin/bash\n')
        assert z.read('Reel.app/Contents/Resources/bridge/PyObjCTools/AppHelper.py')
    print(path,hashlib.sha256(path.read_bytes()).hexdigest())

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--cache',type=Path,default=REPO/'.cache/mac-deps')
    package(ap.parse_args().cache)
