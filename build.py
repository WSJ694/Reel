"""在 Windows x64 上用已固定摘要的嵌入式 Python 和 WebView2 SDK 构建 Reel。"""
import argparse
import hashlib
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
VERSION = "2.1.4"
PYTHON = ("python-3.13.17-embed-amd64.zip",
          "https://www.python.org/ftp/python/3.13.17/python-3.13.17-embed-amd64.zip",
          "9e35319bffedab8b36ad44d8f377cb4f1733bcec257a0b6d04d94f01486ddb38")
WEBVIEW = ("wv2.zip",
           "https://api.nuget.org/v3-flatcontainer/microsoft.web.webview2/1.0.4443.33/microsoft.web.webview2.1.0.4443.33.nupkg",
           "a570cb0767db31c525040c4f889aa32cedbd71ff92d5fc2e0e98b85f9530d44b")


def fetch(cache, package):
    name, url, digest = package
    target = cache / name
    if not target.exists():
        print("获取依赖", name, flush=True)
        with urlopen(url, timeout=90) as response:
            raw = response.read()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise RuntimeError("远端文件与记录摘要不符，未使用 " + name)
        target.write_bytes(raw)
    if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
        raise RuntimeError("缓存文件摘要不符 " + name)
    return target


def build(cache, output):
    cache.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    csc = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    if not csc.is_file():
        raise SystemExit("缺少 .NET Framework x64 C# 编译器。")
    native = HERE / "desktop"
    target = output / f"Reel-{VERSION}-Windows-x64.zip"
    with tempfile.TemporaryDirectory(prefix="reel-", dir=output) as work:
        root = Path(work) / "Reel"
        shutil.copytree(HERE / "app", root, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.tmp", ".DS_Store"))
        backend = root / "程序"
        with ZipFile(fetch(cache, PYTHON)) as py:
            py.extractall(backend / "python")
        (backend / "python/python313._pth").write_text(
            "python313.zip\n.\n../../技能/make-vertical-tutorial/scripts\n", encoding="utf-8")
        with ZipFile(fetch(cache, WEBVIEW)) as sdk:
            for key in ["lib/net462/Microsoft.Web.WebView2.Core.dll",
                        "lib/net462/Microsoft.Web.WebView2.WinForms.dll",
                        "runtimes/win-x64/native/WebView2Loader.dll"]:
                (backend / Path(key).name).write_bytes(sdk.read(key))
        args = [str(csc), "/nologo", "/codepage:65001", "/utf8output", "/platform:x64",
                "/optimize+", "/debug-", "/r:System.Drawing.dll", "/r:System.Windows.Forms.dll",
                "/r:System.IO.Compression.dll", "/r:System.IO.Compression.FileSystem.dll"]
        refs = ["/r:" + str(f) for f in sorted(backend.glob("Microsoft.Web.WebView2.*.dll"))]
        subprocess.run(args + refs + ["/t:library", "/r:System.Web.Extensions.dll",
                       "/out:" + str(backend / "Desk.dll"), "Commands.cs", "Desk.cs"], cwd=native, check=True)
        subprocess.run(args + ["/t:winexe", "/win32icon:FrameDesk.ico", "/win32manifest:desktop.manifest",
                       "/out:" + str(root / "Reel.exe"), "Launch.cs"], cwd=native, check=True)
        shutil.copyfile(HERE / "README.md", root / "README.md")
        notice = (HERE / "NOTICE.md").read_text(encoding="utf-8").replace("(app/程序/", "(程序/")
        (root / "NOTICE.md").write_text(notice, encoding="utf-8")
        shutil.copytree(HERE / "docs", root / "docs")
        with ZipFile(target, "w", compression=ZIP_DEFLATED, compresslevel=6) as dest:
            for path in sorted(root.rglob("*")):
                if path.is_file():
                    dest.write(path, path.relative_to(work))
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    (output / "SHA256SUMS.txt").write_text(digest + "  " + target.name + "\n", encoding="ascii")
    print(target.name, target.stat().st_size, digest)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--cache", type=Path, default=HERE / ".cache")
    cli.add_argument("--out", type=Path, default=HERE / "dist")
    options = cli.parse_args()
    build(options.cache.resolve(), options.out.resolve())

