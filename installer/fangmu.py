"""方木的便携运行入口。只使用安装目录，不改 PATH 或电脑上的其他 Node 项目。"""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import time
from tempfile import TemporaryDirectory
from urllib.request import Request, urlopen
from zipfile import ZipFile

BIN = Path(__file__).resolve().parent
ROOT = BIN.parent
TOOLS = BIN / "方木运行库-9.1"
PACKS = (
    ("ffmpeg", "https://github.com/GyanD/codexffmpeg/releases/download/9.1/ffmpeg-9.1-essentials_build.zip",
     119467219, "b9bbbb3acece000cbeec994f856649354e52c773807841e78908374b24d658fd"),
    ("canvas", "https://registry.npmjs.org/@napi-rs/canvas/-/canvas-0.1.100.tgz",
     32310, "ec7dc504d4ade7fd36846d16643e50eed5c914335f3a86b6a2a8d632391e5bfa"),
    ("canvas-win32-x64-msvc", "https://registry.npmjs.org/@napi-rs/canvas-win32-x64-msvc/-/canvas-win32-x64-msvc-0.1.100.tgz",
     15216851, "a918366995d85d6989bd85c1c82f21eae90479cb1df40c2d6867ccb00338595b"),
)

def valid(dest, size, digest):
    if not dest.is_file() or dest.stat().st_size != size:
        return False
    with dest.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() == digest

def fetch(src, size, digest, dest, work):
    if valid(dest, size, digest):
        return
    if dest.exists():
        raise ValueError("缓存已改变，请移出 " + str(dest))
    for attempt in range(3):
        try:
            tmp = work / (digest + "-" + str(attempt))
            download(src, size, digest, tmp)
            tmp.rename(dest)
            return
        except (OSError, ValueError):
            if attempt == 2:
                raise
            time.sleep(2 + attempt * 4)

def download(src, size, digest, dest):
    print("准备", src.rsplit("/", 1)[-1], flush=True)
    with urlopen(Request(src, headers={"User-Agent": "Reel-Fangmu/2.1.4"}), timeout=60) as res:
        if not res.geturl().startswith("https://"):
            raise ValueError("下载未使用 HTTPS")
        with dest.open("xb") as f:
            while b := res.read(256 * 1024):
                if f.tell() + len(b) > size:
                    raise ValueError("安装包长度异常")
                f.write(b)
    if not valid(dest, size, digest):
        raise ValueError("组件校验失败，请稍后重试")

def setup():
    if TOOLS.is_dir():
        return
    with TemporaryDirectory(dir=BIN, prefix=".fangmu-") as tmp:
        stage = Path(tmp) / "run"
        stage.mkdir()
        cache = BIN / ".fangmu-cache"
        cache.mkdir(exist_ok=True)
        if cache.is_symlink() or cache.is_junction():
            raise ValueError("缓存目录不能为链接。")
        for name, url, size, digest in PACKS:
            pkg = cache / url.rsplit("/", 1)[-1]
            fetch(url, size, digest, pkg, Path(tmp))
            if name == "ffmpeg":
                with ZipFile(pkg) as z:
                    for entry in ("bin/ffmpeg.exe", "bin/ffprobe.exe", "LICENSE", "README.txt"):
                        with z.open("ffmpeg-9.1-essentials_build/" + entry) as s:
                            with (stage / Path(entry).name).open("xb") as f:
                                shutil.copyfileobj(s, f, 262144)
            else:
                dst = stage / "node_modules/@napi-rs" / name
                dst.mkdir(parents=True)
                with tarfile.open(pkg, mode="r:gz") as tg:
                    for item in tg:
                        if (not item.isfile() or item.name != "package/" + Path(item.name).name
                                or ":" in item.name or Path(item.name).name in ("", ".", "..")):
                            raise ValueError("包内文件异常")
                        with tg.extractfile(item) as s, (dst / Path(item.name).name).open("xb") as f:
                            shutil.copyfileobj(s, f, 262144)
        stage.rename(TOOLS)
        try:
            for _, url, _, _ in PACKS:
                (cache / url.rsplit("/", 1)[-1]).unlink(missing_ok=True)
            cache.rmdir()
        except OSError:
            pass

def run(args):
    env = dict(os.environ, FM_RUNTIME=str(TOOLS), FFMPEG=str(TOOLS/"ffmpeg.exe"),
               FFPROBE=str(TOOLS/"ffprobe.exe"), NODE_OPTIONS="", NODE_PATH="")
    return subprocess.call([str(BIN/"node/node.exe"),
                            str(ROOT/"技能/fangmu-motion/scripts/render.cjs"), *args], env=env)

def main():
    args = sys.argv[1:] or ["doctor"]
    if args[0] not in ("doctor", "demo", "proof", "render"):
        raise ValueError("可用命令为 doctor、demo、proof 或 render。")
    setup()
    return run(args)

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        print("方木运行库未就绪。可在联网后重新打开 Fangmu.cmd。", str(error), file=sys.stderr)
        sys.exit(1)

