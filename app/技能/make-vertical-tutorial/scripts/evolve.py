"""跨期只保存已验收的剪法摘要，不从原片自动推断创意。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import re
from pathlib import Path
import refbank as bank
from supervision import detail
def recent():
    files=sorted((bank.BASE/'iterations').glob('*.json'),key=lambda p:p.stat().st_mtime_ns,reverse=True)
    for p in files[:3]:
        data=bank.read(p)
        if bank.digest(data['记录'])!=data['摘要']:raise ValueError('请核实剪辑经验 '+str(p))
        yield data['记录']
def start():
    rows=list(recent())
    if not rows:print('暂无通过新版终审的剪法记录。按原片时码提炼，先做最难段的动态试剪。')
    for r in rows:
        if '曲线路径' in r:print('上次动效',r['曲线路径'][:90],r['跨镜交接'][:90])
        print('近期成片',r.get('动画风格','')[:65],r.get('试剪取舍','')[:70],r['首个动作'][:70],r['接续方式'][:70],'下次验证',r['下次验证'][:90])
def flatten(s):
    return re.sub(r'[\W_\d]+','',s.casefold())
def audit(cfg,n,stage):
    if stage=='study' or not cfg.get('剪法版本'):return []
    row=n.get('剪法',{})
    keys=['首个动作','接续方式','本期变化']
    if cfg['剪法版本']>=2:
        keys+=['动画风格','剪点依据']
        if stage in ('rough','final'):keys+=['试剪取舍']
    if cfg['剪法版本']>=3:
        keys+=['构图配色','复刻对照','曲线路径','跨镜交接']
        roles=n.get('制作分工',{})
        if not isinstance(roles,dict) or not all(detail(roles.get(k)) for k in ('Remotion','HyperFrames','Three.js')):
            return ['请补上两种动效工具各自贡献及简单三维使用情况。']
    if stage=='final':keys+=['下次验证']
    if not isinstance(row,dict) or not all(detail(row.get(k)) for k in keys):
        return ['剪法需记录'+ '、'.join(keys)]
    vals=[flatten(row[k]) for k in keys]
    if len(set(vals))!=len(vals):return ['剪法各项不能粘贴同一句。']
    for x in recent():
        if x['项目']==cfg['项目ID']:continue
        if cfg['剪法版本']>=2 and all(flatten(x.get(k,''))==flatten(row[k]) for k in ('动画风格','接续方式','剪点依据')):
            return ['动画风格、接续方式和剪点依据与近期成片完全重复，核对动态实物并记录本题的独立设计。']
        if all(flatten(x[k])==flatten(row[k]) for k in keys[:3]):
            return ['开头、接续和改法与近期成片重复。退回试剪，核实变化，不能只改写说明。']
        if any(flatten(x[k])==flatten(row[k]) for k in keys[:2]):
            print('有相同做法，监督员请看实际镜头，核实保留理由。')
    return []
def remember(cfg,n):
    if not cfg.get('剪法版本'):return
    pid=cfg['项目ID']
    if not re.fullmatch('[0-9a-f]{32}',pid):raise ValueError('无效项目标识')
    item={k:n['剪法'][k][:200] for k in ('首个动作','接续方式','本期变化','下次验证')}
    if cfg['剪法版本']>=2:item.update({k:n['剪法'][k][:200] for k in ('动画风格','剪点依据','试剪取舍')})
    if cfg['剪法版本']>=3:item.update({k:n['剪法'][k][:240] for k in ('构图配色','复刻对照','曲线路径','跨镜交接')})
    item.update(项目=pid,引用=[[r['学习引用'],r['秒']] for r in n['桌面应用']])
    p=bank.BASE/'iterations'/(pid+'.json')
    data={'记录':item,'摘要':bank.digest(item)}
    if not p.exists() or bank.read(p)!=data:bank.put(p,data)
