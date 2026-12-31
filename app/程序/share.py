"""Reel 干净分享包。只使用发布清单记录的原始字节与路径。"""
from pathlib import Path
import sys,os,json,hashlib,zipfile,uuid,shutil
ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/'程序/发布清单.json'
ALREADY={'.mp4','.zip','.webp','.jpeg','.jpg','.gif','.png','.webm','.mp3','.ogg','.wav','.m4a','.mov','.m4v','.woff2','.gz','.avif','.pdf','.ttc'}
def archive(dest):
 dest=Path(dest).resolve()
 if not dest.parent.is_dir() or dest.suffix.lower()!='.zip' or dest.is_relative_to(ROOT):raise ValueError('请选择 Reel 目录之外的 ZIP 文件。')
 temp=dest.with_name('Reel-'+uuid.uuid4().hex+'.tmp')
 text=MANIFEST.read_bytes()
 rows=json.loads(text.decode('utf8'))
 def add(z,name,size,digest,source=None):
  e=zipfile.ZipInfo('Reel/'+name,date_time=(2026,1,1,0,0,0))
  e.create_system=0;e.external_attr=32;e.file_size=size
  e.compress_type=zipfile.ZIP_STORED if Path(name).suffix.lower() in ALREADY else zipfile.ZIP_DEFLATED
  e._compresslevel=2
  if source is None:z.writestr(e,text);return
  h=hashlib.sha256()
  with source.open('rb') as fp,z.open(e,'w',force_zip64=size>1900000000) as op:
   while block:=fp.read(1024*1024):h.update(block);op.write(block)
  if h.hexdigest()!=digest:raise ValueError('文件与发布清单不一致。为保护隐私，未分享修改内容。'+name)
 try:
  with zipfile.ZipFile(temp,'x',allowZip64=True) as z:
   for name,(digest,size) in rows.items():
    source=ROOT/name
    if source==MANIFEST or '..' in Path(name).parts or source.is_symlink() or source.is_junction() or not source.is_relative_to(ROOT) or source.stat().st_size!=size:
     raise ValueError('程序原件不完整。'+name)
    add(z,name,size,digest,source)
   add(z,'程序/发布清单.json',len(text),None)
  with zipfile.ZipFile(temp) as z:
   if len(z.infolist())!=len(rows)+1 or z.read('Reel/程序/发布清单.json')!=text:raise ValueError('分享包写入不完整。')
  os.replace(temp,dest)
 finally:temp.unlink(missing_ok=True)
if __name__=='__main__':archive(os.environ['REEL_ARCHIVE'])
