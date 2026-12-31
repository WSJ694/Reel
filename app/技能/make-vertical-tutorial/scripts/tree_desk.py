"""仅在本机工作台打开时，向固定的笔记文件提供本机写入。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import http.server,json,secrets,os,time,sys,hmac,threading
from pathlib import Path
import story_tree as st
from urllib.parse import urlsplit

def valid(v):
    if not isinstance(v,dict) or set(v)!={'books','current'}:return False
    books=v['books']
    if not isinstance(books,list) or not 1<=len(books)<=10000:return False
    ids=set()
    for b in books:
        if not isinstance(b,dict) or set(b)!={'id','name','step','leaf','notes','pins','extra'}:return False
        if not all(isinstance(b[k],str) and len(b[k])<=180 for k in ['id','name','leaf']):return False
        if not b['id'] or b['id'] in ids or type(b['step'])!=int or not 0<=b['step']<6:return False
        ids.add(b['id'])
        if not isinstance(b['notes'],dict) or not all(isinstance(t,str) for t in b['notes'].values()):return False
        if not isinstance(b['pins'],dict) or not all(isinstance(a,list) and all(isinstance(t,str) for t in a) for a in b['pins'].values()):return False
        if not isinstance(b['extra'],list) or not all(isinstance(x,dict) and isinstance(x.get('id'),str) and isinstance(x.get('name'),str) and type(x.get('step'))==int and 0<=x['step']<6 for x in b['extra']):return False
    return isinstance(v.get('current'),str) and v['current'] in ids

def protected_changed(current,proposed):
    """未恢复的交付项目可正常浏览，禁止旧窗口改写名称、分支、笔记或选材。"""
    before=st.workbooks(current)
    after=st.workbooks({'data':proposed})
    for key,row in st.records().items():
        source=row.get('draft')
        if source and before.get(source) and any((after.get(source) or {}).get(k)!=before[source][k] for k in ('name','notes','pins','extra')):return True
        if row.get('delivered') is not True:continue
        old=before.get(key);new=after.get(key)
        if old is None:
            # 未写过笔记的项目，工作台会根据索引补一个空白条目。
            if new and (new['name'] not in ('',row['name'][:150]) or new['extra']
                        or new['notes'] or new['pins']):return True
        elif not new or any(new[field]!=old[field] for field in ('name','notes','extra','pins')):
            return True
    return False

def act(body):
    with st.lock():
        m=st.manual()
        if body.get('action')=='read':
            stamp=(st.HOME/'项目索引.json').stat().st_mtime_ns if (st.HOME/'项目索引.json').exists() else 0
            # 项目视图中的选材复读提示也会随工作台版本变化。
            stamp=str(stamp)+':'+str(m['rev'])
            changes={'stamp':stamp}
            if stamp!=body.get('stamp'):changes['projects']=st.project_view(st.records())
            return {**changes,'rev':m['rev'],**({'data':m['data']} if m['data'] is None or m['rev']!=body.get('rev') else {})}
        if body.get('action')!='save' or not valid(body.get('data')):raise ValueError('数据格式错误')
        if m['data']==body['data']:return {'rev':m['rev']}
        outdated=type(body.get('rev'))!=int or body['rev']!=m['rev']
        # 新工作台可先询问，同一把文件锁下取主版本。普通保存和无法合并的改动仍按原路径留证。
        if outdated and body.get('probe') is True:
            return {'conflict':True,'rev':m['rev'],'data':m['data']}
        if not outdated:st.validate_pins(m,body['data'])
        locked=protected_changed(m,body['data'])
        if outdated or locked:
            target=st.HOME/'分歧备份'/('待合并-'+st.sha(body['data'])[:16]+'.json')
            st.put(target,st.encode(body['data']))
            if locked:return {'conflict':True,'locked':True,'rev':m['rev'],'data':m['data']}
            return {'conflict':True,'rev':m['rev']}
        if m['data'] is not None:
            st.put(st.HOME/'工作台笔记.上一版.json',st.encode(m))
        out={'rev':m['rev']+1,'data':body['data']}
        st.put(st.HOME/'工作台笔记.json',st.encode(out))
        return {'rev':out['rev']}


