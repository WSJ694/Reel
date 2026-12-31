"""桌面参考库的跨项目索引。持久保存看听记录，完整性检查不生成任何审看结论。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import argparse, collections, datetime, hashlib, json, math, os, re, sys, time, uuid
from pathlib import Path
import avproof as av
import reference_library as library

BASE=av.ROOT/'library'
INDEX='本期参考索引.json'
VERSION=1
ROLES=('creator','supervisor')
METHOD='32490b685a0adb0a6e0ac0d6c4686c37333b06aac8f74e5875ae5f6549453bb8'
check,read,sha=av.require,av.read,av.sha

def now():
    return datetime.datetime.now().astimezone().isoformat(timespec='seconds')

def digest(doc):
    return hashlib.sha256(json.dumps(doc,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(',',':')).encode()).hexdigest()

def put(path,doc):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name('.'+path.name+'.'+uuid.uuid4().hex+'.tmp')
    tmp.write_text(json.dumps(doc,ensure_ascii=False,indent=1,allow_nan=False)+'\n','utf8')
    tmp.replace(path)

def stable_probe(path,probe):
    """不凭名称、尺寸或修改时间跳过内容校验。只对新散列重新运行 ffprobe。"""
    def stamp():
        st=path.stat()
        return (st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns)
    before=stamp()
    with path.open('rb') as f:key=hashlib.file_digest(f,'sha256').hexdigest()
    dest=BASE/'media'/(key+'.json')
    stat=None
    if dest.is_file():
        try:
            item=read(dest)
            if item['摘要']==digest([key,item['属性']]) and item['格式']==VERSION:stat=item['属性']
        except (ValueError,KeyError,TypeError,OSError):pass
    cached=bool(stat)
    if not cached:stat=probe(path)
    if stamp()!=before:raise OSError('文件正在变化，请稍后再扫描')
    if stat and not cached:
        item={'格式':VERSION,'属性':stat,'摘要':digest([key,stat])}
        put(dest,item)
    return key,stat

def record_path(key,role):
    check(role in (*ROLES,'sealed') and re.fullmatch('[a-f0-9]{64}',key),'非法的库标识或角色')
    return BASE/role/(key+'.json')

def report_path(key):return record_path(key,'sealed')

def verify_pair(key,meta,pair):
    import supervision as sup
    mine,other=pair
    check(meta['来源']==key and meta['窗口']>0 and meta['帧数']>0,'音画元数据异常')
    for role,x in zip(ROLES,pair):
        check(x.get('来源')==key and x.get('结论')=='通过',role+' 来源不符、未完成或有退回项')
        check(not x.get('问题'),role+' 尚有待解决问题')
        check(all(g['末窗']-g['首窗']<3 for g in x['段落']),'单次记录最多连续三个 8 秒窗，请细分说明')
        check(not meta['原声样本'] or all('声画' in row for row in x['段落']),'缺原声观察')
    check(not av.proof(mine,meta).intersection(av.proof(other,meta)),'两人观察相同，须独立复核')
    agent=other.get('监督员')
    check(sup.detail(agent) and str(agent).strip().casefold() not in {'root','/root','主创','本人','self'},'监督员身份缺失')
    check(all(sup.detail(mine.get(k)) for k in ['片名','可借鉴','避免']) and mine['可借鉴']!=mine['避免'],'缺创作启发与边界')
    check(isinstance(mine.get('标签'),list) and mine['标签'] and all(isinstance(v,str) and v.strip() for v in mine['标签']),'缺检索标签')
    check(sup.number(mine.get('关键秒')) and 0<=mine['关键秒']<meta['时长秒'],'关键秒越界')

def paired(key):
    return [read(record_path(key,r)) for r in ROLES]

def archived(key):
    doc=read(report_path(key))
    check(doc['格式']==VERSION and doc['摘要']==digest({k:v for k,v in doc.items() if k!='摘要'}),'档案损坏或版本已变')
    pair=paired(key)
    check(doc['笔记']==[digest(x) for x in pair],'看听笔记已变，需要核实新版本')
    verify_pair(key,doc['音画'],pair)
    return doc,pair

def archive(key,has_audio):
    """仅对首次完成独立双审或明确要求重核的版本验证重型原始包。"""
    folder=av.CACHE/key
    meta=av.pack(folder,key,has_audio)
    timing=read(folder/'sync/map.json')
    meta.update(时长秒=timing['end']-timing['start'],首秒=timing['start'],原索引=timing['index'])
    pair=paired(key)
    verify_pair(key,meta,pair)
    data={'格式':VERSION,'建档':now(),'音画':meta,'笔记':[digest(x) for x in pair]}
    path=report_path(key)
    if path.is_file():
        old=read(path)
        if all(old.get(k)==data[k] for k in ('格式','音画','笔记')) and old.get('摘要')==digest({k:v for k,v in old.items() if k!='摘要'}):return archived(key)
        put(BASE/'history'/key/(uuid.uuid4().hex+'.json'),old)
    data['摘要']=digest(data)
    put(path,data)
    return archived(key)

def progress(key,role,m):
    import supervision as sup
    path=record_path(key,role)
    n=0
    if not path.exists():return 1
    x=read(path)
    if x.get('来源')!=key or x.get('版本')!=m['版本']:return 1
    seen=set()
    for row in x.get('段落',[]):
        a,b=row['首窗'],row['末窗']
        if (a!=n+1 or not n<b<=min(n+3,m['窗口']) or not all(sup.detail(row.get(c)) for c in ('画面','声画'))
                or row['画面']==row['声画'] or (row['画面'],row['声画']) in seen):break
        seen.add((row['画面'],row['声画']))
        n=b
    if n==m['窗口'] and x.get('结论')!='通过':return '需核实本人结论'
    return n+1 if n<m['窗口'] else None

def short(key,doc,pair):
    row=pair[0]
    return dict(学习引用=key,版本=doc['音画']['版本'],双审摘要=doc['摘要'],片名=row['片名'],标签=row['标签'],关键秒=row['关键秒'],可借鉴=row['可借鉴'],避免=row['避免'])

def unresolved(key,name,src,build):
    path=av.LIB/name
    folder=av.CACHE/key
    try:m=av.pack(folder,key,src.get('有音轨'))
    except (OSError,ValueError,KeyError,TypeError):
        if not build:raise
        check(path.resolve().is_relative_to(av.LIB) and sha(path)==key,'原片已变，请刷新来源')
        av.prepare(path)
        m=av.pack(folder,key,src.get('有音轨'))
    return dict(m,名称=name,原片=str(path),窗口表=str(folder/'sync/map.json'),
                主创下窗=progress(key,'creator',m),监督下窗=progress(key,'supervisor',m))

def collect(src,build=False,*,seal=True,deep=False):
    ready={};todo={};warnings={};seen=set()
    for key,v in sorted(src.items(),key=lambda kv:kv[1]['相同文件'][0].casefold()):
        name=v['相同文件'][0]
        try:
            if report_path(key).is_file() and not deep:doc,pair=archived(key)
            elif seal and all(record_path(key,r).is_file() and read(record_path(key,r)).get('结论')=='通过' for r in ROLES):
                doc,pair=archive(key,v.get('有音轨'))
            else:raise FileNotFoundError()
            check(v.get('有音轨') is None or v['有音轨']==bool(doc['音画']['原声样本']),'音轨信息与档案不符')
            observations={(x['画面'],x['声画']) for r in pair for x in r['段落']}
            check(not seen.intersection(observations),'不同片的独立实查记录重复')
            seen.update(observations)
            ready[name]=short(key,doc,pair)
            continue
        except FileNotFoundError:pass
        except (KeyError,TypeError,ValueError,OSError,AttributeError,IndexError) as err:
            warnings[name]=str(err) or type(err).__name__
        try:todo[name]=unresolved(key,name,v,build)
        except (OSError,ValueError,KeyError,TypeError,AttributeError,IndexError) as err:
            warnings[name]=str(err) or type(err).__name__
            todo[name]=dict(名称=name,来源=key,报错=warnings[name])
    import motionstudy
    motion_gaps={}
    for name,row in ready.items():
        try:
            if not motionstudy.lookup(row['学习引用']):motion_gaps[name]='缺实看片段的动作拆解'
        except (ValueError,TypeError,KeyError,IndexError,OSError) as exc:motion_gaps[name]=str(exc)
    return {'待补动效':motion_gaps,'格式':VERSION,'核查':now(),'来源摘要':digest(src),'已学':ready,'待办':todo,'待核实':warnings}

def refs(index):
    return {name:{k:r[k] for k in ['学习引用','版本','双审摘要']} for name,r in index['已学'].items()} | {
      name:{'待学':m['来源']} for name,m in index['待办'].items()}

def check_refs(cfg,notes):
    errors=[]
    seen=set()
    proj=notes.get('桌面参考',{})
    for k,v in cfg['本机视频'].items():
        name=v['相同文件'][0]
        try:
            doc,pair=archived(k)
            if cfg.get('剪法版本',0)>=3:
                import motionstudy
                if not motionstudy.lookup(k):errors.append(name+' 已双审，只补动效实查，勿重看全片')
            check(proj.get(name)=={'学习引用':k,'版本':doc['音画']['版本'],'双审摘要':doc['摘要']},'需用 sources 刷新学习引用')
            obs={(x['画面'],x['声画']) for r in pair for x in r['段落']}
            check(not seen.intersection(obs),'不同片记录重复')
            seen.update(obs)
        except (KeyError,ValueError,OSError,TypeError,AttributeError) as e:
            errors.append(name+' 未通过双审档案校验，核实后运行 sources。'+str(e))
    import supervision as sup
    choices=notes.get('桌面应用')
    if not isinstance(choices,list) or not choices:return errors+['须写明本期采用哪段参考、为何适合和怎样创新。']
    for row in choices:
        try:
            k=row['学习引用']
            check(k in cfg['本机视频'],'引用的原片不在当前参考库')
            doc,_=archived(k)
            check(sup.number(row['秒']) and 0<=row['秒']<doc['音画']['时长秒'],'片内时码越界')
            check(all(sup.detail(row.get(c)) for c in ['借鉴','本期改法']) and row['借鉴']!=row['本期改法'],'缺本期具体改法')
        except (KeyError,ValueError,OSError,TypeError,AttributeError) as e:errors.append('桌面应用需核实。'+str(e))
    return errors

def sync_project(d,cfg,notes,build,*,fresh=False):
    index=collect(cfg['本机视频'],build)
    index['未识别']=cfg.get('未识别',[])
    put(d/INDEX,index)
    # 只有开工或来源刷新才有本次真实扫描。回放旧工程不回写全局清单。
    if fresh and cfg['本机视频'] and not index['未识别']:
        import motionstudy
        put(BASE/'参考索引.json',index)
        motionstudy.gallery(index)
    linked=refs(index)
    if notes.get('桌面参考')!=linked:
        old=notes.get('桌面参考',{})
        if old:put(d/'独立监督'/('更新引用前-'+uuid.uuid4().hex[:12]+'.json'),old)
        notes['桌面参考']=linked
        notes.setdefault('桌面应用',[])
        put(d/'本期核对.json',notes)
    log(index)
    return [x for x in index['待办'].values() if '窗口' in x]

def log(index):
    print('桌面参考已学可复用',len(index['已学']),'，待补',len(index['待办']),'，需查异常',len(index['待核实']))
    for name,reason in index.get('待补动效',{}).items():print('保留双审，只补动效',name,reason)
    for n,q in list(index['待办'].items())[:5]:
        print(n,q['来源'][:12],'主创下窗',q.get('主创下窗'),'监督下窗',q.get('监督下窗'),index['待核实'].get(n,''))
    print('命中项无需重看，按本期选用并写桌面应用。苹果多支、选题和本期实物另查。')

def get_by_id(idx,key):
    hits=[(n,r) for n,r in idx['已学'].items() if r['学习引用'].startswith(key.lower()) or n==key]
    check(len(hits)==1,'找不到唯一已学条目，请先 sync 并使用更长的编号')
    name,row=hits[0]
    doc,pair=archived(row['学习引用'])
    check(row==short(row['学习引用'],doc,pair),'索引与双审档案不符，请先更新索引')
    return name,row,doc,pair

def search(idx,terms,n):
    import motionstudy as ms
    rows=[]
    for name,row in idx['已学'].items():
        if name in idx.get('待补动效',{}):continue
        key=row['学习引用']
        doc,pair=archived(key)
        check(row==short(key,doc,pair),'索引已失效，请刷新')
        words=' '.join(row['标签']+[row['片名']]).casefold()
        desc=(row['可借鉴']+' '+row['避免']).casefold()
        segs=pair[0]['段落']
        details=[(s['画面']+' '+s['声画']).casefold() for s in segs]
        weight=lambda line:sum(t in line for t in terms)
        segsco=[weight(s) for s in details]
        best=max(segsco)
        motion=ms.compact(ms.lookup(key))
        motion_score=weight(' '.join(str(v) for v in motion.values()).casefold())
        rank=8*motion_score+5*weight(words)+3*weight(desc)+best+12*weight(name.casefold()+' '+key)
        if rank or not terms:
            pos=int(motion['秒'][0]//8)+1 if motion_score and motion else (segs[segsco.index(best)]['首窗'] if best else int(row['关键秒']//8)+1)
            rows.append((-rank,name,row,pos,motion))
    return [{'编号':r['学习引用'][:12],'片名':r['片名'],'标签':r['标签'],'关键秒':r['关键秒'],'相关起窗':win,'借鉴':r['可借鉴'],'边界':r['避免'],'动效':m} for _,_,r,win,m in sorted(rows)[:n]]

def cli():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['sync','search','get','cue','verify','next'])
    parser.add_argument('word',nargs='*')
    parser.add_argument('--work',type=Path)
    parser.add_argument('--limit',type=int,default=5)
    parser.add_argument('--at',type=float,nargs='+')
    parser.add_argument('--scene',action='store_true')
    parser.add_argument('--prepare',action='store_true')
    a=parser.parse_args()
    dest=(a.work/INDEX if a.work else BASE/'参考索引.json')
    if a.action in ('sync','verify'):
        check(not a.work,'项目内更新请用 guide.py sources')
        import guide
        start=time.monotonic()
        src,bad,_=guide.scan()
        check(src,'库为空或不可用，保留原档案')
        index=collect(src,a.prepare,deep=a.action=='verify')
        index['未识别']=bad
        put(dest,index);log(index)
        import motionstudy
        motionstudy.gallery(index)
        if bad:print('待辨认',bad)
        print('扫描及校验 %.3f 秒'%(time.monotonic()-start),dest)
        return 2 if bad or index['待核实'] or index['待办'] or index.get('待补动效') else 0
    idx=read(dest)
    if a.action=='next':return log(idx)
    if a.action=='search':
        result=search(idx,[v.casefold() for q in a.word for v in q.split()],max(1,a.limit))
        print(json.dumps(result,ensure_ascii=False,indent=1));return
    check(len(a.word)==1,'请提供一个编号')
    name,row,doc,pair=get_by_id(idx,a.word[0])
    if a.action=='cue':
        import refcue
        p=av.LIB/name
        check(p.resolve().is_relative_to(av.LIB) and sha(p)==row['学习引用'],'原片已变，先同步')
        seconds=a.at or [row['关键秒']]
        print(json.dumps(refcue.cues(p,row['学习引用'],doc['音画']['时长秒'],seconds,a.scene),ensure_ascii=False,indent=1))
    else:
        req=a.at or [row['关键秒']]
        check(all(0<=t<doc['音画']['时长秒'] for t in req),'时码越界')
        import motionstudy
        result={'名称':name,**row,'动效':motionstudy.lookup(row['学习引用'])}
        windows={int(t//8)+1 for t in req}
        for k,o in zip(('主创','监督'),pair):
            result[k]=[s for s in o['段落'] if any(s['首窗']<=w<=s['末窗'] for w in windows)]
            result[k+'异常']=o.get('异常核实','')
        print(json.dumps(result,ensure_ascii=False,indent=1))
if __name__=='__main__':
    try:sys.exit(cli())
    except (ValueError,KeyError,OSError,TypeError) as e:sys.exit('参考库待核对 '+str(e))
