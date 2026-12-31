"""只清理本机桌面参考库中确认相同的普通视频。缺少回收能力时原地保留。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import hashlib
import os
from pathlib import Path
import stat
from contextlib import contextmanager

ROOT = FD.REF
BLOCK = 1024 * 1024


def linked(info):
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & (stat.FILE_ATTRIBUTE_REPARSE_POINT | stat.FILE_ATTRIBUTE_OFFLINE))


def files(root):
    """显式跳过目录联接、符号链接和离线占位，不进入其他素材库。"""
    if not root.is_dir() or any(linked(p.lstat()) for p in (root, *root.parents)):
        raise OSError(f"参考目录不可用或经过链接，保留原件。{root}")
    pending = [root]
    found = []
    while pending:
        for f in pending.pop().iterdir():
            info = f.lstat()
            if linked(info):
                print("跳过链接或离线文件", f)
            elif stat.S_ISDIR(info.st_mode):
                pending.append(f)
            elif stat.S_ISREG(info.st_mode):
                found.append(f)
    # 优先保留浅层、较早建立的副本，时间相同按文件名稳定排序。
    return sorted(found, key=lambda f:(len(f.parts), getattr(f.stat(), "st_birthtime_ns", 0), str(f).casefold()))


def checked(root, name):
    sub = Path(name)
    if not sub.parts or sub.anchor or ".." in sub.parts or ":" in str(sub):
        raise ValueError("不是库内的相对路径")
    f = root / sub
    if f.suffix.lower() in {".part",".partial",".crdownload",".download",".tmp",".temp",".downloading",".aria2"}:
        raise ValueError("尚未完成的下载或临时文件")
    if (not root.is_absolute() or f.resolve(strict=True) != f or
        not f.resolve(strict=True).is_relative_to(root) or
        any(linked(p.lstat()) for p in (f, *f.parents))):
        raise ValueError("路径越界或存在链接")
    info = f.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size <= 0:
        raise ValueError("非普通独立视频")
    return f, (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def recycle(f):
    """使用 Windows 原生回收站，禁用无提示的永久删除回退。"""
    if os.name != "nt" or not f.is_absolute() or not f.is_relative_to(ROOT) or f == ROOT:
        raise ValueError("无法安全回收此路径")
    import pythoncom
    import win32file
    from win32com.shell import shell, shellcon
    if win32file.GetDriveType(f.anchor) != 3:
        raise ValueError("仅支持本地固定盘")
    shell.SHQueryRecycleBin(f.anchor)
    operation = pythoncom.CoCreateInstance(shell.CLSID_FileOperation, None,
                      pythoncom.CLSCTX_ALL, shell.IID_IFileOperation)
    # FOFX_RECYCLEONDELETE 要求回收，FOFX_EARLYFAILURE 在遇到错误时停止。
    operation.SetOperationFlags(0x00080000 | shellcon.FOFX_EARLYFAILURE | shellcon.FOF_ALLOWUNDO |
                                 shellcon.FOF_NOCONFIRMATION | shellcon.FOF_NOERRORUI | shellcon.FOF_SILENT)
    item = shell.SHCreateItemFromParsingName(str(f), None, shell.IID_IShellItem)
    operation.DeleteItem(item)
    operation.PerformOperations()
    if operation.GetAnyOperationsAborted() or f.exists():
        raise OSError("Windows 没有完成回收")


@contextmanager
def stable(f):
    """比较时拒绝仍在写入或同步的副本，保留者在回收完成前禁止改写和删除。"""
    import win32file, win32con
    lock = win32file.CreateFile(str(f), win32con.GENERIC_READ, win32con.FILE_SHARE_READ,
                               None, win32con.OPEN_EXISTING, win32con.FILE_ATTRIBUTE_NORMAL, None)
    try:
        with f.open("rb") as stream:
            yield stream
    finally:
        lock.Close()


def remove_copy(root, keep, extra, expected):
    """保留者始终保持打开。逐字节比对，并再次核对路径、文件身份和扫描时摘要。"""
    if root != ROOT:
        raise ValueError("只允许清理桌面参考视频")
    a, sa = checked(root, keep)
    b, sb = checked(root, extra)
    if a.samefile(b) or sa[2] != sb[2]:
        raise ValueError("路径相同或大小变化")
    digest = hashlib.sha256()
    with stable(a) as original:
        with stable(b) as candidate:
            while True:
                x, y = original.read(BLOCK), candidate.read(BLOCK)
                if x != y:
                    raise ValueError("字节不同，保留两份")
                if not x:
                    break
                digest.update(x)
        if digest.hexdigest() != expected or checked(root, keep) != (a, sa) or checked(root, extra) != (b, sb):
            raise ValueError("比对期间文件变化")
        recycle(b)


def tidy(root, matched):
    """输入仅来自刚完成的媒体扫描，不接受外部清单或任意待删除路径。"""
    moved, skipped = [], []
    for key, row in matched.items():
        names = row["相同文件"]
        if len(names) < 2:
            continue
        keep = names[0]
        for extra in names[1:]:
            record = {"保留":keep, "副本":extra, "SHA256":key}
            try:
                if not (float(row.get("秒") or 0) > 0 and row.get("宽") and row.get("高")):
                    raise ValueError("缺少可核实的视频时长或尺寸")
                remove_copy(root, keep, extra, key)
            except Exception as error:
                skipped.append({**record, "原因":str(error)})
                print("暂未清理，请核实", extra, str(error))
            else:
                moved.append(record)
                print("保留", keep, "移入回收站", extra)
    return {"已回收":moved, "待核实":skipped}
