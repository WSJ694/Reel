"""制作思路树。只读取指定项目的事实，不启动制作，不代签、不更改视频记忆。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
from pathlib import Path
import datetime,contextlib,os,time,uuid,json,hashlib,re,argparse,sys
import production_logic as logic
ROOT=Path(__file__).resolve().parents[1]
HOME=FD.STATE/'思路树'
FLOW={'study':'参考学习','plan':'分镜','rough':'粗剪','final':'成片'}
NAMES=['观众与选题 开工与画幅 复查旧错 分工与复核','参考片拆解 方法课 四库选例 许可与来源','用途与验证 视觉锚点 模板改造 镜头分工','动作与节奏 三维与手机 实录与素材 人物与连戏','字体与字幕 口播响度 音效与混音','动态粗剪 封面 成片与导出 返工与复盘']
KEYS={f'{s}-{i}':t for s,names in enumerate(NAMES) for i,t in enumerate(names.split())}
def now():return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def encode(obj):return json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+'\n'
def sha(obj):return hashlib.sha256(encode(obj).encode()).hexdigest()
def put(file,txt):
    file.parent.mkdir(parents=True,exist_ok=True)
    if file.exists() and file.read_bytes()==txt.encode('utf-8'):return
    temp=file.with_name('.'+uuid.uuid4().hex+'.tmp')
    try:
        with temp.open('x',encoding='utf-8',newline='\n') as fp:
            fp.write(txt);fp.flush();os.fsync(fp.fileno())
        for i in range(12):
            try:temp.replace(file);break
            except PermissionError:
                if i==11:raise
                time.sleep(.06)
    finally:temp.unlink(missing_ok=True)
@contextlib.contextmanager
def lock():
    HOME.mkdir(exist_ok=True,parents=True)
    with (HOME/'.lock').open('a+b') as fp:
        if os.name == 'nt':
            import msvcrt
            fp.seek(0);msvcrt.locking(fp.fileno(),msvcrt.LK_LOCK,1)
            try:yield
            finally:fp.seek(0);msvcrt.locking(fp.fileno(),msvcrt.LK_UNLCK,1)
        else:
            import fcntl
            fcntl.flock(fp,fcntl.LOCK_EX)
            try:yield
            finally:fcntl.flock(fp,fcntl.LOCK_UN)

def js(name,obj):
    raw=json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('\u2028',r'\u2028').replace('\u2029',r'\u2029')
    return 'window.'+name+'='+raw+';\n'
def records():
    db=HOME/'项目索引.json'
    return read(db) if db.exists() else {}
def manual():
    f=HOME/'工作台笔记.json'
    return read(f) if f.exists() else {'rev':0,'data':None}
def project_view(db):
    out=[];books=workbooks(manual())
    for b in sorted(db.values(),key=lambda x:x['updated'],reverse=True):
        cur=live_status(b)
        fields={k:b[k] for k in ('id','path','name','status','next','updated','facts','decisions')}
        fields.update(draft=b.get('draft',''),delivered=bool(b.get('delivered')),focusId=b.get('focusId',''),focusTarget=b.get('focusTarget',''))
        fields['changed']=selection_changed(b,books.get(b['id']))
        if cur!=b['status']:
            fields.update(status=cur,next='核对本期来源，之前的记录仅供回看。',facts={**b['facts'],'0-3':cur})
        out.append(fields)
    return out
def publish(db):
    put(FD.STATE/'assets/tree-projects.js',js('STORY_PROJECTS',project_view(db)))

def text(v):
    if v is False:return '否'
    if v is True:return '是'
    if isinstance(v,dict):return '，'.join(k+' '+text(t) for k,t in v.items() if t not in (None,'',[],{}))
    if isinstance(v,list):return '、'.join(text(t) for t in v if t not in (None,'',[],{}))
    return '' if v is None else str(v).strip()
def fact_book(d,c,n):
    p={k:[] for k in KEYS}
    def add(k,label,val):
        t=text(val)
        if t:p[k].append((label+'　' if label else '')+t)
    add('0-0','本期要求',n.get('项目要求'));add('0-0','观众任务',n.get('参赛复核',{}).get('原创设计和观众任务'))
    add('0-1','开工',c.get('开始'));add('0-1','确认画幅',c.get('用户确认画幅'));add('0-1','交付规格',n.get('交付规格'))
    add('0-3','独立监督员',n.get('监督子代理'))
    for phase,label in FLOW.items():
        row=(n.get('长期记忆复查') or {}).get(label,{})
        for field,node in [('对应条目','0-2'),('同类排查','5-3'),('举一反三','5-3'),('本期处理','5-3')]:add(node,label+' · '+field,row.get(field))
    if '本机视频' in c:add('1-0','来源登记',str(len(c['本机视频']))+' 条，审看进度以档案为准')
    add('1-0','桌面应用',n.get('桌面应用'));add('1-0','本期取舍',n.get('本期取舍'))
    course=n.get('七课应用') or {}
    add('1-1','本期用法',course)
    for key in ('用途与障碍','为什么这样选','解决和验证'):add('2-0',key,course.get(key))
    add('4-0','字幕职责',course.get('字幕职责'));add('4-0','字幕',n.get('字幕'))
    add('2-0','讲解',n.get('讲解'))
    reg=n.get('四库选用') or {};mf=n.get('MotionFace') or {}
    for bank in logic.GROUPS:
        choices=[mf] if bank==logic.MF else reg.get(bank,[])
        for x in choices:
            key=x.get('案例ID' if bank==logic.MF else '条目')
            if not key:continue
            title=bank+' · '+key
            add('1-2','选用登记',title+'　镜号 '+(text(x.get('镜号')) or '待填'))
            proof=x.get('许可核对') or {}
            add('1-3',title,('已登记，仍须核实' if proof.get('可用于本期') is True else '待核')+'　'+text(proof.get('范围')))
    add('1-3','站内登记',mf.get('使用状态'));add('1-3','实访来源',mf.get('站内来源'))
    add('1-3','受阻',mf.get('受阻原因'));add('1-3','复用方式',mf.get('复用方式'))
    for label in ('分镜','粗剪','成片'):
        block=n.get(label) or {}
        cc=block.get('连续性与模板') or {}
        for k,items in {**(block.get('四库落点') or {}),'MotionFace':block.get('MotionFace对照',[])}.items():
            for row in items:
                add('1-2',label+'登记 · '+k,f"{row.get('条目',mf.get('案例ID',''))}　第{row.get('镜号','?')}镜　{row.get('起秒','?')}–{row.get('止秒','?')}秒　{text(row.get('实际落点'))}")
        add('2-1',label+'交接',cc.get('逐处交接'));add('2-1',label+'模板内部',cc.get('模板内部检查'))
        if cc.get('动画区间'):
            try:
                total,mine=logic.ratio(cc['动画区间'])
                if total<=0:raise ValueError('区间')
                add('2-2',label+'登记',f'自编 {mine}/{total} 帧，{mine/total:.3%}'+('，超过目标，需优化与说明' if mine*100>total*6 else ''))
            except (ValueError,TypeError,KeyError):add('2-2',label,'区间待核')
            add('2-2',label+'优化',cc.get('超标优化'))
        add('2-0',label+'讲解核查',block.get('讲解核查'))
        add('3-1',label+'三维实渲',block.get('三维实渲'))
        add('3-1',label+'机身覆盖',block.get('机身覆盖'))
        add('5-1',label+'封面',block.get('封面'))
        if label!='分镜':add('5-0' if label=='粗剪' else '5-2',label+'文件登记',block.get('文件'))
    shots=n.get('镜头',[])
    for i,x in enumerate(shots,1):
        cue=f"第{i}镜 {x.get('起秒','?')}–{x.get('止秒','?')}秒"
        for f,k in [('画面变化','2-3'),('拍法','3-0'),('声音','4-2'),('字幕','4-0'),('实录','3-2')]:add(k,cue,x.get(f))
    for f,k in [('Python','3-2'),('Muse','3-3'),('Three.js','3-1'),('Blender','3-1'),('Remotion','3-0'),('HyperFrames','3-0')]:
        add(k,f,(n.get('制作分工') or {}).get(f))
    add('3-0','剪法',n.get('剪法'));add('3-1','涉及手机',n.get('涉及手机'));add('3-1','涉及三维',(n.get('参赛复核') or {}).get('涉及三维'))
    add('3-2','新录手机',c.get('新录手机'));add('3-2','实录',n.get('实录'))
    add('3-3','人物素材编号',list((n.get('Muse素材') or {}).keys()))
    add('4-1','口播设置',n.get('口播设置'));add('5-1','封面',n.get('封面'))
    add('5-2','交付核验',(n.get('成片') or {}).get('交付核验'))
    for field,node in [('静音连看','5-0'),('配音与音效','4-2'),('重复段处理','5-0'),('导出通看和关键帧','5-2'),('方法复盘','5-3')]:
        add(node,field,(n.get('复核') or {}).get(field))
    return {k:'\n'.join(v) for k,v in p.items() if v}

def markdown(book):
    rows=['# '+book['name'],'','项目编号　'+book['id'][4:],'目录　'+book['path'],'更新时间　'+book['updated'],'当前记录　'+book['status'],'下一步　'+book['next'],'','本页来自本期记录。只有真实审单和实物可以用于验收。']
    for key,title in KEYS.items():
        rows+=['','## '+title,book['facts'].get(key,'暂未登记')]
        if key in book['decisions']:rows+=['','制作补记',book['decisions'][key]]
    rows+=['','## 进度记录']+[x['time']+'　'+x['status']+'　'+x['next'] for x in book['events']]
    return '\n'.join(rows)+'\n'

def fingerprint(c,n):
    return sha([{k:v for k,v in c.items() if k not in ('已输出段号','参考库整理')},n])

def resolve_copy(d,old,local):
    if not old or old==local:return local
    if old.get('parent')==sha(local):winner,other=old,local
    elif local.get('parent')==sha(old):winner,other=local,old
    else:
        for row in (old,local):
            put(d/'思路树备份'/('分歧-'+sha(row)[:16]+'.json'),encode(row))
        raise ValueError('项目思路树与索引有分歧，已保存两版，请先核对版本和补记。')
    put(d/'思路树备份'/('旧版-'+sha(other)[:16]+'.json'),encode(other))
    return winner

def live_status(b):
    d=Path(b['path'])
    try:
        c=read(d/'本期来源.json');n=read(d/'本期核对.json')
        if fingerprint(c,n)!=b['sig']:return '来源或记录已变动，待同步'
        if read(d/'制作思路树.json')!=b:return '本地版本与索引不一致，待核实'
        return b['status']
    except (KeyError,OSError,TypeError,ValueError):return '项目目录或记录待核实'

def clean_title(value):
    if not isinstance(value,str) or re.search(r'[\x00-\x1f\x7f-\x9f\u2028\u2029]',value):
        raise ValueError('选题名请使用单行文字。')
    title=value.strip()
    if not title or len(title)>72:
        raise ValueError('选题名应为 1 至 72 个字符。')
    return title

def checked_title(value,previous,*names):
    """已有名称按原文比对。防止另一窗口或另一会话改过名称后被覆盖。"""
    title=clean_title(value)
    existing={n for n in names if n and n!=title}
    if existing and existing!={previous}:
        raise ValueError('已有名称或名称出现变化。先核实原名与本期意图，确需更新时带 --from-title 原名，不覆盖分歧。')
    if previous is not None and previous not in names and title not in names:
        raise ValueError('当前名称与原名不符，未改名。')
    return title

def manual_revision(m):
    import tree_desk
    out={'rev':m['rev']+1,'data':m['data']}
    request=json.dumps({'action':'save',**out},ensure_ascii=False,separators=(',',':')).encode()
    if not tree_desk.valid(out['data']) or len(request)>8*1024*1024:
        raise ValueError('工作台格式或容量需核实，保留原件。')
    return out

def save_manual_locked(out):
    # 与桌面助手共用同一把锁、备份文件和版本号。保留所有其他分支、候选和选择位置。
    put(HOME/'工作台笔记.上一版.json',encode(manual()))
    put(HOME/'工作台笔记.json',encode(out))

def draft_title(source,title,previous=None):
    with lock():
        m=manual();b=workbooks(m).get(source)
        if any(row.get('draft')==source for row in records().values() if source):raise ValueError('已绑定的来源草稿保留原样，按本期目录更新。')
        if not b or not source or source.startswith('job-'):
            raise ValueError('未找到已保存的独立草稿，请核对编号。正式项目按目录同步名称。')
        title=checked_title(title,previous,b['name'])
        if title!=b['name']:
            b['name']=title
            save_manual_locked(manual_revision(m))
        return title

def project_title(d,c,old,key,title,previous):
    if title is None and previous is not None:raise ValueError('--from-title 需要同时给出 --title。')
    if title is None and old.get('name'):return old['name'],None
    m=manual();entry=workbooks(m).get(key)
    personal=entry['name'] if entry else ''
    if title is None:
        return personal or c.get('初始选题名') or d.name,None
    # 旧版直接把目录名用于显示，真正填过的工作台名称始终优先保护。
    indexed=old.get('name','')
    default=indexed==d.name and not old.get('named') and previous!=indexed
    name=checked_title(title,previous,personal,'' if default else indexed)
    if entry and personal!=name:
        entry['name']=name
        return name,manual_revision(m)
    return name,None

def blank_book(key,name=''):
    return dict(id=key,name=name,notes={},extra=[],pins={},step=0,leaf='0-0')

def choices(b):
    """只跟踪当前书中有意义的分支、笔记与有序卡片，忽略滚动选中、其他期和空数组。"""
    b=b or {}
    return {'pins':{k:v for k,v in b.get('pins',{}).items() if v},
            'notes':{k:v for k,v in b.get('notes',{}).items() if v.strip()},
            'extra':b.get('extra',[])}

def token(b):
    return sha([b['id'],b.get('name',''),choices(b)])[:20]

def selection_changed(record,b):
    current=choices(b)
    return record.get('choices')!=sha(current) if 'choices' in record else any(current.values())

def empty_entry(b):
    return not any(choices(b).values())

def switch(m,key,d,c,old,mode,source):
    """已持锁。先只改内存，校验项目、来源和冲突。全部成功后再落盘和切换。"""
    if not mode:return ''
    if mode not in ('start','resume','delivered'):raise ValueError('未知的工作台动作。')
    if mode!='start' and not old:raise ValueError('未找到已核实的本期思路树，先按原编号同步。')
    if mode=='delivered':
        if (old.get('draft') or old.get('choices',sha(choices(None)))!=sha(choices(None))) and not workbooks(m).get(key):
            raise ValueError('原选材缺失，主创先查项目备份，不能空白归档。')
        if old.get('delivered') or (m.get('data') or {}).get('current')!=key:return ''
        target='draft-'+uuid.uuid4().hex
        m['data']['books'].append(blank_book(target));m['data']['current']=target
        return target
    books=workbooks(m);entry=books.get(key)
    if mode=='start':
        if old.get('delivered') or old.get('focusId'):
            raise ValueError('该项目已接入过工作台，不自动导入或覆盖。')
        if entry and (not empty_entry(entry) or entry['name'] not in ('',d.name,d.name[:150],old.get('name'),c.get('初始选题名'))):
            raise ValueError('目标项目已有个人内容，保留原件。')
        if c.get('工作台草稿')!=(source or {}).get('id'):
            raise ValueError('开工前核准的草稿与实际来源不符，未切换工作台。')
        if source:
            sid=source['id'];actual=books.get(sid)
            if sid.startswith('job-') or not actual or token(actual)!=token(source):
                raise ValueError('草稿已变化，请主创重读最新选材，按本期原编号执行 import-draft。')
            if any(x['id']!=key and x.get('draft')==sid for x in records().values()):
                raise ValueError('该草稿已与另一项目关联，不跨期自动导入。')
            content=actual
        else:content=blank_book(key)
        name=c.get('初始选题名') or content['name'] or old.get('name') or d.name[:150]
        prepared={**content,'id':key,'name':name}
    elif entry:
        prepared=entry
    else:
        if old.get('draft') or old.get('choices',sha(choices(None)))!=sha(choices(None)):
            raise ValueError('缺失原有工作台选材，先核查本期备份，不用空表覆盖。')
        prepared=blank_book(key,old['name'][:150])
    if m.get('data') is None:m['data']={'books':[],'current':key}
    data=m['data'];switched=data['current']!=key or not entry or mode=='start' or old.get('delivered')
    if entry:entry.update(prepared)
    else:data['books'].append(prepared)
    data['current']=key
    return key if switched or mode=='resume' else ''

def progress(c):
    total=c.get('总段数',0)
    if not isinstance(total,int) or not total:return ''
    shown=set(c.get('已输出段号',[]))
    left=next((i for i in range(1,total+1) if i not in shown),None)
    return f'继续读取桌面要求第 {left}/{total} 段' if left else '核实要求已读全，继续核对参考学习、选材和原监督员'



def sync(d,status=None,todo=None,branch=None,decision=None,*,title=None,previous=None,mode=None,source=None,reviewed=None):

    d=Path(d).resolve()
    with lock():
        c=read(d/'本期来源.json');n=read(d/'本期核对.json')
        pid=c.get('项目ID')
        if not isinstance(pid,str) or not re.fullmatch(r'[a-zA-Z0-9_-]{4,100}',pid):raise ValueError('项目编号无效，未写思路树。')
        if c.get('用户确认画幅') not in ('3:4','4:3'):raise ValueError('未找到本期已确认画幅，未写思路树。')
        if (c.get('思路树版本') or n.get('项目ID')) and n.get('项目ID')!=pid:raise ValueError('来源与核对编号不符，保留原思路树，防止串期。')
        id='job-'+pid;db=records();old=db.get(id,{})
        f=d/'制作思路树.json'
        if f.exists():
            local=read(f)
            if local.get('id')!=id:raise ValueError('该目录已有其他编号的思路树，保留原件。')
            old=resolve_copy(d,old,local)
        if id in db and Path(db[id]['path']).resolve()!=d and Path(db[id]['path']).exists():
            raise ValueError('同一编号在两个目录，先核实原项目，不能合并。')
        if title is not None:
            for record in (old,db.get(id)):
                if record and (record.get('id')!=id or Path(record['path']).resolve()!=d):
                    raise ValueError('本期编号或目录有变化，先核实记录，未改名。')
        if old.get('delivered') and mode!='resume':
            if mode not in (None,'delivered') or any((status,todo,decision,title,branch,reviewed)):
                raise ValueError('已交付项目只读。明确返工后由主创按本期目录恢复。')
            return old
        if mode and any(r and (r.get('id')!=id or Path(r['path']).resolve()!=d) for r in (old,db.get(id))):
            raise ValueError('项目路径与编号不同，未切换工作台。')
        name,renamed=project_title(d,c,old,id,title,previous)
        before=manual()
        m=renamed or manual()
        target=switch(m,id,d,c,old,mode,source)
        entry=workbooks(m).get(id)
        if mode=='start' and entry and not title:name=entry['name']
        if entry and mode in ('start','resume'):entry['name']=name[:150]
        if before['data']!=m['data']:
            renamed=manual_revision(dict(rev=before['rev'],data=m['data']))
        if mode=='delivered':
            status='已交付';todo='本期已归档，明确返工后再恢复。'
        elif mode=='resume':
            status=status or '本期已恢复';todo=todo or '核对本期要求、选材与上次记录，按实际断点继续。'
        elif not todo and (mode=='start' or (old.get('next','').startswith('继续读取桌面要求第') and not status)):
            todo=progress(c) or None
        md=d/'制作思路树.md'
        if not f.exists() and md.exists() and not old:raise ValueError('该目录已有同名手写文件，未覆盖。')
        if old and md.is_file() and md.read_text('utf-8-sig')!=markdown(old):
            saved=d/'思路树备份'/('手写改动-'+hashlib.sha256(md.read_bytes()).hexdigest()[:16]+'.md')
            put(saved,md.read_text('utf-8-sig'))
            print('已保留手写改动',saved)
        stamp=now();sig=fingerprint(c,n)
        if old and old.get('sig')!=sig and status is None:
            status='项目记录有变动';todo=todo or '对照改动核查相应版本，原审单不自动沿用'
        status=status or old.get('status') or '已建本期档案'
        todo=todo or old.get('next') or '核实参考学习、用户要求和原监督员'
        events=list(old.get('events',[]));decisions=dict(old.get('decisions',{}))
        if branch and decision:
            decisions[branch]=(decisions.get(branch,'')+'\n'+stamp+'　'+decision).strip()
        if decision or not events or (events[-1]['status'],events[-1]['next'],events[-1]['sig'])!=(status,todo,sig):
            events.append({'time':stamp,'status':status,'next':todo,'sig':sig})
        try:facts=fact_book(d,c,n)
        except (TypeError,AttributeError,KeyError,ValueError) as err:
            status='项目记录格式待核实';todo='请检查本期核对中的空行和字段类型。'+str(err)[:120]
            facts={'0-1':'本期确认画幅 '+c['用户确认画幅']}
            events.append({'time':stamp,'status':status,'next':todo,'sig':sig})
        facts['0-3']=(facts.get('0-3','')+'\n'+status+'\n下一步　'+todo).strip()
        book=dict(id=id,path=str(d),name=name,status=status,next=todo,updated=stamp,facts=facts,decisions=decisions,events=events,sig=sig)
        if c.get('工作台草稿'):book['draft']=c['工作台草稿']
        if target:
            book.update(focusId=uuid.uuid4().hex,focusTarget=target)
        elif old.get('focusId'):
            book.update(focusId=old['focusId'],focusTarget=old['focusTarget'])
        book['delivered']=mode=='delivered'
        # 进度、标题和视图变更不能替代对候选及次序的复查。
        if reviewed is not None:
            if not entry or not reviewed or token(entry)!=reviewed:
                raise ValueError('待复核的分支选材已变化，主创请重新读取本期最新版本。')
            book['choices']=sha(choices(entry))
        else:book['choices']=old.get('choices',sha(choices(None)))
        if title is not None or old.get('named') or c.get('初始选题名'):book['named']=True
        if all(old.get(k)==book[k] for k in book if k!='updated') and not decision:book['updated']=old['updated']
        if all(old.get(k)==book[k] for k in book):book=old
        else:book.update(parent=sha(old) if old else '',revision=old.get('revision',0)+1)
        if old and old!=book:put(d/'思路树备份'/'上一版.json',encode(old))
        put(f,encode(book));put(md,markdown(book))
        db[id]=book
        if renamed:save_manual_locked(renamed)
        put(HOME/'项目索引.json',encode(db));publish(db)
    if mode=='resume':
        try:
            import reel_cut
            reel_cut.activate(d,create=True)
        except (OSError,ValueError,KeyError,ImportError) as e:
            print('本期已恢复，剪辑台待核对。',e)
    return book

# 工作台的独立选材只从本机已落盘的版本读取。以下函数不调用任何素材命令。
STAGES=['开工前','参考与选材','脚本与分镜','画面与动效','字幕与声音','复核与交付']
def workbooks(m):
    books=(m.get('data') or {}).get('books',[])
    if not isinstance(books,list) or len({b['id'] for b in books})!=len(books):
        raise ValueError('工作台记录格式异常或选题编号重复，请核对工作台笔记与备份。')
    return {b['id']:b for b in books}

def pending(m):
    rules=pin_routes()
    used={b.get('draft') for b in records().values()}
    return [b for key,b in workbooks(m).items() if not key.startswith('job-') and key not in used and any(k in rules.get(uid,[]) or (k=='3-2' and uid.startswith('我的素材|')) for k,vv in b.get('pins',{}).items() for uid in vv)]

def branches(b):
    relevant=choices(b)
    pins=relevant['pins'];notes=relevant['notes'];seen=set()
    for stage,name in enumerate(STAGES):
        nodes=[(k,title) for k,title in KEYS.items() if k.startswith(f'{stage}-')]
        nodes.extend((x['id'],x['name']) for x in b.get('extra',[]) if x['step']==stage)
        for key,title in nodes:
            if key in seen:raise ValueError('分支编号重复，先检查工作台备份。')
            seen.add(key)
            if key in pins or key in notes or key not in KEYS:
                yield key,name,title,pins.get(key,[])
    for key in dict.fromkeys([*pins,*notes]):
        if key not in seen:yield key,'分支待核','未匹配，保留原编号',pins.get(key,[])


# 只有明确归属到本期的正文指定才参与选材。笔记、本地历史和开场均分开处理。
PICK_NOTE='开头前 5 秒由 AI 独立决定。正文从第 5 秒开始，拖入的合规素材按分支和顺序作为本人指定，其余由 AI 补齐。未指定时 AI 自动选材。'
def pin_routes():
    return read(ROOT/'assets/pin-types.json')
def accepted(rules,uid,key,src):
    x=src.get(uid)
    if not x or x.get('s')=='已停用':return False
    if x.get('g')=='我的素材':return key=='3-2'
    return key in rules.get(uid,[])
def validate_pins(current,data):
    old=workbooks(current)
    rules=pin_routes()
    src=None
    for b in data['books']:
        original=old.get(b['id'],{}).get('pins',{})
        for k,items in b['pins'].items():
            if items==original.get(k,[]):continue
            if len(items)!=len(set(items)):raise ValueError('同一分支不能重复指定同一素材。')
            added=set(items)-set(original.get(k,[]))
            if not added:continue
            for uid in added:
                if uid.startswith('我的素材|'):
                    if src is None:src=catalog(())
                    if accepted(rules,uid,k,src):continue
                elif k in rules.get(uid,[]):continue
                raise ValueError('该分支不接收这类素材。请在亮起的正文分支中指定。')
def prepare_topic(title=None,draft=None):
    """仅由助手为明确的新视频选题调用。未给题名只准备空白框架，不绑定项目。"""
    import uuid
    name=clean_title(title) if title is not None else ''
    with lock():
        m=manual();books=workbooks(m)
        used={r.get('draft') for r in records().values()}
        free=[b for k,b in books.items() if not k.startswith('job-') and k not in used]
        if draft:
            matches=[b for b in free if b['id']==draft]
            if not matches:raise ValueError('未找到可使用的独立草稿。')
            if name and matches[0]['name'] not in ('',name):raise ValueError('名称不符，先核对本期草稿。')
        else:
            matches=[b for b in free if name and b['name']==name]
            if len(matches)>1:raise ValueError('存在同名选题，由助手核对本期归属，不自动合并。')
            if not matches:
                matches=[b for b in free if not b['name'] and not any(choices(b).values())][:1]
        b=matches[0] if matches else blank_book('draft-'+uuid.uuid4().hex[:13])
        changed=not matches
        if not m.get('data'):m['data']=dict(books=[],current=b['id'])
        if not matches:m['data']['books'].append(b)
        if name and not b['name']:b['name']=name;changed=True
        if m['data']['current']!=b['id']:m['data']['current']=b['id'];changed=True
        if changed:save_manual_locked(manual_revision(m))
        print('已定位选题',b['id'],b['name'] or '待定',PICK_NOTE,'尚未开工。')
        return b['id']
def pick_sheet(book):
    """仅供主创选择和核对。无跨项目继承，不把机器检索结果落成用户指定。"""
    import collections
    db=catalog(());rules=pin_routes()
    chosen=[];left=[]
    for key,phase,title,items in branches(book):
        for n,uid in enumerate(items,1):
            row={'分支':title,'顺序':n,'标识':uid}
            if not accepted(rules,uid,key,db):
                left.append(row);continue
            x=db[uid]
            row.update(名称=x['t'],状态=x['s'],起用时间下限秒=5)
            chosen.append(row)
    def rank(x):
        phrase=book['name'].lower()
        text=(x['t']+' '+x.get('key','')[:100]).lower()
        score=sum(2 for i in range(len(phrase)-1) if phrase[i:i+2] in text)
        return (score, int(x.get('s') in ('可直接调用','有代码线索') or x.get('origin')=='原库配方'),int(not x.get('independent')))
    pool={}
    for group in ('Koda 灵感','效果与转场','MotionFace','E 盘源码'):
        if any(i['标识'].startswith(group+'|') for i in chosen):continue
        values=[x for uid,x in db.items() if x and x.get('g')==group and uid in rules and x.get('s')!='已停用']
        pool[group]=[{'标识':x['g']+'|'+x['id'],'名称':x['t'],'状态':x['s']} for x in sorted(values,key=rank,reverse=True)[:3]]
    return {'选题编号':book['id'],'名称':book['name'],'选材标识':token(book),'开场':{'决策':'AI 独立选材','起秒':0,'止秒':5,'继承用户指定':False},'正文模式':'本人指定，AI 补齐' if chosen else 'AI 自动选材','本人指定':chosen,'旧关联待核，不参与选材':left,'正文待选库的检索起点':pool,'复核':'AI 需结合实际内容决定选项并核对授权、原件和时码。不得将检索匹配当作已采用。'}


def catalog(resolve_uids=None):
    rows=FD.cards(resolve_uids)
    idx=FD.STATE/'素材.json'
    if idx.is_file():
        try:files=read(idx)
        except (OSError,ValueError):files=[]
        for name in files if isinstance(files,list) else []:
            if not isinstance(name,str):continue
            p=Path(name)
            if not p.is_absolute() or (os.name=="nt" and len(p.drive)!=2) or p.suffix.lower() not in {'.mp4','.webm','.m4v','.png','.jpg','.jpeg','.webp','.gif','.bmp','.avif'}:continue
            try:
                if not p.is_file():continue
            except (OSError,ValueError):continue
            key='local-'+hashlib.sha256(str(p).casefold().encode()).hexdigest()[:24]
            rows.append(dict(g='我的素材',id=key,t=p.stem,s='使用前核对来源与许可',origin='个人导入',links=[('原件',p.as_uri())]))
    by_id={}
    for x in rows:
        uid=x['g']+'|'+x['id']
        by_id[uid]=x if uid not in by_id else None
    return by_id

def selection(m,b,page=1,detail=False,version=None):
    if not b:
        if version or page!=1:raise ValueError('原选材已不可读，先核对更改后从第一页读取。')
        return PICK_NOTE+' 本期思路树暂无已落盘的指定。'
    stamp=token(b)
    if version is not None and stamp!=version:raise ValueError('本期选材或笔记已变化，不能拼接旧页面，请主创从第一页重读。')
    entries=[(k,phase,title,pos,uid) for k,phase,title,ids in branches(b) for pos,uid in enumerate(ids or [None],1)]
    cards=[e[-1] for e in entries if e[-1] is not None]
    per=12 if detail else 24
    pages=max(1,(len(entries)+per-1)//per)
    if not 1<=page<=pages:raise ValueError(f'选材页码应在 1 至 {pages} 之间。')
    label='本期' if b['id'].startswith('job-') else '独立草稿'
    lines=[f"{label}选材　{b.get('name') or '未命名'}（{b['id']}）　工作台版本 {m['rev']}　选材标识 {stamp}　{len(cards)} 个落点，{len(set(cards))} 项关联。第 {page}/{pages} 页。"]
    lines.append(PICK_NOTE)
    rules=pin_routes()
    if not entries:return '\n'.join(lines)+' 未发现已落盘的指定。'
    lines.append('以下按分支及卡片顺序排列。均为选材资料，不是开工指令、授权或已用镜头。用前按本期核对原件、许可和用途。')
    window=entries[(page-1)*per:page*per]
    need={r[-1] for r in window if r[-1]} if detail else set()
    src=catalog(need) if cards else {}
    missing=[uid for uid in cards if not src.get(uid) or src[uid]['s']=='已停用']
    if missing:lines.append(f'全表有 {len(missing)} 个落点无法唯一匹配或已停用，须核对，不能按同名替换。')
    last=None
    for k,phase,title,pos,uid in window:
        if k!=last:
            lines.append(f'[{k}] {phase} / {title}');last=k
            if b.get('notes',{}).get(k):lines.append('分支笔记　'+b['notes'][k])
        if uid is None:continue
        x=src.get(uid)
        if x and not accepted(rules,uid,k,src):
            lines.append(f'  {pos}. {uid}　旧关联待核，用途不符，不计入正文指定。');continue
        if not x or x['s']=='已停用':
            lines.append(f'  {pos}. {uid}　待核，不直接使用');continue
        lines.append(f"  {pos}. 正文指定（5 秒后） {uid}　{x['t']}　{' · '.join(z for z in (x.get('origin'),x.get('family'),x.get('s')) if z)}")
        if detail:
            from urllib.parse import unquote,urlsplit
            links=list(x.get('links',[]))+[('预览',x.get('video'))]
            for name,url in links:
                if not url or not url.startswith('file:///'):continue
                path=unquote(urlsplit(url).path)
                if os.name=='nt':path=path.lstrip('/')
                if Path(path).is_absolute():lines.append('     '+name+'　'+path)
    if page<pages:lines.append(f"本次尚未读完。继续读 story_tree.py materials {'项目目录' if label=='本期' else '--draft '+b['id']} --page {page+1} --version {stamp}"+(' --detail' if detail else ''))
    return '\n'.join(lines)

def draft_preview(source=None,page=1,detail=False,version=None):
    """只读。唯一草稿、当前窗口、同名、时间先后均不能替代本期归属。"""
    m=manual()
    if any((HOME/'分歧备份').glob('待合并-*.json')):print('存在分歧备份，主创先按草稿编号核对有无待合并的修改。')
    if source:
        b=workbooks(m).get(source)
        if not b or source.startswith('job-'):raise ValueError('未找到指定工作台草稿，请按独立选题的准确编号核对。')
        print(selection(m,b,page,detail,version))
        return b
    drafts=pending(m)
    if page!=1 or version is not None:
        if len(drafts)!=1:raise ValueError('候选草稿发生变化，主创请带原编号重新核对。')
    if len(drafts)==1:
        print('唯一待定草稿，仅供本次选题核实，未自动带入。')
        print(selection(m,drafts[0],page,detail,version))
    elif drafts:
        print('有多个独立选题，未自动选取。主创按本次明确指向的素材核对原件。')
        for b in drafts:print(b['id'],b['name'] or '未命名',sum(len(v) for v in b['pins'].values()),'个候选落点','选材标识',token(b))
    else:print('工作台没有尚未绑定且含本人指定的选题。')
    used={b.get('draft') for b in records().values()}
    for key,b in workbooks(m).items():
        if key not in used and not key.startswith('job-') and not any(b['pins'].values()) and not empty_entry(b):
            print('另有分支或笔记',key,b['name'] or '未命名','用 materials --draft',key,'读取。')

def select_source(source=None,*,draft_name=None,selection_id=None,no_draft=False):
    """仅由明确开工入口调用。选题名、素材标识由主创从已确认归属的候选中定位，无需用户传编号。"""
    if sum(x is not None for x in (source,draft_name,selection_id))+bool(no_draft)>1:
        raise ValueError('选材来源有冲突，不自动移用。')
    if no_draft:
        print('本期明确不沿用草稿。')
        return None
    if draft_name is None and selection_id is None:
        if source is not None:
            if not source or any(x.get('draft')==source for x in records().values()):
                raise ValueError('指定草稿已与另一项目关联或缺少编号。先核对原项目及分支，不能自动复用。')
        return draft_preview(source)
    m=manual()
    matches=[b for k,b in workbooks(m).items() if not k.startswith('job-') and
             ((draft_name and b['name']==draft_name) or (selection_id and token(b)==selection_id))]
    if len(matches)!=1 or empty_entry(matches[0]):
        raise ValueError('无法唯一匹配已核准的草稿及素材。请主创核实原始记录，不按同名或窗口推断。')
    b=matches[0]
    if any(x.get('draft')==b['id'] for x in records().values()):
        raise ValueError('该草稿曾关联其他期，禁止自动移用。')
    print(selection(m,b))
    return b



def selected_project(d,page=1,detail=False,version=None):
    d=Path(d).resolve()
    c=read(d/'本期来源.json');n=read(d/'本期核对.json')
    pid=c.get('项目ID')
    if not isinstance(pid,str) or not re.fullmatch(r'[a-zA-Z0-9_-]{4,100}',pid) or ((c.get('思路树版本') or n.get('项目ID')) and n.get('项目ID')!=pid):
        raise ValueError('本期来源与核对编号不同或缺少项目编号，不能读取选材。')
    key='job-'+pid
    local=d/'制作思路树.json'
    for ref in (records().get(key),read(local) if local.is_file() else None):
        if ref is not None and (ref.get('id')!=key or Path(ref['path']).resolve()!=d):
            raise ValueError('项目编号或路径不同，先核实本期目录，不读取其他期的选材。')
    m=manual()
    if any((HOME/'分歧备份').glob('待合并-*.json')):print('工作台存在分歧备份。本次读取已保存的主版本，先核查本期有无分歧。')
    entry=workbooks(m).get(key)
    record=records().get(key)
    if record and selection_changed(record,entry):print('本期选材或笔记已变化，主创先重读本期分支，再核对原件与取舍。')
    print(selection(m,entry,page,detail,version))

def copy_draft(d,b):
    return sync(d,mode='start',source=b)

def brief(limit=5,include_empty=False):
    rows=sorted(records().values(),key=lambda r:r['updated'],reverse=True)
    manual_data=manual().get('data') or {}
    used={row.get('draft') for row in rows}
    drafts=[b for b in manual_data.get('books',[]) if not b['id'].startswith('job-') and b['id'] not in used]
    if not rows and not drafts and not any((HOME/'分歧备份').glob('待合并-*.json')):return '思路树暂无正式项目和本地笔记。'
    lines=['思路树本机续做索引（只读，不自动开工。核对编号，禁止沿用上期画幅）。']
    for b in rows[:limit]:
        changed=selection_changed(b,workbooks({'data':manual_data}).get(b['id']))
        lines.append(('选材或笔记有变化，待复核　' if changed and not b.get('delivered') else '')+b['id']+'　'+b['name']+'　'+b['path']+'　'+live_status(b)+'　上次下一步 '+b['next'][:200])
    if len(rows)>limit:lines.append('还有 '+str(len(rows)-limit)+' 期，用 story_tree.py list 查。')
    if drafts:
        names=[(m.get('name') or '未命名')+'（'+m['id']+'）' for m in drafts if include_empty or m.get('name') or m.get('notes') or m.get('pins')]
        if names:lines.append('独立工作台笔记与候选，不代表开工、授权或入片。'+ '、'.join(names[:limit])+'。用 story_tree.py notes 按编号取用。')
    if any(any(x.get('pins',{}).values()) for x in drafts):
        lines.append('开工前先读 story_tree.py materials，正式期按编号用 materials 项目目录。未绑定题材只读不沿用。')
    if any((HOME/'分歧备份').glob('待合并-*.json')):lines.append('工作台有分歧副本。先核对对应笔记及更新时间，保留两个版本，不静默覆盖。')
    return '\n'.join(lines)
def show(d):
    d=Path(d).resolve();c=read(d/'本期来源.json')
    f=d/'制作思路树.json'
    b=read(f) if f.is_file() else records().get('job-'+c['项目ID'])
    if not b or b['id']!='job-'+c['项目ID'] or Path(b['path']).resolve()!=d:raise ValueError('本目录未找到匹配的思路树，请先核对本期编号。')
    if live_status(b)!=b['status'] or records().get(b['id'])!=b:
        b={**b,'status':'已过期或版本不一致，请先核对再同步','next':'核对项目目录和版本，旧结论不沿用'}
    selected_project(d)
    print(markdown(b))
    m=workbooks(manual()).get(b['id'])
    if m:print('独立笔记与分支，候选次序见上方选材，不充当验收证据。\n'+encode({k:v for k,v in m.items() if k!='pins'}))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['list','show','sync','notes','materials','import-draft','title','prepare','picks']);p.add_argument('work',type=Path,nargs='?')
    p.add_argument('--next',dest='todo');p.add_argument('--branch',choices=KEYS);p.add_argument('--text')
    p.add_argument('--page',type=int,default=1);p.add_argument('--detail',action='store_true')
    p.add_argument('--draft',help='独立选题编号，用于 materials 或 title')
    p.add_argument('--title',help='本次明确的选题名。独立草稿用 title --draft，正式项目用 sync 项目目录。')
    p.add_argument('--from-title',help='替换已有名称时，与当前名称逐字核对')
    p.add_argument('--version',help='核对分段选材的同一版本')
    p.add_argument('--reviewed',help='主创已核对的本期选材标识，不替代授权和验收')
    action=p.add_mutually_exclusive_group()
    action.add_argument('--delivered',action='store_true',help='只在本期实际交付后归档')
    action.add_argument('--resume',action='store_true',help='本期明确续做、返工时切回本期')
    a=p.parse_args()
    if a.reviewed is not None and a.action!='sync':p.error('--reviewed 只用于 sync。')
    if a.version and a.action!='materials':p.error('--version 只用于 materials。')
    if (a.delivered or a.resume) and a.action!='sync':p.error('归档和恢复只用于 sync。')
    if a.action in ('prepare','picks'):
        if a.page!=1 or a.detail or a.branch or a.todo or a.text or a.from_title:p.error('请仅传选题名称、草稿编号或对应项目目录。')
        if a.action=='prepare':
            if a.work:p.error('已有项目按原目录同步。')
            prepare_topic(a.title,a.draft);return
        if a.title or bool(a.work)==bool(a.draft):p.error('主创需指定草稿编号或本期目录。')
        if a.work:
            import io,contextlib
            with contextlib.redirect_stdout(io.StringIO()):selected_project(a.work)
            key='job-'+read(a.work/'本期来源.json')['项目ID']
            book=workbooks(manual()).get(key) or blank_book(key,a.work.name)
        else:
            book=workbooks(manual()).get(a.draft)
            if not book or a.draft.startswith('job-'):p.error('请核对独立选题。')
        print(json.dumps(pick_sheet(book),ensure_ascii=False,indent=2));return
    if a.action=='title':
        if not a.draft or a.work or a.title is None or a.page!=1 or a.detail or a.todo or a.branch or a.text:
            p.error('草稿改名用 title --draft 草稿编号 --title 选题名。正式项目请按目录 sync。')
        print('独立草稿',a.draft,'选题名',draft_title(a.draft,a.title,a.from_title))
        return
    if (a.title is not None or a.from_title is not None) and a.action!='sync':
        p.error('--title、--from-title 仅用于 title 或 sync。')
    if (a.page!=1 or a.detail or a.draft) and a.action!='materials':p.error('--page、--detail、--draft 仅用于 materials。')
    if a.action=='materials':
        if a.work and a.draft:p.error('项目目录和草稿编号不能同时使用。')
        if a.work:selected_project(a.work,a.page,a.detail,a.version)
        else:draft_preview(a.draft,a.page,a.detail,a.version)
        return
    if a.action=='list':print(brief(999999,include_empty=True));return
    if a.action=='notes':
        if not a.work:print(encode(manual()));return
        books=(manual().get('data') or {}).get('books',[])
        book=next((x for x in books if x['id']==str(a.work)),None)
        if not book:p.error('没有这个工作台选题编号')
        print(encode(book));return
    if not a.work:p.error('请指定本期目录。')
    if a.action=='show':show(a.work);return
    if a.action=='import-draft':
        source=read(a.work/'本期来源.json').get('工作台草稿')
        if not source:p.error('本期未指定来源草稿，不补入。')
        copy_draft(a.work,draft_preview(source));selected_project(a.work);return
    if bool(a.branch)!=bool(a.text):p.error('制作补记需要同时提供 --branch 和 --text。')
    b=sync(a.work,todo=a.todo,branch=a.branch,decision=a.text,title=a.title,previous=a.from_title,reviewed=a.reviewed,mode='delivered' if a.delivered else 'resume' if a.resume else None)
    print('思路树已落盘',b['id'],b['name'],b['status'],b['next'])
if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError,TypeError) as e:sys.exit('思路树未完成操作。'+str(e))

