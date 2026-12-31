"""只读开场要求。"""
import sys
from pathlib import Path
if __name__=="__main__":
    if sys.argv[1:]!=["opening"]:
        raise SystemExit("用法为 guide.py opening。项目管理见 story_tree.py --help。")
    print((Path(__file__).resolve().parents[1]/"references/开场五秒.md").read_text("utf-8"))
