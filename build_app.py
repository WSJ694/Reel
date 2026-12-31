"""在独立目录重建 Windows 桌面端。资源和运行库来自同一版本的正式安装目录。"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def build(base, dst):
    if (dst.exists() or dst.is_relative_to(base) or base.is_relative_to(dst) or
            dst.is_relative_to(HERE / "app")):
        raise SystemExit("请在现有安装和源码 app 之外选择一个不存在的新目录。")
    subprocess.run([sys.executable, "-B", str(HERE / "tests/verify.py"), str(base)], check=True)
    manifest = json.loads((base / "程序/发布清单.json").read_text(encoding="utf-8-sig"))
    csc = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    dst.mkdir(parents=True)
    for name in manifest:
        if name in ("Reel.exe", "程序/Desk.dll"):
            continue
        modified = HERE / "app" / name
        src = modified if modified.is_file() else base / name
        target = dst / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, target)
    # 这是开发目录。保留官方数据清单供比对，修改后的文件不会通过官方校验。
    shutil.copyfile(base / "程序/发布清单.json", dst / "程序/发布清单.json")
    shutil.copyfile(HERE / "installer/fangmu.py", dst / "程序/fangmu.py")
    shutil.copyfile(HERE / "installer/Fangmu.cmd", dst / "Fangmu.cmd")
    common = [str(csc), "/nologo", "/platform:x64", "/codepage:65001", "/utf8output",
              "/optimize+", "/debug-", "/r:System.Drawing.dll", "/r:System.Windows.Forms.dll",
              "/r:System.IO.Compression.dll", "/r:System.IO.Compression.FileSystem.dll"]
    libs = ["/r:" + str(p) for p in (dst / "程序").glob("Microsoft.Web.WebView2.*.dll")]
    subprocess.run(common + libs + ["/t:library", "/r:System.Web.Extensions.dll",
                   "/out:" + str(dst / "程序/Desk.dll"), "Desk.cs", "Commands.cs"],
                   check=True, cwd=HERE / "desktop")
    subprocess.run(common + ["/t:winexe", "/win32icon:FrameDesk.ico", "/win32manifest:desktop.manifest",
                   "/out:" + str(dst / "Reel.exe"), "Launch.cs"], check=True, cwd=HERE / "desktop")
    print("生成开发目录", dst)


if __name__ == "__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("base", type=Path)
    cmd.add_argument("output", type=Path)
    args = cmd.parse_args()
    build(args.base.resolve(), args.output.resolve())
