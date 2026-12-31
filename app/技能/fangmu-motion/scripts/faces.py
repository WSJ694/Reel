"""Resolve the six platform faces by PostScript name. Emit a face stream only on request."""
import io
import struct
import sys
from pathlib import Path
from fontTools.ttLib import TTCollection

FACES = {
    "Lantinghei.ttc": {"FZLTTHK--GBK1-0": "LT"},
    "Avenir Next.ttc": {"AvenirNext-Heavy": "AVH", "AvenirNext-Bold": "AVB"},
    "PingFang.ttc": {"PingFangSC-Regular": "PFR", "PingFangSC-Medium": "PFM",
                    "PingFangSC-Semibold": "PFS"},
}


def system_faces():
    for name, wanted in FACES.items():
        roots = ("/System/Library/Fonts", "/System/Library/AssetsV2", "/Library/Fonts",
                 str(Path.home() / "Library/Fonts"))
        missing = dict(wanted)
        for root in roots:
            for src in sorted(Path(root).rglob(name)):
                coll = TTCollection(src, lazy=True)
                try:
                    for f in coll.fonts:
                        ps = f["name"].getDebugName(6)
                        if ps in missing:
                            yield missing.pop(ps), ps, f
                finally:
                    coll.close()
                if not missing:
                    break
            if not missing:
                break
        


if __name__ == "__main__":
    stream = sys.argv[1:] == ["--stream"]
    if stream and sys.stdout.isatty():
        sys.exit("二进制数据仅供 paint.cjs 读取。")
    for alias, ps, face in system_faces():
        if stream:
            b = io.BytesIO()
            face.recalcTimestamp = False
            face.save(b)
            sys.stdout.buffer.write(struct.pack(">3sI", alias.encode(), b.tell()))
            sys.stdout.buffer.write(b.getvalue())
        else:
            print(alias, ps, face["name"].getDebugName(4))

