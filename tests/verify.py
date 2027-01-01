"""在安装目录之外运行，仅核对 Reel 发行清单中的原始文件，不读取个人工作区。"""
import hashlib
import os
import stat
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
    expected = ("5f5119385f898e885ee69790852b5b7bb97106387206d65dcce88177932f8881" if not (root/"Reel.exe").exists() else
                "f9a8f1b2faa29d5bfa217b6992192f474429fd374b0a17f4e1056f77adf19167")
    if sha(index) != expected:
        raise SystemExit("发行清单与 2.1.7 四库版不一致。")
    rows = json.loads(index.read_text(encoding="utf-8-sig"))
    # 每个父目录只检查一次。只遍历可信清单列出的路径，不进入用户工作区。
    def regular(p,folder=False):
        try:
            st=p.lstat()
        except OSError:
            return False
        if getattr(st,"st_file_attributes",0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            return False
        return stat.S_ISDIR(st.st_mode) if folder else stat.S_ISREG(st.st_mode)
    checked = {root}
    failed = 0
    for i, (name, (digest, size)) in enumerate(rows.items(), 1):
        p = root / name
        folder = p.parent
        if folder not in checked:
            while folder not in checked:
                if not folder.is_relative_to(root) or not regular(folder,True):
                    raise SystemExit(f"目录异常 {folder}")
                checked.add(folder)
                folder = folder.parent
        if (not regular(p) or p.stat().st_size != size or sha(p) != digest):
            print("缺少或已变更", name)
            failed += 1
        if i % 2000 == 0:
            print(i, "/", len(rows), flush=True)
    if failed:
        raise SystemExit(f"有 {failed} 个原始文件需要核对。")
    print(f"{len(rows) + 1:,} 个原始文件核对通过。安装辅助工具和使用者新增的文件不在此清单中。")


if __name__ == "__main__":
    verify(Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd())
