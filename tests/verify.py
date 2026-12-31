"""在安装目录之外运行，仅核对 Reel 发行清单中的原始文件，不读取个人工作区。"""
import hashlib
import json
from pathlib import Path
import sys


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(root):
    root = root.resolve()
    index = root / "程序/发布清单.json"
    if sha(index) != "15a0a118d5d9d4830d56bae74a6c3ab93808d1085a10354517f4e1cbf78f549c":
        raise SystemExit("发行清单与 2.1.4 四库版不一致。")
    rows = json.loads(index.read_text(encoding="utf-8-sig"))
    failed = 0
    for i, (name, (digest, size)) in enumerate(rows.items(), 1):
        p = root / name
        if (not p.is_file() or not p.resolve().is_relative_to(root) or p.stat().st_size != size
                or sha(p) != digest):
            print("缺少或已变更", name)
            failed += 1
        if i % 2000 == 0:
            print(i, "/", len(rows), flush=True)
    if failed:
        raise SystemExit(f"有 {failed} 个原始文件需要核对。")
    print(f"{len(rows) + 1:,} 个原始文件核对通过。安装辅助工具和使用者新增的文件不在此清单中。")


if __name__ == "__main__":
    verify(Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd())
