"""以已安装的完整版为输入，只使用临时工作区。"""
from pathlib import Path
import shutil
import os,sys,tempfile
test=Path(sys.argv[1]).resolve()
skill=Path('技能/make-vertical-tutorial')
def put(path,value):path.write_text(value,encoding='utf-8')
with tempfile.TemporaryDirectory(prefix='guard-') as x:
 d=Path(x)
 os.environ['FD_DATA']=str(d/'state')
 sys.path.insert(0,str(test/skill/'scripts'))
 import reel_cut as m
 st=m.st
 def reject(f):
  try:f()
  except (ValueError,OSError):pass
  else:raise AssertionError('未拒绝无效操作')
 for i,ratio in enumerate(['3:4','4:3']):
  folder=d/f'S{i}'
  pid=f'clipguard{i}001'
  row=dict(id='job-'+pid,path=str(folder),name='同名测试 / 选题',delivered=False)
  st.put(folder/'本期核对.json',st.encode({'项目ID':pid}))
  st.put(folder/'本期来源.json',st.encode({'项目ID':pid}))
  st.put(folder/'制作思路树.json',st.encode(row))
  st.put(st.HOME/'项目索引.json',st.encode({**st.records(),row['id']:row}))
  reject(lambda:m.activate(folder,create=True))
  assert not (folder/'剪辑台').exists()
  st.put(folder/'本期来源.json',st.encode({'项目ID':pid,'用户确认画幅':ratio}))
  m.activate(folder,create=True)
  v=m.read(folder)
  if i==0:prev=v
  else:assert not m.read(d/'S0')['允许写入']
  a=m.active()
  assert a['key']==row['id'] and v['帧率']==120
  candidate=folder/'f.html'
  put(candidate,v['film'].replace('width=','width=1'))
  reject(lambda:m.apply(folder,v['base'],candidate))
  put(candidate,v['film'].replace('</body>','<section><img id="x" src="one.png#t=0,4"></section></body>'))
  shutil.copyfile(test/skill/'assets/framedesk.png',a['root']/'one.png')
  m.apply(folder,v['base'],candidate)
  second=m.read(folder)
  assert 'id="x"' in second['film'] and second['base']!=v['base']
  old=second
  cut=a['root']/'film.html'
  put(cut,old['film'].replace('#t=0,4','#t=0,2'))
  new=m.read(folder)
  assert new['待合并手改']
  reject(lambda:m.apply(folder,old['base'],candidate))
  reject(lambda:m.apply(folder,new['base'],candidate))
  put(candidate,new['film'].replace('</body>','<section><img id="y" src="one.png#t=0,2" at="3"></section></body>'))
  m.pause(row['id'],True)
  reject(lambda:m.apply(folder,new['base'],candidate))
  m.pause(row['id'],False)
  reject(lambda:m.apply(folder,new['base'],candidate))
  m.apply(folder,m.read(folder)['base'],candidate)
  second=m.read(folder)
  assert '#t=0,2' in second['film'] and 'id="y"' in second['film']
  put(candidate,old['film'])
  reject(lambda:m.apply(folder,second['base'],candidate))
  st.put(st.HOME/'项目索引.json',st.encode({**st.records(),row['id']:{**row,'delivered':True}}))
  assert m.active() is None
  reject(lambda:m.activate(folder,create=True))
  st.put(st.HOME/'项目索引.json',st.encode({**st.records(),row['id']:row}))
  m.activate(folder,create=False)
  assert m.read(folder)['content']==second['content'] and m.read(folder)['base']!=second['base']
 print('两种画幅、拒收错误比例、未确认不开工、跨期保护、归档和恢复通过。')
