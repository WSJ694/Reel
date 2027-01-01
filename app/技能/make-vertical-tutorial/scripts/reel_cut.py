"""Reel 剪辑台与正式思路树按项目编号关联。查询和打开界面不会启动制作。"""
import os,sys,subprocess,hashlib,re,json,argparse,shutil,uuid
from pathlib import Path
HERE=Path(__file__).resolve()
sys.path.insert(0,str(HERE.parent))
import story_tree as st
BIND=st.HOME/'剪辑台绑定.json'
SIZE={'3:4':(2880,3840),'4:3':(3840,2880)}
def digest(data):return hashlib.sha256(data).hexdigest()
def check(test,message):
    if not test:raise ValueError(message)
def direct(file):
    return not file.is_symlink() and not getattr(file,'is_junction',lambda:False)()
def runtime():
    pack=HERE.parents[3]
    folder=pack/'程序/剪辑台'
    node=pack/'程序/node/node.exe'
    if sys.platform=='darwin':
        node=pack/'程序/node/node'
    check((folder/'apply.mjs').is_file(),'缺少 Reel 剪辑台程序。')
    return str(node) if node.exists() else (shutil.which('node') or 'node'),folder
def project(folder):
    d=Path(folder).resolve(strict=True)
    cfg=st.read(d/'本期来源.json')
    pid=cfg.get('项目ID','')
    ratio=cfg.get('用户确认画幅')
    check(isinstance(pid,str) and re.fullmatch('[a-zA-Z0-9_-]{4,100}',pid) and ratio in SIZE,'本期未正式开工或未确认画幅。')
    key='job-'+pid
    row=st.records().get(key) or {}
    local=st.read(d/'制作思路树.json')
    check(st.read(d/'本期核对.json').get('项目ID')==pid and row.get('id')==key==local.get('id') and
          all(Path(x.get('path','')).resolve()==d for x in (row,local)),'本期思路树与项目不对应。')
    check(not row.get('delivered') and not local.get('delivered'),'本期已归档。明确返工并恢复后再写入。')
    base=d/'剪辑台'
    check(direct(base),'剪辑台目录指向别处，请先核对。')
    if base.exists():
        entries=[p for p in base.iterdir() if direct(p) and p.is_dir() and direct(p/'.reel.json') and (p/'.reel.json').is_file() and st.read(p/'.reel.json').get('id')==key]
        check(len(entries)==1,'剪辑台内没有唯一的本期时间线。请先核实原件。')
        root=entries[0]
    else:
        title=re.sub(r'[\x00-\x1f<>:"/\\|?*#%]+','-',row.get('name') or d.name).strip(' .')[:54].strip(' .') or '本期'
        root=base/(title+' · '+key[4:10])
    for p in (root,root/'.openfilm',root/'film.html',root/'.openfilm/settings.json',d/'剪辑台备份',root/'.reel.json'):
        check(direct(p),'工程内存在重定向目录或文件，请先核对原件。')
    return key,row,root,ratio
def verify(root,key):
    mark=st.read(root/'.reel.json')
    check(mark.get('id')==key and (root/'film.html').is_file(),'该时间线未绑定本期。')
    return mark
def activate(folder,*,create=False):
    with st.lock():
        key,row,root,ratio=project(folder)
        if not root.exists():
            check(create,'未找到本期剪辑台。已有项目首次接入，核对后用 init。')
            import tempfile
            w,h=SIZE[ratio]
            with tempfile.TemporaryDirectory(prefix='.reel-start-',dir=root.parent.parent) as stage:
                tmp=Path(stage)/'剪辑台'/root.name
                st.put(tmp/'.openfilm/settings.json','{"fps":120}\n')
                st.put(tmp/'.reel.json',st.encode({'id':key,'paused':False}))
                st.put(tmp/'film.html','<!doctype html>\n<html lang="zh-CN"><head><meta charset="utf-8">\n'
                       f'<meta name="viewport" content="width={w}, height={h}"></head>\n<body>\n</body></html>\n')
                tmp.parent.rename(root.parent)
        verify(root,key)
        st.put(BIND,st.encode({'id':key,'turn':uuid.uuid4().hex}))
    print('剪辑台已关联本期',key,'·',ratio,'·',root/'film.html')
    print('先用 reel_cut.py read 读取版本与手改，再用 apply --base 版本号 --input 待写文件 逐步更新。')
def active():
    if not BIND.is_file():return None
    key=st.read(BIND).get('id')
    row=st.records().get(key)
    if not row or row.get('delivered'):return None
    k,row,root,ratio=project(row['path'])
    check(k==key,'项目编号变化，已停止跟随。')
    mark=verify(root,k)
    return dict(key=k,root=root,name=row.get('name',''),ratio=ratio,paused=bool(mark.get('paused')))
def pause(key,value):
    with st.lock():
        a=active()
        check(a and a['key']==key and type(value) is bool,'本期已变化，请重新核对。')
        mark=verify(a['root'],key)
        st.put(a['root']/'.reel.json',st.encode({**mark,'paused':value,'turn':uuid.uuid4().hex}))
def read(folder):
    key,row,root,ratio=project(folder)
    mark=verify(root,key)
    raw=(root/'film.html').read_bytes()
    settings=root/'.openfilm/settings.json'
    fps=st.read(settings).get('fps')
    bind=st.read(BIND) if BIND.exists() else {}
    fingerprint=digest(raw)
    # A content hash alone is identical for two empty episodes and after pause/resume.
    revision=digest(st.encode([key,ratio,str(root),bind,mark,fingerprint,digest(settings.read_bytes())]).encode())
    return {'id':key,'工程':str(root),'确认画幅':ratio,'帧率':fps,
            '允许写入':bool(bind.get('id')==key and not mark.get('paused') and fps==120),
            '待合并手改':mark.get('saved')!=fingerprint and bool(mark.get('saved') or '<section' in raw.decode('utf-8-sig')),
            '已保护的手改项':len(mark.get('guard',[])), 'base':revision,'content':fingerprint,'film':raw.decode('utf-8-sig')}
def apply(folder,base,candidate,edit=()):
    with st.lock():
        key,row,root,ratio=project(folder)
        cur=read(folder)
        check(cur['帧率']==120,'帧率已变动，需核对后再写。')
        check(cur['允许写入'],'当前暂停 AI 写入，或剪辑台已切至另一期。')
        check(cur['base']==base,'时间线已有改动。重读最新版本并合并，不得覆盖手改。')
        path=Path(candidate).resolve(strict=True)
        check(path.is_file() and not path.samefile(root/'film.html'),'请把改动保存为独立候选文件。')
        before=(root/'film.html').read_bytes()
        check(digest(before)==cur['content'],'已发生新改动。请重新读取。')
        mark=verify(root,key)
        history=mark.get('saved')
        if history:
            check(re.fullmatch('[0-9a-f]{64}',history),'上次提交记录异常。')
            old=root.parent.parent/'剪辑台备份'/(history+'.html')
            check(direct(old) and old.is_file() and digest(old.read_bytes())==history,'上次提交快照缺失，不能安全合并。')
        bak=root.parent.parent/'剪辑台备份'/(cur['content']+'.html')
        bak.parent.mkdir(exist_ok=True)
        if not bak.exists():
            with bak.open('xb') as f:f.write(before)
        check(direct(bak) and digest(bak.read_bytes())==cur['content'],'旧版备份不完整，未写入。')
        check(path.stat().st_size<=16*1024**2,'候选时间线体积异常。')
        proposed=path.read_bytes()
        target=digest(proposed)
        copy=bak.parent/(target+'.html')
        if not copy.exists():
            with copy.open('xb') as f:f.write(proposed)
        check(direct(copy) and digest(copy.read_bytes())==target,'待合并文件已变更。')
        check(read(folder)['base']==base,'已有新的手改，请重读。')
        node,tools=runtime()
        w,h=SIZE[ratio]
        proc=subprocess.run([node,str(tools/'apply.mjs'),str(root),cur['content'],str(copy),str(w),str(h),json.dumps(list(edit))],
                            stdin=subprocess.DEVNULL,capture_output=True,encoding='utf8',errors='replace',timeout=25,
                            creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),cwd=tools)
        check(proc.returncode==0,(proc.stderr or '未写入，先重新读取。')[-450:])
        result=json.loads(proc.stdout)
        check(result['saved']==target,'提交记录和候选不一致。')
        st.put(root/'.reel.json',st.encode({**mark,**result}))
        check((root/'film.html').read_bytes()==proposed,'有并行修改，请读取当前工程再合并。')
        return read(folder)['base']
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=['init','bind','read','apply','status'])
    ap.add_argument('folder',type=Path)
    ap.add_argument('--edit-clip',action='append',default=[],help='仅在本人明确要求更改该手动片段时使用，不能修改锁轨')
    ap.add_argument('--base');ap.add_argument('--input',type=Path)
    a=ap.parse_args()
    if a.action in ('init','bind'):activate(a.folder,create=a.action=='init')
    elif a.action=='apply':
        if not a.base or not a.input:ap.error('需要 --base 和 --input')
        print('已写入，版本',apply(a.folder,a.base,a.input,a.edit_clip))
    else:
        info=read(a.folder)
        if a.action=='status':info.pop('film')
        print(json.dumps(info,ensure_ascii=False,indent=2))
if __name__=='__main__':
    try:main()
    except (ValueError,OSError,TypeError,KeyError,subprocess.TimeoutExpired) as e:
        print('剪辑台未完成操作。',e,file=sys.stderr);sys.exit(2)
