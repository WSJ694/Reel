"""在分镜、粗剪和成片检查逐处视觉交接及模板复用。帧区间左闭右开。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import hashlib,json,math
from pathlib import Path
import supervision as sv
def init(n):
    for k in ['分镜','粗剪','成片']:
        n.setdefault(k,{}).setdefault('连续性与模板',dict(画面分界帧=[],逐处交接=[],已核镜内换画面=None,动画区间=[],超标优化=''))
def need(c,msg):
    if not c:raise ValueError('转场与模板 · '+msg)
def check(d,n,phase):
    label=sv.LABEL[phase];r=n.get(label,{}).get('连续性与模板')
    need(isinstance(r,dict),label+'缺连续性与模板记录，旧项目可用 continuity.init(n) 补空表。')
    shots=n['镜头'];limit=round(shots[-1]['止秒']*120)
    borders={round(v['起秒']*120) for v in shots[1:]}
    frames=r.get('画面分界帧')
    need(isinstance(frames,list) and all(type(i)==int and 0<i<limit for i in frames) and frames==sorted(set(frames)) and borders.issubset(frames),'请按帧列全分镜交界与镜内换画面，包括模板内部切换。')
    need(r.get('已核镜内换画面') is True,'逐一核对模板、实录和合成层内部是否还有换画面。')
    rows=r.get('逐处交接')
    need(isinstance(rows,list) and all(isinstance(i,dict) for i in rows) and [i.get('分界帧') for i in rows]==frames,'每处换画面须有唯一视觉锚点交接记录。')
    for item in rows:
        before,mid,after=[item.get(i) for i in ('起帧','分界帧','止帧')]
        need(all(type(i)==int for i in (before,mid,after)) and 0<=before<mid<after<=limit,'锚点必须从上一画面跨过分界并延续到下一画面。')
        for k in ['旧画面锚点','连续运动或遮挡','新画面承接']:
            v=item.get(k);need(sv.detail(v) and not any(t in v for t in ['硬切','直接切','跳切','仅淡化','纯闪白','无锚点','无过渡']),str(mid)+' 帧请明确'+k)
        if phase!='plan':need(sv.detail(item.get('逐帧观察')) and item.get('无硬切') is True,'请逐帧确认无硬切并写明看到的交接。')
    ranges=r.get('动画区间');need(isinstance(ranges,list) and ranges,'缺全部可见动画对应的帧区间。')
    used=[];custom=[];templates=[];proofs={}
    supp=json.loads((Path(__file__).resolve().parents[1]/'references/补充模板实测.json').read_text('utf-8-sig'))
    def probe(name):
        need(isinstance(name,str) and name.strip(),'模板缺来源或实际工程')
        p=(Path(d)/name).resolve()
        need(p.is_file() and p.stat().st_size>0 and p.suffix.lower() in ('.js','.jsx','.mjs','.ts','.tsx','.html','.css','.py','.json','.glb','.blend','.aep','.aepx','.svg','.zip','.vue','.shader','.cjs','.xml','.prproj','.drp','.fusion','.fcpxml','.usda','.rfx','.glsl','.movproj','.jsxbin','.hip','.c4d','.hlsl','.swift','.lua','.wgsl','.usdz','.gltf','.rs','.cpp','.pde','.tres','.tween','.mogrt'),'请提供可定位的模板源文件或本期实际工程。')
        proofs[str(p)]=sv.digest(p);return p
    for row in ranges:
        need(isinstance(row,dict),'动画区间格式有误。')
        a,b,kind=[row.get(k) for k in ('起帧','止帧','类别')]
        need(type(a)==type(b)==int and 0<=a<b<=limit,'动画时码越界。')
        need(kind in ('套用模板','自编动画','其他复用'),'类别填套用模板、自编动画或其他复用。')
        used.append((a,b))
        if kind=='自编动画':custom.append((a,b))
        if phase!='plan':project=probe(row.get('工程'))
        tid=row.get('模板ID','')
        need(isinstance(tid,str),'请核实模板编号')
        if tid in supp and supp[tid]['mode']=='独立组件':need(kind=='自编动画','独立补写模板按自编动画归类。')
        if kind=='套用模板':
            need(tid.strip() and sv.detail(row.get('实际改法')) and sv.detail(row.get('许可依据')),'必须套用可编辑模板并记录具体来源、许可与改法。')
            original=probe(row.get('模板源文件'))
            need(original.name not in ('library.js','koda-index.json','koda-parameters.json','koda-effects.json','manifest.json','Koda-来源.json','Koda-效果来源.json'),'目录或复制回执不能代替模板源文件。')
            if phase!='plan':need(project!=original,'必须核对本期工程与模板原件。')
            templates.append(tid)
    need(templates,'每期必须实际套用现成可编辑模板。')
    def union(a):
        stop=total=0
        for l,h in sorted(a):
            total+=max(0,h-max(stop,l));stop=max(stop,h)
        return total
    total=union(used);mine=union(custom);above=mine*100>6*total
    if above:need(sv.detail(r.get('超标优化')),'自编占比超过 6%，先用已有模板替换，记录剩余原因与优化前后结果。')
    return {'登记':r,'源文件摘要':proofs,'实际模板':templates,'交接数':len(frames),'动画帧':total,'自编帧':mine,'自编百分比':round(mine*100/total,4),'超过目标':above}
