"""仅验证登记规则的单元测试，不产生项目与签字。"""
import sys,json,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import continuity as ct,library_delivery as ld
r=Path(__file__).resolve().parents[1]
n={'镜头':[{'起秒':0,'止秒':4},{'起秒':4,'止秒':10}]}
ld.init(n)
v=dict(画面分界帧=[480],逐处交接=[dict(起帧=454,分界帧=480,止帧=511,过渡帧=480,中间状态="蓝框右缘越过中线，露出边栏第一行",静音原速连贯=True,旧画面锚点='中央蓝色方框',连续运动或遮挡='方框沿右缘连续放大',新画面承接='蓝框落到边栏',逐帧观察='边缘位置和方向保持连续',无硬切=True)],已核镜内换画面=True,动画区间=[dict(起帧=0,止帧=1000,类别='套用模板',模板ID='测试源',实际改法='替换镜头输入',许可依据='单元测试夹具',模板源文件='assets/koda-local.mjs',工程='assets/reelkit.js'),dict(起帧=0,止帧=60,类别='自编动画',工程='assets/reelkit.js'),dict(起帧=20,止帧=42,类别='自编动画',工程='assets/reelkit.js')])
for phase in ('plan','rough','final'):
 def run(x):
  n[ct.sv.LABEL[phase]]['连续性与模板']=x
  return ct.check(r,n,phase)
 assert run(v)['自编百分比']==6
 for i in range(7 if phase!='plan' else 6):
  a=copy.deepcopy(v)
  if i==0:a['画面分界帧']=[]
  if i==1:a['逐处交接']=[]
  if i==2:a['逐处交接'][0]['新画面承接']='直接硬切'
  if i==3:a['动画区间'].pop(0)
  if i==4:a['动画区间'][1]['止帧']=70
  if i==5:a['逐处交接'][0]['起帧']=480
  if i==6:a['逐处交接'][0]['无硬切']=False
  try:run(a)
  except ValueError:pass
  else:raise Exception((phase,i))
 a=copy.deepcopy(v);a['动画区间'][1]['止帧']=70;a['超标优化']='测试超标披露'
 assert run(a)['超过目标']
 # 过渡中途必须有实质内容，首尾两帧、音效和空白表态都不够。
 failure_cases=[
  {'过渡帧':None},{'过渡帧':True},{'过渡帧':454},{'过渡帧':510},{'过渡帧':511},
  {'过渡帧':480.0},{'起帧':479,'止帧':481},{'分界帧':480.0},
  {'中间状态':None},{'中间状态':'丝滑过渡'},{'中间状态':'很丝滑'},{'中间状态':'同上'},
  {'中间状态':'方框沿右缘连续放大。'},{'中间状态':'仅闪白＋音效'},
  {'旧画面锚点':'同色'},{'旧画面锚点':'黑场'},{'旧画面锚点':'视觉锚点'},
  {'连续运动或遮挡':'只用叠化'},{'连续运动或遮挡':'纯 闪 白'},
  {'连续运动或遮挡':'跳切到下一镜'},{'新画面承接':'切到黑场后直接换画面'},
  {'新画面承接':'固定角标'},{'新画面承接':'无关贴纸'},{'新画面承接':'待补充'}]
 if phase!='plan':
  failure_cases.extend([{'静音原速连贯':False},{'静音原速连贯':None},{'静音原速连贯':1},
                        {'无硬切':1},{'逐帧观察':'无硬切'},{'逐帧观察':'突然消失后再出现'},{'逐帧观察':None}])
 for patch in failure_cases:
  a=copy.deepcopy(v);item=a['逐处交接'][0]
  for k,value in patch.items():
   if value is None:item.pop(k)
   else:item[k]=value
  try:run(a)
  except ValueError:pass
  else:raise AssertionError((phase,patch))
 a=copy.deepcopy(v)
 a['逐处交接'][0].update(旧画面锚点='黑色多任务面板',过渡帧=477,中间状态='圆角已收小，右侧窗口仍可辨',连续运动或遮挡='外框向中心缩小并逐渐变圆',新画面承接='胶囊上移到开关上方',逐帧观察='外沿逐帧变窄，没有硬切')
 if phase=='plan':
  for field in ('静音原速连贯','无硬切','逐帧观察'):del a['逐处交接'][0][field]
 assert run(a)['交接数']==1
 a=copy.deepcopy(v)
 a['画面分界帧'].append(760)
 a['逐处交接'].append({**a['逐处交接'][0],'起帧':740,'分界帧':760,'过渡帧':763,'止帧':783})
 assert run(a)['交接数']==2
 del a['逐处交接'][1]['中间状态']
 try:run(a)
 except ValueError:pass
 else:raise AssertionError('漏核镜内交接')
 a=copy.deepcopy(v);a['画面分界帧']=[];a['逐处交接']=[]
 shots=n['镜头']
 try:
  n['镜头']=[{'起秒':0,'止秒':10}]
  assert run(a)['交接数']==0
 finally:n['镜头']=shots
 # 旧项目没有四库交付版本时亦核对，当期四库记录只校验一次。
 assert run(v)['交接数']==1
 legacy={}
 ct.sv.visual_review(r,{},n,phase,legacy)
 assert legacy['连续性与模板']['交接数']==1 and len(legacy['视觉锚点手册摘要'])==64
 modern={'四库与交付':{'连续性与模板':run(v)}}
 ct.sv.visual_review(r,{'四库交付版本':1},n,phase,modern)
 assert legacy['视觉锚点手册摘要']==modern['视觉锚点手册摘要']
 bad=copy.deepcopy(n);del bad[ct.sv.LABEL[phase]]['连续性与模板']['逐处交接'][0]['过渡帧']
 for cfg in ({},{'四库交付版本':1}):
  try:ct.sv.visual_review(r,cfg,bad,phase,{})
  except ValueError:pass
  else:raise AssertionError('缺少交接记录仍可送审')
 assert any('锚点' in k for k in ct.sv.required_tests(phase))
 print(phase,'ok',len(failure_cases),'项转场异常均拦截，连续长镜头、镜内转场及轮廓接力正常')
