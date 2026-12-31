"""在临时目录检查已解压的社区版。无需外部账号，不连接 AI。"""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def check(root, work):
    state = work / "AppData/Local/FrameDesk/Community"
    state.mkdir(parents=True)
    copies = work / "取用"
    copies.mkdir()
    env = dict(os.environ, USERPROFILE=str(work), LOCALAPPDATA=str(work / "AppData/Local"),
               FD_LIVE="", FD_DATA=str(state), PYTHONDONTWRITEBYTECODE="1")
    backend = root / "程序"
    py = [str(backend / "python/python.exe"), "-I", "-B", "-X", "utf8"]
    skill = root / "技能/make-vertical-tutorial"
    reader = py + [str(skill / "scripts/session_read.py"), "--all"]

    def read():
        return subprocess.run(reader, cwd=backend, env=env, text=True, encoding="utf-8",
                              capture_output=True, check=True, timeout=18).stdout

    def call(*ops):
        data = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in ops)
        run = subprocess.run(py + ["worker.py"], input=data, cwd=backend, capture_output=True,
                             encoding="utf-8", env=env, check=True, timeout=40)
        out = [json.loads(s) for s in run.stdout.splitlines()]
        assert len(out) == len(ops), run.stderr
        return out

    init, info = call({"op": "init"}, {"op": "assistants", "data": {"action": "status"}})
    assert info["count"] == 51 and len(info["clients"]) == 5, info.get("note")
    assert not init["files"] and len(init["takeIds"]) == 34
    take = [{"op": "take", "data": dict(zip(("g", "id"), key.split("|", 1))),
             "folder": str(copies)} for key in init["takeIds"]]
    folders = [Path(s) for s in call(*take)]
    assert all((p / "工作台来源.txt").is_file() for p in folders)
    assert sum((p / "motion.svg").is_file() for p in folders) == 32
    assert sum((p / "SKILL.md").is_file() for p in folders) == 2
    example = skill / "assets/framedesk.png"
    imported, = call({"op": "import", "files": [str(example)]})
    assert imported["count"] == 1
    own = "我的素材|" + imported["items"][0]["id"]
    ids = ["Koda 灵感|reel-14", "Koda 灵感|reel-11"]
    book = dict(id="test-draft", name="练习", step=2, leaf="2-2", notes={}, extra=[],
                pins={"2-2": ids, "3-2": [own]})

    def save(rev):
        payload = dict(current=book["id"], books=[book])
        value, = call({"op": "tree", "data": dict(action="save", rev=rev, data=payload, probe=True)})
        return value

    first = save(0)
    assert first.get("rev") == 1, first
    text = read()
    assert "【原文结束】" in text and own in text and text.index(ids[0]) < text.index(ids[1])
    ids.reverse()
    assert save(0).get("conflict")
    assert save(1)["rev"] == 2
    text = read()
    assert text.index(ids[0]) < text.index(ids[1])
    book["pins"]["5-1"] = [ids[0]]
    assert save(2).get("error")
    current, = call({"op": "tree", "data": {"action": "read"}})
    assert current["rev"] == 2 and "5-1" not in current["data"]["books"][0]["pins"]
    assert not (work / ".codex").exists()
    print("通过。已核对 51 项要求、5 个入口、34 份副本、导入、分支顺序、冲突和禁放。")


if __name__ == "__main__":
    with TemporaryDirectory() as temp:
        check(Path(sys.argv[1]).resolve(), Path(temp))

