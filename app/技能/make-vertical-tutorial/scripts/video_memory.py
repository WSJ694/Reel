"""本机视频长期记忆。每次修订追加一版，查询与读取不会启动视频制作。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
from pathlib import Path
import argparse,contextlib,datetime,hashlib,json,os,re,sqlite3,sys,tempfile,unicodedata
ROOT=FD.STATE
HOME=ROOT/'长期记忆'
DB=HOME/'video.sqlite3'
FIELDS='退回稿 应用 项目ID 阶段 标题 分类 禁止做 记录类型 问题 原因 做法 举一反三 验证 换路 来源 范围 状态 结果 凭据 标签 尝试'.split()
STATUS=['用户要求','待处理','待复验','已复验','已停用']
def dump(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)
def norm(v):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',v).casefold())
def hashof(x):
    return hashlib.sha256(dump(x).encode()).hexdigest()
def clock():
    return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
def atomic(p,t):
    p.parent.mkdir(parents=True,exist_ok=True)
    if p.is_file() and p.read_text('utf8')==t:return
    fd,tmp=tempfile.mkstemp(dir=p.parent,prefix='.memory-')
    try:
        with os.fdopen(fd,'w',encoding='utf-8',newline='\n') as g:
            g.write(t);g.flush();os.fsync(g.fileno())
        os.replace(tmp,p)
    finally:
        if Path(tmp).exists():Path(tmp).unlink()
@contextlib.contextmanager
def connect(write=False,first=False):
    if not DB.exists() and not first and not (HOME/'修订历史.json').is_file():
        if write:first=True
        else:
            c=sqlite3.connect(':memory:')
            c.execute('CREATE TABLE ledger(seq INTEGER PRIMARY KEY, key TEXT, rev INTEGER, created TEXT, data TEXT)')
            try:yield c
            finally:c.close()
            return
    if not DB.exists() and not first:raise ValueError('长期记忆主库缺失，请核对长期记忆/修订历史.json。禁止以空库覆盖。')
    if first:DB.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(DB if write else DB.as_uri()+'?mode=ro',uri=not write,timeout=12,isolation_level=None)
    try:
        if write:c.execute('BEGIN IMMEDIATE')
        if first:
            c.execute('CREATE TABLE IF NOT EXISTS ledger(seq INTEGER PRIMARY KEY, key TEXT NOT NULL, rev INTEGER NOT NULL, created TEXT NOT NULL, data TEXT NOT NULL, UNIQUE(key,rev))')
        yield c
        if write:c.commit()
    except Exception:
        if write:c.rollback()
        raise
    finally:c.close()
def rows(c,history=False):
    sql='SELECT key,rev,created,data FROM ledger'
    if not history:sql+=' WHERE seq IN (SELECT max(seq) FROM ledger GROUP BY key)'
    return [dict({**META,"禁止做":"","记录类型":"旧版记录",**json.loads(data)},编号=k,版本=v,更新=t) for k,v,t,data in c.execute(sql+' ORDER BY seq')]
def snapshot():
    with connect() as c:return rows(c)
def live(items):return [x for x in items if x['状态']!='已停用']
def version(items):
    return hashof([[x['编号'],x['版本'],hashof(x)] for x in live(items)])[:16]
def publish():
    # 写锁只用于按顺序发布快照，防止两个对话覆盖较新的导出。
    with connect(True) as c:
        hist=rows(c,True);latest=rows(c)
        # 工作台按条目显示修订轨迹。完整历史在本机 JSON 保留。
        past={}
        for v in hist:
            past.setdefault(v['编号'],[]).append({k:v[k] for k in ('版本','更新','记录类型','状态','标题','禁止做','做法','结果','范围','来源','凭据')})
        data=dict(negatives=negative_index(latest),version=version(latest),items=list(reversed(latest)),revisions=len(hist),history={k:v[:-1] for k,v in past.items() if len(v)>1})
        backup={'schema':1,'sha256':hashof(hist),'history':hist}
        atomic(ROOT/'长期记忆/修订历史.json',json.dumps(backup,ensure_ascii=False,indent=1))
        atomic(ROOT/'assets/memory.js','window.VIDEO_MEMORY='+dump(data).replace('<',r'\u003c').replace('\u2028',r'\u2028').replace('\u2029',r'\u2029')+';')
        return data
def blocked(x):
    return x.get('状态')!='已停用' and bool(x.get('禁止做','').strip())
def scope_name(x):
    mode=x['应用']
    if mode=='仅本期':return mode+' '+x['项目ID']
    if mode=='待明确':return '范围待核，不自动套用'
    return mode
# 退回记录与纠错共用 M 编号，只有明确反馈或附加旧稿才会产生新退回记录。
DRAFT_TYPES={'.jpg':'图片','.jpeg':'图片','.png':'图片','.webp':'图片','.mp4':'视频','.mov':'视频','.webm':'视频','.wav':'音频','.mp3':'音频','.m4a':'音频','.ogg':'音频'}
def draft_path(name,after=False):
    if not re.fullmatch(r'[0-9a-f]{64}\.[a-z0-9]+',name) or Path(name).suffix not in DRAFT_TYPES:raise ValueError('无效的旧稿文件名')
    return ROOT/'禁止做'/('修改后' if after else '退回稿')/name
def filedigest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save_draft(src,after=False):
    import shutil
    p=Path(src)
    ext=p.suffix.lower()
    if ext not in DRAFT_TYPES or not p.is_file() or p.stat().st_size<1:raise ValueError('请提供真实本机图片、音频或视频旧稿。没有原件时保留文字反馈。')
    name=filedigest(p)+ext;target=draft_path(name,after)
    target.parent.mkdir(parents=True,exist_ok=True)
    if not target.exists():
        with tempfile.NamedTemporaryFile(dir=target.parent,delete=False) as tmp:
            temp=Path(tmp.name)
            try:
                with p.open('rb') as f:shutil.copyfileobj(f,tmp,1024*1024)
            except BaseException:
                tmp.close();temp.unlink(missing_ok=True);raise
        try:
            if filedigest(temp)!=name.split('.')[0]:raise ValueError('旧稿在复制时发生变化，请先固定原版本')
            os.replace(temp,target)
        finally:temp.unlink(missing_ok=True)
    if filedigest(target)!=name.split('.')[0]:raise ValueError('已有退回稿校验失败，请保留数据并核查')
    return name
# 每个退回轮次有自己的一份不可被后续轮次覆盖的实物对照。
PAIR_FIELDS=('问题','原因','做法','举一反三','验证')
def validate_pair(d):
    p=d.get('对照')
    if p is None:return
    if not isinstance(p,dict):raise ValueError('对照数据格式异常')
    for k in PAIR_FIELDS:
        if not isinstance(p.get(k),str) or not norm(p[k]) or norm(p[k]) in ('待填','同上','无','已改','已完成','已检查','待复查'):raise ValueError('请按本轮实际情况补充'+k)
    if len({norm(p[k]) for k in PAIR_FIELDS})!=len(PAIR_FIELDS):raise ValueError('问题、原因、做法、举一反三和验证分别记录')
    f=p.get('文件','')
    if f:
        draft_path(f,True)
        if d.get('文件') and f.partition('.')[0]==d['文件'].partition('.')[0]:raise ValueError('修改前后文件内容相同，请定位正确版本')
    for k in ('前起秒','后起秒'):
        v=p.get(k,0)
        if type(v) not in (int,float) or not 0<=v<1e7:raise ValueError('请填写有效的前后开始秒数')
    if p['状态'] not in ('待补齐','待复验','已复验'):raise ValueError('对照状态不正确')
    if p['状态']=='已复验' and (not d.get('文件') or not f or not isinstance(p.get('凭据'),str) or not norm(p['凭据'])):
        raise ValueError('对照已复验需要两侧实物及凭据')
def audio_peaks(path):
    # 从已有音频提取等时窗绝对峰值，仅生成缩略波形，既不改原件也不保存解码音频。
    import array,subprocess
    try:
        r=subprocess.run(['ffmpeg','-nostdin','-v','error','-i',str(path),'-vn','-ac','1','-ar','2000','-t','600','-f','s16le','pipe:1'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=30,check=True)
        a=array.array('h',r.stdout)
        if not a:return []
        n=min(128,len(a))
        return [int(100*max(map(abs,a[i*len(a)//n:(i+1)*len(a)//n]))/32768) for i in range(n)]
    except (OSError,ValueError,subprocess.SubprocessError):return []
def pair(key,turn,notes,before=None,after=None,expected=None):
    if not isinstance(notes,dict) or set(notes)-set(PAIR_FIELDS)-{'凭据','状态','前起秒','后起秒'}:raise ValueError('对照说明只填问题、原因、做法、举一反三、验证、凭据、状态、前起秒、后起秒')
    with connect(True) as c:
        row=next((x for x in rows(c) if x['编号']==key),None)
        if not row or not blocked(row) or row['记录类型']!='纠错':raise ValueError('请指定有效纠错编号')
        if expected is not None and expected!=row['版本']:raise ValueError('条目已修订，请重新读取')
        if not 1<=turn<=len(row['退回稿']):raise ValueError('退回轮次不存在')
        d=row['退回稿'][turn-1]
        p={**d.get('对照',{}),**notes}
        for source,dest,post in ((before,d,False),(after,p,True)):
            if not source:continue
            h=filedigest(Path(source))
            if dest.get('文件') and h!=dest['文件'].split('.')[0]:raise ValueError('不能覆盖这次的实物。请核对轮次，新的退回另行追加。')
            if post and h==d.get('文件','').split('.')[0]:raise ValueError('修改前后文件内容相同，请定位正确版本')
            dest['文件']=save_draft(source,post)
        p.setdefault('文件','')
        complete=bool(d['文件'] and p['文件'])
        if notes.get('状态')=='已复验' and not complete:raise ValueError('两侧实物未齐，不能记为已复验')
        if p!=d.get('对照') and not ('状态' in notes and '凭据' in notes):
            p['状态']='待复验' if complete else '待补齐'
        if not complete:p['状态']='待补齐'
        for dest,post in ((d,False),(p,True)):
            if not dest.get('文件'):continue
            path=draft_path(dest['文件'],post)
            if not path.is_file() or filedigest(path)!=path.stem:raise ValueError('对照文件缺失或已变化')
            if DRAFT_TYPES[path.suffix]=='音频' and '波形' not in dest:dest['波形']=audio_peaks(path)
        d['对照']=p
        validate_pair(d)
        # 只给对应的第 N 次归档增加对照，不增退回次数，不替代项目的正式验收。
        check(row)
        raw={k:row[k] for k in FIELDS}
        current=c.execute('SELECT data FROM ledger WHERE key=? AND rev=?',(key,row['版本'])).fetchone()
        if json.loads(current[0])!=raw:
            c.execute('INSERT INTO ledger(key,rev,created,data) VALUES(?,?,?,?)',(key,row['版本']+1,clock(),dump(raw)))
    publish()
    return p['状态']
def pair_digest(x):
    result=[]
    for n,d in enumerate(x.get('退回稿',[]),1):
        p=d.get('对照')
        if not p:
            result.append(f"第{n}次 · 待补对照。反馈　"+d['反馈']+'。先查原因及同类风险，不能视为改好。')
            continue
        missing=any(not t.get('文件') or not draft_path(t['文件'],post).is_file() for t,post in ((d,False),(p,True)))
        status='缺实物' if missing else p['状态']
        result.append(f"第{n}次 · {status}　错在哪里　"+p['问题']+'　为什么错　'+p['原因']+'　改法　'+p['做法']+'　举一反三　'+p['举一反三']+'　验证　'+p['验证'])
    return result


def validate_drafts(x):
    for d in x['退回稿']:
        if not isinstance(d,dict) or not all(isinstance(d.get(k),str) and d[k].strip() for k in ('反馈','禁止做','范围','登记')):raise ValueError('退回记录缺反馈、禁止做、范围或登记时间')
        if d.get('文件'):draft_path(d['文件'])
        validate_pair(d)
def audit_drafts(items):
    seen=set()
    for x in items:
        for d in x.get('退回稿',[]):
            for post,v in ((False,d),(True,d.get('对照',{}))):
                f=v.get('文件')
                if not f or (post,f) in seen:continue
                p=draft_path(f,post)
                if not p.is_file() or filedigest(p)!=f.split('.')[0]:raise ValueError(x['编号']+' 的对照实物缺失或变化，请从本地备份恢复。')
                seen.add((post,f))
    return len(seen)
def guard_rejected(items,digest,project='',applied=None):
    # 严格比对文件内容。转码或局部重做须另看实物，不能由此推断已修好。
    for x in live(items):
        if x['记录类型']!='纠错' or x['应用'] in ('工作台','流程','待明确'):continue
        if x['应用']=='仅本期' and project!=x['项目ID']:continue
        if x['应用'] not in ('仅本期','每期') and applied is not None and x['编号'] not in applied:continue
        for d in x['退回稿']:
            if d['文件'] and d['文件'].partition('.')[0]==digest:
                raise ValueError('与 '+x['编号']+' 的退回旧稿内容完全相同。请核实已改的版本，不可改名重交。')
def negative_index(items):
    result=[]
    for x in items:
        if maintenance(x) or x['记录类型']!='纠错' or not x['禁止做']:continue
        trace=[]
        for old in x.get('退回稿',[]):
            f=old.get('文件','');kind=DRAFT_TYPES.get(Path(f).suffix,'文字')
            p=old.get('对照',{});a=p.get('文件','')
            post={**p,'类型':DRAFT_TYPES.get(Path(a).suffix,'文字'),'缺件':bool(a and not draft_path(a,True).is_file())}
            trace.append({**old,'类型':kind,'缺件':bool(f and not draft_path(f).is_file()),'对照':post})
        result.append(dict(编号=x['编号'],退回稿=trace))
    return result
def bans(items,part='all'):
    out=[]
    for title,rule in [('禁止做 · 退回反例',False),('制作要求 · 执行底线',True)]:
        if part=='rejects' and rule or part=='rules' and not rule:continue
        current=[x for x in items if blocked(x) and (ruleset(x) if rule else x['记录类型']=='纠错')]
        if not current:continue
        out.append('【'+title+'】'+str(len(current))+' 条。'+('只在适用范围内防止重犯。退回稿仅供识别错误，禁止作为素材或模板复用。' if not rule else '这些是标准，不计作退回。'))
        for x in sorted(current,key=lambda z:z['编号']):
            out.append(x['编号']+'　'+scope_name(x)+' · '+x['范围']+('　｜ 要求　'+x['做法']+'　｜ 避免　'+x['禁止做'] if rule else '　｜ 禁止做　'+x['禁止做']+'　｜ 改法　'+(x['做法'] or '待核对改法')))
            if not rule and x.get('退回稿'):
                out.extend(pair_digest(x))
                last=x['退回稿'][-1];out.append('　最近反馈　'+last['反馈']+'　· 共 '+str(len(x['退回稿']))+' 次记录，旧反馈只作历史追溯。')
    return '\n'.join(out)


def counts(items):
    rows=live(items)
    return '，'.join(('制作要求索引' if k=='制作要求' else k)+' '+str(sum(q['记录类型']==k for q in rows))+' 条' for k in ('制作要求','纠错','经验'))
def maintenance(row):
    return row.get('应用')=='工作台' or row.get('分类') in ('工作台','界面维护','工作台设计','软件维护','工作台界面') or row.get('领域')=='工作台'
def check(row,legacy=False):
    if maintenance(row):raise ValueError('仅记录视频制作中的问题。工作台界面和功能维护请留在维护历史。')
    for k in FIELDS:
        x=row[k]
        if k in ('标签','尝试','阶段','退回稿'):
            if not isinstance(x,list):raise ValueError(k+'应为列表')
            if k=='标签' and not all(isinstance(s,str) and s.strip() for s in x):raise ValueError('标签须为非空文字')
            if k=='尝试' and any(not isinstance(q,dict) or not all(isinstance(q.get(t),str) and q[t].strip() for t in ('方法','失败原因','换路')) for q in x):raise ValueError('尝试请提供方法、失败原因和换路')
        elif not isinstance(x,str):raise ValueError(k+'应为文字')
    validate_drafts(row)
    if row['记录类型'] not in ('纠错','经验','制作要求','旧版记录'):raise ValueError('记录类型可选纠错、经验或制作要求')
    if row['记录类型']=='旧版记录' and not legacy:raise ValueError('请将旧记录更新为纠错或经验')
    if row['状态']!='已停用' and row['记录类型']=='纠错' and (not norm(row['禁止做']) or norm(row['禁止做']) in ('无','没有','已改','已处理','已改好','待填','未填','待定','无禁项','不能做','禁止做','不适用','同上','不知道','暂无')):
        raise ValueError('纠错要写清具体的禁止做法。只有单纯的正向经验可用记录类型“经验”。')
    if row['记录类型']=='经验' and row['禁止做'].strip():raise ValueError('带明确禁止做法的记录应按纠错保存')
    if row['应用'] not in MODES:raise ValueError('请选择应用范围 '+'、'.join(MODES))
    if row['应用']=='仅本期' and not norm(row['项目ID']):raise ValueError('仅本期须绑定实际项目ID')
    if row['应用']!='仅本期' and row['项目ID']:raise ValueError('项目ID只可绑定仅本期记录')
    if any(z not in STAGES for z in row['阶段']):raise ValueError('请填写有效阶段')
    if not legacy and row['状态']!='已停用':
        if (row['记录类型']=='制作要求')!=(row['状态']=='用户要求'):raise ValueError('制作要求使用用户要求状态。纠错按实际进度记录，两类分开。')
        if row['记录类型']=='纠错' and (row['来源']=='用户反馈' or row['范围']=='按情境核对'):raise ValueError('请写明真实反馈来源和具体适用范围。')
    if row['状态'] not in STATUS:raise ValueError('状态可选 '+ '、'.join(STATUS))
    for k in ['标题','问题','来源','分类','范围']:
        if not norm(row[k]):raise ValueError('缺少'+k)
    if row['状态'] not in ('待处理','已停用'):
        for k in ('做法','举一反三','验证','换路'):
            if len(norm(row[k]))<3:raise ValueError('缺少具体'+k)
    if row['状态']=='已复验':
        for k in ('原因','结果','凭据'):
            if len(norm(row[k]))<4 or row[k].strip() in ('尚未验证','暂未验证','等待复验','待补证据'):raise ValueError('已复验须有实际'+k)
    for f in row['尝试']:
        if norm(f['方法'])==norm(f['换路']):raise ValueError('替代方法须改变失败的做法')
    return row
def insert(c,patch,key=None,expected=None,append=False,feedback='',draft=None):
    if not isinstance(patch,dict) or set(patch)-set(FIELDS):raise ValueError('字段限于 '+ '、'.join(FIELDS))
    if '退回稿' in patch:raise ValueError('退回记录只追加，用 --feedback 和 --draft，不能覆盖旧稿')
    now=rows(c);old=next((q for q in now if q['编号']==key),None)
    if key and not old:raise ValueError('找不到编号 '+key)
    if expected is not None and (old or {}).get('版本')!=expected:raise ValueError('该条已在另一处修订，请重新读最新版本')
    rec={k:(old[k] if old else [] if k in ('标签','尝试','阶段','退回稿') else '') for k in FIELDS}
    if not old and '记录类型' not in patch:raise ValueError('新增先分清记录类型。明确制作要求、真实纠错或经验，不自动记成错误。')
    if not old:rec.update({**META,'记录类型':'纠错','状态':'待处理','范围':'按情境核对','分类':'其他','来源':'用户反馈'})
    rec.update({k:v.strip() if isinstance(v,str) else v for k,v in patch.items()})
    if not old and rec['记录类型']=='制作要求' and '状态' not in patch:rec['状态']='用户要求'
    if maintenance(rec):raise ValueError('仅记录视频制作中的问题。界面和工具维护请分开。')
    if old and not append and '尝试' in patch and rec['尝试']!=old['尝试']:raise ValueError('请通过 fail 追加尝试，已记的失败保留历史。')
    if (draft or feedback) and (rec['记录类型']!='纠错' or rec['状态']=='已停用'):raise ValueError('只有仍有效的实际纠错可以追加退回稿。')
    capture=rec['记录类型']=='纠错' and rec['状态']!='已停用' and (not old or draft or feedback)
    if capture:
        if feedback and not norm(feedback):raise ValueError('请写实际反馈')
        check(rec)
        note=(feedback or rec['来源']).strip()
        name=save_draft(draft) if draft else ''
        prior=rec['退回稿']
        d=dict(反馈=note,禁止做=rec['禁止做'],范围=rec['范围'],文件=name)
        if not prior or any(prior[-1][k]!=v for k,v in d.items()):
            if old and prior and feedback and rec['状态']=='已复验' and '凭据' not in patch:
                rec.update(状态='待处理',凭据='',结果='')
            rec['退回稿']=[*prior,{**d,'登记':clock()}]
    if old and all(rec[k]==old[k] for k in FIELDS):return key
    if old and old['状态']=='已复验' and any(rec[k]!=old[k] for k in ('原因','做法','问题','验证','范围','举一反三','换路','尝试','禁止做','应用','阶段','项目ID','记录类型')):
        if rec['状态']=='已复验' and ('凭据' not in patch or rec['凭据']==old['凭据'] or '结果' not in patch):rec.update(状态='待复验',结果='',凭据='')
        if rec['状态'] in ('待处理','待复验'):
            if '凭据' not in patch:rec['凭据']=''
            if '结果' not in patch:rec['结果']=''
    if old and old['状态']=='已停用' and rec['状态']=='已复验' and not ('凭据' in patch and '结果' in patch):raise ValueError('恢复为已复验前需重新核实证据')
    if old and rec['记录类型']=='旧版记录' and rec['状态']!='已停用':rec['记录类型']='纠错'
    if old and old['记录类型']=='制作要求' and rec['记录类型']=='纠错':raise ValueError('要求和真实错误分别保留。纠错要另记实际发生的反馈及原编号。')
    if old and blocked(old) and rec['记录类型']=='经验':raise ValueError('不能将有效禁项直接改成经验。先依据用户的新要求停用旧规则。')
    check(rec,legacy=rec['状态']=='已停用')
    for saved in now:
        if saved['编号']==key or saved['记录类型']!=rec['记录类型'] or saved['项目ID']!=rec['项目ID']:continue
        if norm(saved['标题'])==norm(rec['标题']) or norm(saved['问题'])==norm(rec['问题']) and norm(saved['范围'])==norm(rec['范围']):
            if all(saved[k]==rec[k] for k in FIELDS if k!='退回稿') and not feedback and not draft:return saved['编号']
            raise ValueError('已有同类记录 '+saved['编号']+'，先看原条，再合并修订。')
    if not key:
        next_number=1+max([int(o['编号'][1:]) for o in now] or [0])
        while next_number in (12,14):next_number+=1  # 原工作台维护编号永久保留，不绑定新视频。
        key='M%04d'%next_number
    c.execute('INSERT INTO ledger(key,rev,created,data) VALUES(?,?,?,?)',(key,(old or {}).get('版本',0)+1,clock(),dump(rec)))
    return key
def record(patch,key=None,expected=None,feedback='',draft=None):
    with connect(True) as c:k=insert(c,patch,key,expected,feedback=feedback,draft=draft)
    publish();return k
def failed(key,method,reason,alternative,evidence=''):
    with connect(True) as c:
        row=next((r for r in rows(c) if r['编号']==key),None)
        if not row or row['状态']=='已停用':raise ValueError('请先定位有效条目')
        if ruleset(row):raise ValueError('制作要求不能登记为失败。请在对应的真实纠错编号下记录。')
        seen=[x for x in row['尝试'] if norm(x['方法'])==norm(method)]
        if seen and (len(norm(evidence))<4 or any(norm(x.get('新条件',''))==norm(evidence) for x in seen)):
            raise ValueError('同一方法已有失败记录，缺少不同的新条件。上次备选为 '+seen[-1]['换路'])
        if norm(alternative) in {norm(x['方法']) for x in row['尝试']}:raise ValueError('备选也已失败，请换方向或写明不同条件')
        row['尝试'].append(dict(方法=method,失败原因=reason,换路=alternative,新条件=evidence,时间=clock()))
        p={'尝试':row['尝试'],'换路':alternative}
        if row['状态']=='已复验':p.update(状态='待复验',结果='',凭据='')
        insert(c,p,key,append=True)
    publish()
FAMILIES=[
('断层','硬切','跳切','突兀','衔接','转场','锚点','接不上','不连贯','视线'),
('口播','听不清','听不见','小声','音量','太小','盖住','响度','人声','声音','音效'),
('卡顿','不丝滑','节奏','拖沓','呆板','静止','讲解','照念','念稿','无聊','动画','PPT'),
('三维','穿模','悬浮','模型','机身','穿帮','不真实','接触','真实感','3d','3D','反射','光影'),
('交付','编码','导出','水印','黑边','帧率','h265','hevc'),
('替换','复用','套用','许可','授权','依赖','素材','模板','调试','源码'),
('复盘','失败','纠正','纠错','换路','教训','改错','卡住','重试','返工')]
def lookup(items,query):
    terms=[norm(x) for x in query.split() if norm(x)]
    related=[set(map(norm,g)) for g in FAMILIES if any(norm(k) in norm(query) for k in g)]
    def rank(x):
        title=norm(x['标题']+x['编号']+x['分类']+' '.join(x['标签']))
        body=norm(dump(x))
        return sum((15 if t in title else 6 if t in body else 0) for t in terms)+sum(1 for g in related if any(t in title for t in g))
    return sorted((x for x in reversed(items) if not terms or rank(x)),key=lambda x:(-rank(x),x['状态']!='待处理'))
def brief(items=None,full=False):
    if items is None:items=snapshot()
    a=live(items)
    lines=['【分类读取】'+counts(a)+' · 总版本 '+version(items)+'。制作要求是规则索引，不能当作真实错误。只记录视频制作中的问题和改法。']
    lines.append(bans(a))
    section=None
    for x in sorted(a,key=lambda x:(x['记录类型'],x['状态'] not in ('待处理','待复验'),x['编号'])):
        if x['记录类型']!=section:
            section=x['记录类型'];lines.append('【'+('制作要求索引' if ruleset(x) else '长期记忆 · '+section)+'】')
        lines.append(f"{x['编号']} v{x['版本']} · {x['状态']} · {x['标题']}（{scope_name(x)} · {x['范围']}）")
        for k in (['问题','原因','做法','举一反三','验证','换路','结果','凭据','来源','标签'] if full else ['问题','做法','举一反三','验证','换路']):
            if x[k]:lines.append(({'问题':'预防','做法':'要求'}.get(k,k) if ruleset(x) else k)+'　'+('、'.join(x[k]) if isinstance(x[k],list) else x[k]))
        for m in x['尝试']:lines.append('失败过　'+m['方法']+' · '+m['失败原因']+'。换用 '+m['换路']+('。条件变化 '+m['新条件'] if m.get('新条件') else ''))
    return '\n'.join(lines)
def restore(file):
    obj=json.loads(file.read_text('utf-8-sig'));data=obj['history']
    if DB.exists() or obj.get('schema')!=1 or not data or obj.get('sha256')!=hashof(data):raise ValueError('仅恢复到不存在的主库，且需历史摘要一致')
    outside={x['编号'] for x in data if maintenance(x)}
    data=[x for x in data if x['编号'] not in outside]
    if not data:raise ValueError('备份没有视频制作记录')
    seen={}
    for x in data:
        if not re.fullmatch(r'M[0-9]{4,}',x['编号']) or x['版本']!=1+seen.get(x['编号'],0):raise ValueError('历史顺序异常')
        for k,v in META.items():x.setdefault(k,v)
        x.setdefault('禁止做','');x.setdefault('记录类型','旧版记录')
        seen[x['编号']]=x['版本'];check(x,legacy=True)
    with connect(True,True) as c:
        if rows(c):raise ValueError('不覆盖现有主库')
        for x in data:c.execute('INSERT INTO ledger(key,rev,created,data) VALUES(?,?,?,?)',(x['编号'],x['版本'],x['更新'],dump({k:x[k] for k in FIELDS})))
    publish()
"""按本期与阶段生成必核项。只查看已有信息，不创建项目。"""
STAGES=('参考学习','分镜','粗剪','成片')
MODES=('每期','有口播','有三维','有教学','有封面','按条件','仅本期','工作台','流程','待明确')
META={'退回稿':[],'应用':'待明确','项目ID':'','阶段':[]}
def ruleset(x):
    return x['记录类型']=='制作要求'
def check_target(x,label,n,project):
    if not blocked(x) or x['应用'] in ('工作台','流程','待明确'):return None
    if label not in (x['阶段'] or STAGES[1:]):return None
    mode=x['应用']
    if mode=='仅本期':return '必核' if project and project==x['项目ID'] else None
    if mode=='每期':return '必核'
    fact=None
    if mode=='有口播':fact=(n.get('口播设置') or {}).get('有口播')
    if mode=='有三维':
        fact=(n.get('参赛复核') or {}).get('涉及三维')
        if any((n.get(k) or {}).get('三维实渲') for k in ('粗剪','成片')):fact=True
    if fact is True:return '必核'
    if fact is False:return None
    return '按条件'
def plan(items,n,label,project=''):
    if label not in STAGES:raise ValueError('未知复查阶段')
    scoped={q['编号']:(q,v) for q in items if (v:=check_target(q,label,n,project))}
    # 只把本阶段相关的记忆版本纳入签核，工作台改版不影响影片。
    stamp=hashof([label,project,sorted((k,q['版本'],hashof({f:v for f,v in q.items() if f!='退回稿' or v})) for k,(q,v) in scoped.items())])[:16]
    return dict(记忆版本=stamp,必核=sorted(k for k,(_,v) in scoped.items() if v=='必核'),
                按条件=sorted(k for k,(_,v) in scoped.items() if v=='按条件'))
def report(n,cfg,stage=None):
    items=snapshot();byid={x['编号']:x for x in items}
    print('项目ID',cfg.get('项目ID',''))
    for label in ([stage] if stage else STAGES):
        p=plan(items,n,label,cfg.get('项目ID',''))
        print(label,'记忆版本',p['记忆版本'])
        for kind in ('必核','按条件'):
            for key in p[kind]:
                x=byid[key];print(kind,key,x['记录类型'],x['范围'],'｜ 禁止做',x['禁止做'])
    print('实际纠错另在“举一反三”中按编号写同类位置、改法、结果，结合本期镜头或时码。')
    print('按条件的编号逐项选入核对，或在“不适用依据”按编号写明本期为什么不涉及。')
def start(cfg,n):
    items=snapshot()
    cfg['长期记忆版本']=4
    n['长期记忆复查']={}
    for label in STAGES:
        row=plan(items,n,label,cfg.get('项目ID',''))
        n['长期记忆复查'][label]={'记忆版本':row['记忆版本'],'对应条目':row['必核'],'禁项核对':{k:'' for k in row['必核']},'不适用依据':{},'举一反三':{},'本期处理':'','同类排查':'','验证依据':''}
def evidence(n,label,latest=True,cfg=None):
    import supervision as sv
    rec=n.get('长期记忆复查',{}).get(label)
    if not isinstance(rec,dict):raise ValueError('长期记忆 · 缺少'+label+'复查')
    keys=rec.get('对应条目',[])
    if not isinstance(keys,list) or not all(isinstance(k,str) for k in keys) or len(set(keys))!=len(keys):
        raise ValueError('长期记忆 · '+label+'请列出不重复的有效编号。')
    def specific(msg):
        return sv.detail(msg) and norm(msg) not in ('已检查','已核对','已完成','已通过','无问题','没有','无','正常','已避免','不适用','已改','已改好','已修改','已解决','已处理','已复核','已经检查','已经完成','已排查','不涉及','未涉及','不需要')
    if latest:
        items=snapshot();cfg=cfg or {}
        p=plan(items,n,label,cfg.get('项目ID',''))
        byid={x['编号']:x for x in live(items)}
        must=set(p['必核']);maybe=set(p['按条件']);selected=set(keys)
        checks=rec.get('禁项核对',{});skips=rec.get('不适用依据',{})
        if not isinstance(checks,dict) or not isinstance(skips,dict):raise ValueError('请按编号填写禁项核对和不适用依据')
        # 旧版表单允许旧摘要，仅当前阶段重新审查。历史阶段保留原签核。
        accepted={p['记忆版本']}
        if cfg.get('长期记忆版本') in (1,2):accepted.add(version(items))
        if rec.get('记忆版本') not in accepted:raise ValueError('本阶段长期记忆已变化。用 video_memory.py review 项目目录 重读影响，核实后更新 '+label+' 记忆版本 '+p['记忆版本'])
        def reject(ids,why):
            if ids:raise ValueError('长期记忆 · '+label+' '+why+'　'+'、'.join(sorted(ids)))
        reject(must-selected,'漏掉必核有效编号')
        reject(selected-(must|maybe),'以下编号不适用本阶段，不能抵核')
        reject(set(skips)-maybe,'不能跳过必核项或无关项')
        reject(set(skips)&selected,'不可同时登记已核查和不适用')
        reject(maybe-selected-set(skips),'还需核对这些条件，或逐条填写不适用依据')
        reject(set(checks)-selected,'禁项核对含未选编号')
        reject(selected-set(checks),'请逐条填写禁项核对')
        for k,msg in {**checks,**skips}.items():
            if not specific(msg) or norm(msg) in {norm(byid[k][t]) for t in ('禁止做','范围','做法')}:
                raise ValueError('长期记忆 · '+k+' 请写本期实际检查位置与做法，或给出不适用的具体理由。')
        if len({norm(msg) for msg in [*checks.values(),*skips.values()]})!=len(checks)+len(skips):raise ValueError('每条禁项都要写对应的实际检查。')
        if cfg.get('长期记忆版本',0)>=4 or '举一反三' in rec:
            related=rec.get('举一反三',{})
            targets={k for k in selected if byid[k]['记录类型']=='纠错'}
            if not isinstance(related,dict):raise ValueError('举一反三须按实际纠错编号登记')
            reject(targets-set(related),'漏了举一反三')
            reject(set(related)-targets,'举一反三须对应本阶段选中的纠错编号')
            for k,fields in related.items():
                if not isinstance(fields,dict):raise ValueError(k+' 举一反三需分别填写同类位置、改法和结果')
                vals=[fields.get(t) for t in ('同类位置','改法','结果')]
                if not all(specific(z) for z in vals) or len({norm(z) for z in vals})!=3 or any(norm(z) in {norm(byid[k][f]) for f in ('做法','举一反三','验证')}|{norm(checks[k])} for z in vals):
                    raise ValueError(k+' 举一反三请对照本期同类位置、具体改法和核对结果，不能抄原条或只写已改')
    for k in ('本期处理','同类排查','验证依据'):
        if not specific(rec.get(k)):raise ValueError('长期记忆 · '+label+'请补充实际'+k)
    if len({norm(rec[k]) for k in ('本期处理','同类排查','验证依据')})!=3:raise ValueError('长期记忆 · 处理、排查和证据需分别写明。')
    return rec


def main():
    ap=argparse.ArgumentParser(description=__doc__);cmd=ap.add_subparsers(dest='cmd',required=True)
    b=cmd.add_parser('pair');b.add_argument('key');b.add_argument('turn',type=int);b.add_argument('notes',type=Path);b.add_argument('--before',type=Path);b.add_argument('--after',type=Path);b.add_argument('--rev',type=int)
    cmd.add_parser('bans');cmd.add_parser('rules');cmd.add_parser('audit-drafts');cmd.add_parser('publish');b=cmd.add_parser('brief');b.add_argument('--full',action='store_true')
    b=cmd.add_parser('review');b.add_argument('project',type=Path);b.add_argument('--stage',choices=STAGES)
    b=cmd.add_parser('search');b.add_argument('--type',choices=['制作要求','纠错','经验']);b.add_argument('query');b.add_argument('--archive',action='store_true')
    b=cmd.add_parser('get');b.add_argument('key');b.add_argument('--history',action='store_true')
    b=cmd.add_parser('record');b.add_argument('file',type=Path);b.add_argument('--id');b.add_argument('--rev',type=int);b.add_argument('--feedback',default='');b.add_argument('--draft',type=Path)
    b=cmd.add_parser('fail');b.add_argument('key');b.add_argument('method');b.add_argument('reason');b.add_argument('alternative');b.add_argument('--changed',default='')
    b=cmd.add_parser('archive');b.add_argument('key');b.add_argument('reason')
    b=cmd.add_parser('restore');b.add_argument('file',type=Path)
    a=ap.parse_args()
    if a.cmd=='pair':print('对照',a.key,a.turn,pair(a.key,a.turn,json.loads(a.notes.read_text('utf-8-sig')),a.before,a.after,a.rev))
    if a.cmd=='bans':print(bans(snapshot(),'rejects') or '没有有效退回反例。')
    if a.cmd=='rules':print(bans(FD.general()+snapshot(),'rules'))
    if a.cmd=='audit-drafts':print('前后对照文件校验通过',audit_drafts(snapshot()))
    if a.cmd=='brief':print(brief(full=a.full))
    if a.cmd=='publish':print('长期记忆快照',publish()['version'])
    if a.cmd=='restore':restore(a.file)
    if a.cmd=='review':
        def load(f):return json.loads((a.project/f).read_text('utf-8-sig'))
        report(load('本期核对.json'),load('本期来源.json'),a.stage)
    if a.cmd=='search':
        z=[x for x in snapshot() if not a.type or x['记录类型']==a.type];print(json.dumps(lookup(z if a.archive else live(z),a.query),ensure_ascii=False,indent=1))
    if a.cmd=='record':print('已记入',record(json.loads(a.file.read_text('utf-8-sig')),a.id,a.rev,a.feedback,a.draft))
    if a.cmd=='fail':failed(a.key,a.method,a.reason,a.alternative,a.changed);print('已记下失败与备选做法')
    if a.cmd=='archive':
        if not norm(a.reason):raise ValueError('需注明停用理由')
        record(dict(状态='已停用',结果='停用依据　'+a.reason),a.key)
    if a.cmd=='get':
        with connect() as c:z=[x for x in rows(c,a.history) if x['编号']==a.key]
        if not z:raise ValueError('编号不存在')
        print(json.dumps(z,ensure_ascii=False,indent=1))
if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,sqlite3.Error,OSError) as e:sys.exit(str(e))
