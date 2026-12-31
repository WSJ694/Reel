"""从 Reel 把独立实现复制到新目录。保留原库和原版记录。"""
import argparse,json,os,sys,shutil
from pathlib import Path
def locate():
 root=Path(__file__).resolve().parents[3]
 if not (root/'资源/可编辑组件/索引.json').is_file():
  pointer=Path(os.environ.get('LOCALAPPDATA',''))/'FrameDesk/完整程序位置.txt'
  if not pointer.is_file():raise SystemExit('未找到 Reel 本机程序位置。')
  root=Path(pointer.read_text(encoding='utf-8-sig').strip()).resolve()
 lib=root/'资源/可编辑组件'
 return root,lib,json.loads((lib/'索引.json').read_text(encoding='utf8'))
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('id',nargs='?')
 p.add_argument('--out',type=Path,help='目标为尚不存在的新文件夹')
 a=p.parse_args()
 root,lib,db=locate()
 if a.id is None:
  for k,rel in db.items():print(k,rel)
  return
 if a.id not in db:raise SystemExit('没有这个独立组件编号。原工程请在工作台对应卡片查看。')
 src=(root/db[a.id]).resolve()
 if not src.is_relative_to(lib.resolve()) or not (src/'scene.js').is_file():raise SystemExit('组件不完整。')
 if not a.out:print(src/'index.html');return
 dest=a.out.resolve()
 if dest.is_relative_to(root) or dest.exists():raise SystemExit('请选择 Reel 包外、尚不存在的副本目录。')
 dest.parent.mkdir(parents=True,exist_ok=True)
 shutil.copytree(src,dest)
 print(dest/'index.html')
if __name__=='__main__':main()
