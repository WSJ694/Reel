"""用 Windows 的 .NET Framework 编译内嵌分段清单的完整安装器。"""
from pathlib import Path
import hashlib
import os
import subprocess

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "dist"
INDEX = ROOT / "distribution/Reel-2.1.4-Full.json"

def build():
    OUT.mkdir(exist_ok=True)
    csc = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    target = OUT / "Install-Reel.exe"
    args = [str(csc), "/nologo", "/t:winexe", "/platform:x64", "/codepage:65001",
            "/utf8output", "/optimize+", "/debug-", "/r:System.Drawing.dll",
            "/r:System.Windows.Forms.dll", "/r:System.IO.Compression.dll",
            "/r:System.Web.Extensions.dll", "/win32icon:desktop\\FrameDesk.ico",
            "/win32manifest:desktop\\desktop.manifest", "/resource:" + str(INDEX) + ",reel.index",
            "/resource:distribution\\Reel-2.1.6-update.zip,reel.update",
            "/resource:installer\\fangmu.py,reel.fang", "/resource:installer\\Fangmu.cmd,reel.cmd",
            "/out:" + str(target), "installer\\Install.cs", "installer\\Setup.cs"]
    subprocess.run(args, cwd=ROOT, check=True)
    print(hashlib.sha256(target.read_bytes()).hexdigest(), target.name)
    return target

if __name__ == "__main__":
    build()
