"""从 2.1.4 已发布的四库原包与当前公共源码生成 Windows 和 macOS 共用的更新。"""
import argparse, hashlib, json, os, subprocess, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAN = "程序/发布清单.json"
BASE = "15a0a118d5d9d4830d56bae74a6c3ab93808d1085a10354517f4e1cbf78f549c"
def pack(source):
    if source.is_file():
        with zipfile.ZipFile(source) as base:
            manifest = base.read("Reel/" + MAN)
    else:
        manifest = (source/MAN).read_bytes()
    if hashlib.sha256(manifest).hexdigest() != BASE:
        raise SystemExit("请提供 2.1.4 原始完整版目录或原始 ZIP。")
    db = json.loads(manifest)
    files = {}
    for name in (ROOT/"distribution/update-files.txt").read_text("utf-8").splitlines():
        path = ROOT/"app"/name
        if not path.resolve().is_relative_to((ROOT/"app").resolve()) or not path.is_file() or path.is_symlink():
            raise ValueError(name)
        files[name] = path.read_bytes()
    out = ROOT/"dist"
    out.mkdir(exist_ok=True)
    compiler=Path(os.environ["WINDIR"])/"Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    subprocess.run([str(compiler),"/nologo","/platform:x64","/codepage:65001","/utf8output",
        "/optimize+","/debug-","/r:System.Drawing.dll","/r:System.Windows.Forms.dll","/t:winexe",
        "/win32icon:FrameDesk.ico","/win32manifest:desktop.manifest","/out:"+str(out/"Reel.exe"),
        "Launch.cs"],cwd=ROOT/"desktop",check=True)
    files["Reel.exe"]=(out/"Reel.exe").read_bytes()
    for name,data in files.items():
        db[name]=[hashlib.sha256(data).hexdigest(),len(data)]
    files[MAN]=json.dumps(db,ensure_ascii=False,separators=(",",":")).encode()
    with zipfile.ZipFile(ROOT/"distribution/Reel-2.1.5-update.zip","w") as z:
        for name,data in files.items():
            info=zipfile.ZipInfo(name,(2026,12,31,0,0,0))
            info.create_system=0
            info.external_attr=32
            z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    print("清单 SHA-256",hashlib.sha256(files[MAN]).hexdigest(),"文件数",len(db)+1)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    pack(parser.parse_args().source)
