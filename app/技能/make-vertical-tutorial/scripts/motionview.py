"""为任意新片的动效实测报告生成本地逐帧回看页。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import math,json,argparse,sys,subprocess
from pathlib import Path
import motionproof as proof
def render(src,out):
 p=proof.read(src)
 clip=Path(p['视频']);doc=Path(p['轨迹'])
 proof.need(proof.calculate(clip,doc)==p,'本版视频、轨迹或源文件已变，请重做实测')
 proof.need(out.suffix.lower()=='.html' and out.resolve() not in {Path(f).resolve() for v in p['源文件'].values() for f in v},'输出页面不能覆盖源工程')
 data={'clip':clip.as_uri(),'title':clip.name,'rate':p['帧率'],'n':p['帧数'],'tracks':[]}
 for row,info in zip(proof.read(doc)['tracks'],p['轨道'],strict=True):
  xy=row['points']
  speed=[math.dist(a,b)*p['帧率'] for a,b in zip(xy,xy[1:])]
  data['tracks'].append(dict(info,speed=speed))
 raw=Path(__file__).with_name('motionview.html').read_text('utf8')
 raw=raw.replace('__DATA__',json.dumps(data,ensure_ascii=False,allow_nan=False).replace('<',r'\u003c'))
 out.write_text(raw,'utf-8')
 print('回看页',out,'视频保持本机引用。播放显示受屏幕刷新率及解码能力限制，交接点请逐帧看。')
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('report',type=Path);a=parser.parse_args()
 try:render(a.report.resolve(),a.report.resolve().with_suffix('.回看.html'))
 except (ValueError,IndexError,KeyError,TypeError,subprocess.SubprocessError,OSError) as e:sys.exit('无法生成回看页。'+str(e))