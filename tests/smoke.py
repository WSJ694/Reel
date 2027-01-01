"""在临时目录检查已解压的四库完整版。无需外部账号，不连接 AI。"""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def check(root, work, full=False):
    state = work / "AppData/Local/FrameDesk/Complete"
    state.mkdir(parents=True)
    copies = work / "取用"
    copies.mkdir()
    env = dict(os.environ, HOME=str(work), USERPROFILE=str(work), LOCALAPPDATA=str(work / "AppData/Local"),
               FD_LIVE="", FD_DATA=str(state), PYTHONDONTWRITEBYTECODE="1")
    backend = root / "程序"
    py = [sys.executable if sys.platform == "darwin" else str(backend / "python/python.exe"), "-I", "-B", "-X", "utf8"]
    skill = root / "技能/make-vertical-tutorial"
    reader = py + [str(skill / "scripts/session_read.py"), "--all"]

    def read():
        return subprocess.run(reader, cwd=backend, env=env, text=True, encoding="utf-8",
                              capture_output=True, check=True, timeout=18).stdout

    def call(*ops):
        data = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in ops)
        run = subprocess.run(py + ["worker.py"], input=data, cwd=backend, capture_output=True,
                             encoding="utf-8", env=env, check=True, timeout=max(240, len(ops)*40))
        out = [json.loads(s) for s in run.stdout.splitlines()]
        assert len(out) == len(ops), run.stderr
        return out

    init, info = call({"op": "init"}, {"op": "assistants", "data": {"action": "status"}})
    assert info["count"] == 51 and len(info["clients"]) == 5, info.get("note")
    assert not init["files"] and not init["owner"]
    ids = init["takeIds"]
    assert len(ids) == len(set(ids)) == 1141
    groups = {"Koda 灵感":363, "效果与转场":328, "MotionFace":110, "E 盘源码":282, "配套技能":58}
    for name, expected in groups.items():
        assert sum(key.startswith(name + "|") for key in ids) == expected
    assert "配套技能|fangmu-motion" in ids
    assert len([p for p in (root / "技能/fangmu-motion").rglob("*") if p.is_file()]) >= 92
    chosen = ids if full else [next(key for key in ids if key.startswith(name + "|"))
                                for name in groups] + ["配套技能|fangmu-motion"]
    for start in range(0, len(chosen), 36):
        keys = chosen[start:start+36]
        take = [{"op": "take", "data": dict(zip(("g", "id"), key.split("|", 1))),
                 "folder": str(copies)} for key in keys]
        for key, result in zip(keys, call(*take)):
            assert isinstance(result, str), (key, result)
            p = Path(result)
            assert p.parent == copies and (p / "工作台来源.txt").is_file()
            assert key.split("|", 1)[1] in (p / "工作台来源.txt").read_text(encoding="utf-8-sig")
            assert any(a.name != "工作台来源.txt" and a.is_file() and a.stat().st_size for a in p.rglob("*"))
            if key.startswith("配套技能|"):
                assert (p / "SKILL.md").is_file()
        print("已取用", min(start+36, len(chosen)), "/", len(chosen), flush=True)
    example = skill / "assets/framedesk.png"
    imported, = call({"op": "import", "files": [str(example)]})
    assert imported["count"] == 1
    own = "我的素材|" + imported["items"][0]["id"]
    ids = ["Koda 灵感|p63-dark-card-wall", "Koda 灵感|p64-hud-loop-ring"]
    book = dict(id="test-draft", name="练习", step=2, leaf="2-2", notes={}, extra=[],
                pins={"2-2": ids, "3-2": [own]})

    def save(rev):
        payload = dict(current=book["id"], books=[book])
        value, = call({"op": "tree", "data": dict(action="save", rev=rev, data=payload, probe=True)})
        return value

    first = save(0)
    assert first.get("rev") == 1, first
    text = read()
    assert all(key in text for key in ("过渡帧","中间状态","静音原速连贯","开场五秒接正文也不例外","同轴翻面","轮廓接力"))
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
    print("通过。已核对 51 项要求、5 个入口、1,141 项索引、导入、分支顺序、冲突和禁放。")


if __name__ == "__main__":
    with TemporaryDirectory(dir=os.environ.get("REEL_TEST_TMP")) as temp:
        check(Path(sys.argv[1]).resolve(), Path(temp), "--all" in sys.argv[2:])

