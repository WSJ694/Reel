"""逐项联查本期实际登记。选题草稿、浏览器收藏和思路树均不是验收输入。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import json,re,math
from pathlib import Path
from functools import lru_cache
import supervision as sv

BASE=Path(__file__).resolve().parents[1]
IDEA,FX,MF,SRC='Koda灵感库','Koda效果与转场库','MotionFace','E盘源码库'
GROUPS={IDEA:'Koda 灵感',FX:'效果与转场',MF:MF,SRC:'E 盘源码'}

def need(ok,text):
    if not ok: raise ValueError('制作联查 · '+text)
def concrete(v):
    return sv.detail(v) and not re.match(r'^(待[补查填定核]|未[获填查核]|无授权|仅预览|通过$|已完成$|同上$|无$|不详$)',v.strip())

@lru_cache(maxsize=1)
def index():
    raw=(BASE/'assets/library.js').read_text('utf-8-sig').strip()
    rows=json.loads(raw.removeprefix('window.STUDIO=').removesuffix(';'))['items']
    return {(x['g'],x['id']):x for x in rows if x['g'] in GROUPS.values()}

def init(n):
    for k in (IDEA,FX,SRC):
        for x in n['四库选用'][k]:
            x.setdefault('许可核对',dict(来源='',范围='',素材='',可用于本期=None))
    n.setdefault('教学项目',None)
    m=n['MotionFace']
    m.setdefault('案例ID','')
    m.setdefault('许可核对',dict(来源='',范围='',素材='',可用于本期=None))
    m.setdefault('镜号',[])
    for name in ('分镜','粗剪','成片'):
        n[name]['连续性与模板'].setdefault('模板内部检查',[])

def intervals(ranges):
    out=[]
    for a,b in sorted(ranges):
        if out and a<=out[-1][1]:out[-1][1]=max(out[-1][1],b)
        else:out.append([a,b])
    return out

def ratio(rows):
    def count(rs):return sum(b-a for a,b in intervals(rs))
    total=count((r['起帧'],r['止帧']) for r in rows)
    mine=count((r['起帧'],r['止帧']) for r in rows if r['类别']=='自编动画')
    return total,mine

def license_proof(d,k,key,x,entry):
    proof=x.get('许可核对') or {}
    label=k+' '+key
    need(isinstance(proof,dict) and proof.get('可用于本期') is True and all(concrete(proof.get(f)) for f in ('来源','范围','素材')),label+' 缺本期代码、音画、模型和字体的授权范围或替换依据。')
    for field in ('范围','素材'):
        v=proof[field].strip()
        bad=re.search('未授权|尚未获|待授权|待核许可|仅供?预览|禁止使用|无权使用|许可不明|不可用于|未取得许可|仅限参考',v)
        need(not bad or (field=='素材' and re.search('已替换为|已全部替换|已剔除|已移除|未使用原',v)),label+' 许可或素材仍有限制，请核实替换实物和最终使用权限。')
    where=proof['来源'].strip()
    if not (re.match(r'^https://[^/?#@\s]+(?:/[^?#\s]*)?$',where) and len(where)>12):
        need(not where.startswith(('\\\\','//')),label+' 请用本机留档或公开网址。')
        p=(d/where).resolve()
        need(p.is_file() and p.stat().st_size>0 and p.name not in ('library.js','本期核对.json','制作思路树.json','本期来源.json','制作思路树.md'),label+' 未找到许可留档，请提供公开地址或真实文件。')
        proof={**proof,'留档摘要':sv.digest(p)}
    if k==MF and (not entry or entry.get('s')!='可直接调用') and x.get('复用方式')=='工程复用':
        need(concrete(proof.get('补核结果')),label+' 原库存在许可、入口或对应问题，需写清额外许可或修复依据。')
    if entry and entry.get('origin')=='补充输入':
        need(concrete(x.get('替换输入')),label+' 请说明本期真实素材怎样替换示例输入。')
    return proof

def check(d,n,phase):
    """由各阶段监督工单调用。这里只绑定证据，结论仍由独立监督员给出。"""
    import library_delivery as ld
    d=Path(d);catalog=index();details={};flags=[]
    source=n.get('MotionFace') or {};mid=source.get('案例ID','')
    need(isinstance(mid,str) and mid.strip() and source.get('使用状态')=='已使用' and ld.motionface_use.public_page(source.get('站内来源')),'须本期实访 MotionFace，填入案例ID与站内原页。')
    label=sv.LABEL[phase];shots=n.get('镜头') or []
    marks=n.get(label,{}).get('四库落点',{})
    records={k:ld.selected(n,k) for k in (IDEA,FX,SRC)}
    records[MF]={mid:source}
    roles={};risk=set();custom=set()
    supplemental=json.loads((BASE/'references/补充模板实测.json').read_text('utf-8-sig'))
    for k,choices in records.items():
        for key,x in choices.items():
            name=k+' '+key
            item=catalog.get((GROUPS[k],key))
            if k in (IDEA,FX):need(item,name+' 请用本机目录中的原始 ID。')
            if k==SRC and item:need(item['s']!='仅参考片',name+' 仅有参考片，不能计为源码。找到新源码请先核对并更新索引。')
            if k==IDEA and re.search('硬切|跳切',item.get('d','')):risk.add(key)
            if k==IDEA and item.get('origin')=='独立组件':custom.add(key)
            if phase!='study' and ((k==FX and item.get('origin')=='本地独立实现' and not item['s'].startswith('音频')) or (k==MF and source.get('复用方式')=='参考后自建')):
                if x.get('自编可见') is not False:custom.add(key)
                else:need(concrete(x.get('非动画依据')),name+' 请说明为何没有可见自编动画。')
            details[name]={'状态':(item or {}).get('s','本期另核'),'来源':(item or {}).get('origin','')}
            if phase=='study':continue
            ids=x.get('镜号')
            need(isinstance(ids,list) and ids and all(type(i)==int and 1<=i<=len(shots) for i in ids),name+' 需绑定实际分镜编号。')
            details[name].update(非动画依据=x.get('非动画依据'),替换输入=x.get('替换输入'),许可核对=license_proof(d,k,key,x,item),镜号=ids)
            if k==IDEA and supplemental.get(key,{}).get('objects'):
                need((n.get('参赛复核') or {}).get('涉及三维') is True,'所选三维组件应进 Cycles 实渲核验，不能拿控制示意交付。')
            if key in roles and k!=SRC:need(False,'跨库条目编号重复，请用不同的原始案例编号，避免错配。')
            if phase in ('rough','final'):
                rows=n[label].get('MotionFace对照',[]) if k==MF else [r for r in marks.get(k,[]) if r.get('条目')==key]
                need(rows and {r.get('镜号') for r in rows}==set(ids),name+' 所有选用镜头均须有本版时码。')
                if k==MF:need(all(r.get('案例ID')==mid for r in rows),'MotionFace 时码与案例编号不同。')
                if k==IDEA or (k in (FX,MF) and key in custom):
                    roles[key]=[(max(0,round(r['起秒']*120)),round(r['止秒']*120)) for r in rows]
            elif k==IDEA or (k in (FX,MF) and key in custom):
                roles[key]=[(round(shots[i-1]['起秒']*120),round(shots[i-1]['止秒']*120)) for i in ids]
    flags.append('逐个核对四库和使用许可，追到原件、音画、字体、版本和本题用途。候选、接口通过、预览均不计使用。')
    if risk:flags.append('说明命中硬切或跳切的条目 '+ '、'.join(sorted(risk))+'。按原片检查，核对是否真实存在、改在哪里、由什么锚点衔接。')
    if phase=='study':return details,flags
    r=n[label]['连续性与模板'];rows=r['动画区间']
    def key_of(x):return x.get('模板ID') or x.get('条目ID')
    used=set(records[IDEA])|{key_of(x) for x in rows if x.get('类别')=='套用模板'}
    for key in set(records[IDEA])|custom:
        relevant=[x for x in rows if key_of(x)==key]
        need(relevant,key+' 未对应动画区间，按来源填写模板ID或条目ID。')
        if key in custom:need(all(x['类别']=='自编动画' for x in relevant),key+' 自编可见动画需按自编登记。')
        coverage=intervals((x['起帧'],x['止帧']) for x in relevant)
        for a,b in roles[key]:
            need(a<b and any(l<b and a<h for l,h in coverage),key+' 的动画帧与登记镜头或落点不相交。')
            if phase!='plan':
                need(any(l<=a<b<=h for l,h in coverage),key+' 动画帧须覆盖本版实际可见区间，非连续露出分行登记。')
    entries=r.get('模板内部检查')
    need(isinstance(entries,list) and all(isinstance(x,dict) for x in entries) and len(entries)==len(used) and {x.get('模板ID') for x in entries}==used,'每项灵感和所套模板都需单列内部检查，不能只检查镜头边界。')
    for x in entries:
        key=x['模板ID'];cuts=x.get('内部换画面帧')
        need(concrete(x.get('观察与处理')) and x.get('残留硬切') is False,key+' 需留具体观察，存在硬切先返工。')
        need(isinstance(cuts,list) and all(type(i)==int for i in cuts) and cuts==sorted(set(cuts)) and set(cuts)<=set(r['画面分界帧']),key+' 内部切换必须列入逐处锚点交接，无内部切换填空数组并说明。')
        for f in cuts:need(any(key_of(z)==key and z['起帧']<=f<z['止帧'] for z in rows),key+' 内部交界帧不在本模板范围。')
    details['内部检查']=entries
    flags+=['按成片时序核对静止区、遮挡和可见动画区间，自编组件不能挪入模板。','本版有无镜头只为凑四库？对照观众任务与实际反馈，核实每处镜头的理由。']
    return details,flags

def readable(n,phase):
    """对已有教学步骤增加结果读屏区间，不凭秒数推断是否看懂。"""
    q=n.get('讲解')
    if phase=='study':return []
    teach=n.get('教学项目')
    need(type(teach) is bool,'按实际填写教学项目 true 或 false。')
    if not q:
        need(not teach and not re.search('教我|教大家|教你|演示怎么|教人|实操教学|操作教程',str(n.get('项目要求',''))),'教学项目须有实际操作、解释和验证。')
        return []
    need(teach,'本期有讲解步骤，请核实教学项目标记。')
    steps=q['关键步骤'];out=[]
    for i,step in enumerate(steps):
        label='讲解第'+str(i+1)+'步'
        need(concrete(step.get('为什么这样做')),label+' 缺选择依据。')
        if phase=='plan':
            need(concrete(step.get('看清安排')),label+' 写明反馈出现时什么保持稳定、视线落在哪里。')
        else:
            actual=n[sv.LABEL[phase]]['讲解核查'][i];end=actual.get('看清至秒')
            need(sv.number(end) and actual['反馈秒']<end<=step['止秒'] and concrete(actual.get('可读依据')) and actual.get('反馈被遮挡') is False,label+' 反馈出现后须有可读的时间，实看字幕、机位、特效是否挡住关键结果。')
        out.append(label+' 静音复述操作与结果，原速看读屏时间是否够用，另听讲解中的选择依据。')
    return out


def course(notes):
    rec=notes.get('七课应用',{})
    need(isinstance(rec,dict) and all(concrete(rec.get(k)) for k in ('用途与障碍','为什么这样选','动作与接力','字幕职责','解决和验证')),'七课应用缺用途、原因、接力、字幕安排或解决与验证。')
    need(isinstance(rec.get('工具实物'),list) and any(concrete(text) if isinstance(text,str) else isinstance(text,dict) and any(concrete(v) for v in text.values()) for text in rec['工具实物']),'七课应用需列出可定位的工具与实物。')
    return rec
def voice(enabled,ranges,report=None):
    need(type(enabled) is bool,'有口播须按实填写布尔值。')
    if enabled:
        need(isinstance(ranges,list) and ranges,'有口播时需标出台词区间或 SRT，不能用整片读数替代。')
        if report is not None:
            v=report.get('成片混音',{}).get('整轨dBTP')
            need(sv.number(v) and v<=-1,'口播导出真峰值未达到 ≤ −1 dBTP，请重测当前文件。')
    else:need(not ranges,'无口播却登记了台词区间，请核实。')
