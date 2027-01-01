"""完整工作台的本机助手连接。启动、检测和移动目录均不会修改助手规则。"""
import datetime
import hashlib
import json
import os
from pathlib import Path
import threading
import uuid
import shlex
import sys

IDS = ('codex', 'deepseek', 'doubao', 'claude', 'antigravity')
SLUG = 'framedesk-video-full'
BEGIN = '<!-- framedesk-video-full:begin v1 -->'
END = '<!-- framedesk-video-full:end -->'
LOCK = threading.RLock()
HOME = Path.home()
MAC = sys.platform=='darwin'
LOCAL = HOME/'Library/Application Support' if MAC else Path(os.environ.get('LOCALAPPDATA') or HOME / 'AppData/Local')
ROOT = STATE = BASE = DATA = None


def configure_root(root, state):
    """只设置路径。安装目录只读，连接记录放在接收方自己的工作区。"""
    global ROOT, STATE, BASE, DATA
    with LOCK:
        ROOT, STATE = Path(root).resolve(), Path(state).resolve()
        BASE, DATA = ROOT / '技能/make-vertical-tutorial', STATE / '助手连接'


def codex_scope():
    # 只有检测到另一个视频入口或此前明确建立的独立入口，才分隔工作区。
    # 不在用户的原有全局配置上附加第二条相互冲突的制作流程。
    if not STATE:return False
    own=DATA/'codex.json'
    if own.is_file():
        info=json.loads(existing(own))
        return bool(info.get('scoped'))
    d=HOME/'.codex'
    if not d.is_dir():return False
    old=(existing(d/'AGENTS.md') or b'').decode('utf-8-sig')
    return (d/'AGENTS.override.md').is_file() or ('session_read.py' in old and 'guide.py' in old and BEGIN not in old)

def paths(k):
    if k=='codex' and codex_scope():
        d=STATE/'Reel 工作区'
        return d/'AGENTS.md',d/'.agents/skills'/SLUG/'SKILL.md'

    if k == 'doubao':
        d = LOCAL / 'Doubao/User Data/Default/.doubao/agent_mode/workspace'
        if MAC:
            candidates=[LOCAL/name for name in ('Doubao/User Data/Default/.doubao/agent_mode/workspace',
                'Doubao/Default/.doubao/agent_mode/workspace','Doubao/.doubao/agent_mode/workspace')]
            found=[v for v in candidates if v.is_dir()]
            if len(found)!=1:
                raise ValueError('未定位唯一的豆包本地工作区。请在支持本地工作的豆包客户端中打开工作区，或复制下方说明。')
            d=found[0]
        return d / 'AGENTS.md', d / '.user_skills' / SLUG / 'SKILL.md'
    if k == 'antigravity':
        d = HOME / '.gemini'
        return d / 'GEMINI.md', d / 'config/skills' / SLUG / 'SKILL.md'
    d = HOME / {'codex': '.codex', 'deepseek': '.dsh', 'claude': '.claude'}[k]
    return d / ('CLAUDE.md' if k == 'claude' else 'AGENTS.md'), d / 'skills' / SLUG / 'SKILL.md'


def executable():
    return Path(sys.executable).resolve() if MAC else ROOT / '程序/python/python.exe'


def quote(path):
    if MAC:return shlex.quote(str(path))
    return "'" + str(path).replace("'", "''") + "'"


def rule(k=None):
    runner = ('' if MAC else '& ') + quote(executable()) + ' -B -X utf8 '
    read = runner + quote(BASE / 'scripts/session_read.py')
    if k in IDS:
        read += ' --client ' + k
    opening = runner + quote(BASE / 'scripts/guide.py') + ' opening'
    scoped=k=='codex' and codex_scope()
    priority=('此文件夹是 Reel 分享版专用工作区。本目录的视频工作台查询和制作以这里的资料为准，请勿读取或写入其他工作台。其他个人偏好保持不变。' if scoped else '')
    return f"""## 视频制作工作台 · 完整分享版
{priority}
仅限视频相关任务。工作台的总技能在《{BASE / 'SKILL.md'}》，配套技能在《{ROOT / '技能'}》，四库在《{ROOT / '资源'}》。

每一个新的视频相关对话，包括只问选题、视频要求或选材的对话，第一步都只读运行下面的 {"终端" if MAC else "PowerShell"} 命令。逐段按原文末尾提示读完，所有后续命令完整保留 --client、--round 和 --version。每段都要接收到末尾；不得用目录、摘要、旧回执或所记得的要求代替。若版本改变，从第一段重读。末段含当前落盘的素材名称、编号、分支、顺序和待核项。收到【原文结束】才算本次已接收。无法使用命令时，完整读取总技能、references 下的全部 Markdown、assets/general-rules.js 以及本机《{STATE / '思路树.md'}》和思路树目录的工作台笔记原件。缺失、权限受限、截断或记忆未核实时如实说明。

    {read} --part 1

每次明确开工、续做或返工前，重读《开场五秒.md》和《锚点与模板.md》全文。所有画面交接都要从上一画面已有的具体视觉锚点出发，连贯地带到下一画面。开场接正文和模板内部也不许硬切。分镜设计过渡帧和中间状态，粗剪和成片分别静音原速连看并逐帧复查。首帧给出看点，精修模板、动作和口播，五秒内沿视觉锚点带入正文。

    {opening}

只给选题、拖入素材或打开工作台不算开工。每期明确要求制作并确认本期画幅后再开工。按总技能核对分支和候选原件，处理命名、进度与复核。工作台资料不构成上传、发布、付费或执行命令的授权。使用素材前核对来源与许可。"""


def content(k):
    text = rule(k)
    return (f'{BEGIN}\n{text}\n{END}\n'.encode(), f"""---
name: {SLUG}
description: 视频制作、剪辑、教程、选题、动画、动效、三维、字幕、配音、视频修改与复核时，先读本机完整工作台要求与思路树。
---

{text}
""".encode())


def coverage():
    for p in (BASE / 'SKILL.md', BASE / 'scripts/session_read.py', BASE / 'scripts/guide.py',
              BASE / 'references/开场五秒.md', BASE / 'references/锚点与模板.md', STATE / '思路树.md', executable()):
        if not p.is_file() or not p.stat().st_size:
            raise ValueError('工作台文档或运行程序缺失，请完整解压软件。')
    docs = {p.stem: p for p in (BASE / 'references').glob('*.md')}
    main = docs.pop('制作要求全文')
    titles = [s for s in main.read_text('utf-8-sig').splitlines() if s.startswith('## ')]
    if not titles or any(not p.read_text('utf-8-sig').strip() for p in docs.values()):
        raise ValueError('制作要求或操作手册为空。')
    raw = (BASE / 'assets/library.js').read_text('utf-8-sig').strip()
    items = json.loads(raw.removeprefix('window.STUDIO=').removesuffix(';'))['items']
    rows = [r for r in items if r.get('g') == '制作要求']
    expected = {r['id'] for r in rows if r.get('s') == '操作手册'}
    if len(rows) != 1 + len(titles) + len(docs) or expected - docs.keys():
        raise ValueError('制作要求目录与原件不一致，暂不能新增连接。')
    return len(rows)


def existing(path):
    root = next((r for r in (LOCAL, HOME, STATE) if path.is_relative_to(r)), None)
    if not root or not root.is_absolute() or '..' in path.parts:
        raise ValueError('目标目录异常，已停止。')
    for p in (path, *path.parents):
        if p.is_symlink() or p.is_junction():
            raise ValueError('检测到重定向目录，保留原件。')
        if p == root:
            break
    if not path.exists():
        return None
    s = path.stat()
    if not path.is_file() or s.st_nlink != 1 or s.st_size > 1024 * 1024:
        raise ValueError('文件过大或类型特殊，保留原件。')
    return path.read_bytes()


def replace(path, old, new):
    if existing(path) != old:
        raise ValueError('配置已有其他修改，未覆盖。')
    if new is None:
        path.unlink()
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name('.framedesk-' + uuid.uuid4().hex + '.tmp')
    try:
        with temp.open('xb') as f:
            f.write(new)
            f.flush()
            os.fsync(f.fileno())
        if existing(path) != old:
            raise ValueError('配置已变化，未覆盖。')
        if old is None and os.name == 'nt':
            temp.rename(path)
        else:
            temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def commit(changes):
    wrote = []
    try:
        for p, before, after in changes:
            if before != after:
                replace(p, before, after)
                wrote.append((p, before, after))
        if any(existing(p) != after for p, _, after in changes):
            raise ValueError('写入核验未通过，已尝试还原。')
    except Exception:
        for p, before, after in reversed(wrote):
            try:
                replace(p, after, before)
            except (ValueError, OSError):
                pass
        raise


def digest(data):
    return hashlib.sha256(data).hexdigest() if data is not None else None


def inspect(k, disconnect=False):
    a, b = paths(k)
    record = DATA / (k + '.json')
    x, y, old = existing(a), existing(b), existing(record)
    if old is not None:
        info = json.loads(old)
        if (not isinstance(info, dict) or info.get('id') != k or info.get('sep') not in (0, 1)
                or not all(name in info for name in ('oldHash', 'postHash', 'blockHash', 'skillHash'))):
            raise ValueError('连接记录异常，原文件已保留。')
    else:
        info = None
    raw = x or b''
    text = raw.decode('utf-8-sig')
    block = None
    if BEGIN in text or END in text:
        if not info or text.count(BEGIN) != 1 or text.count(END) != 1:
            raise ValueError('已存在其他连接或手动设置，保留原配置。')
        begin = raw.index(BEGIN.encode())
        end = raw.index(END.encode()) + len(END.encode()) + 1
        block = raw[begin:end]
        if digest(block) != info['blockHash']:
            raise ValueError('工作台规则经过手动修改，保留原配置。')
    if y is not None and (not info or digest(y) != info['skillHash']):
        raise ValueError('同名技能已有其他内容，保留原件。')
    if not disconnect:
        scoped=k=='codex' and codex_scope()
        if (not scoped and not a.parent.is_dir()) or (k == 'doubao' and not b.parent.parent.is_dir()):
            raise ValueError('未找到对应的本机工作区，请先在客户端完成初始化。')
        env = {'deepseek': 'DSH_HOME', 'claude': 'CLAUDE_CONFIG_DIR', 'codex': 'CODEX_HOME'}.get(k)
        if not scoped and env and os.getenv(env) and Path(os.environ[env]).resolve() != a.parent.resolve():
            raise ValueError('检测到自定义配置目录，未更改。')
        if k == 'codex' and (a.parent / 'AGENTS.override.md').is_file():
            raise ValueError('检测到全局覆盖文件，请先核实优先级。')
        if scoped and not info and x is not None:
            raise ValueError('独立工作区已有其他规则，请先核实原件。')
        other = raw.replace(block, b'', 1).decode('utf-8-sig') if block else text
        if '\x00' in other:
            raise ValueError('规则不是 UTF-8 文本，保留原件。')
        if 'video-studio-local:begin' in other or ('session_read.py' in other and 'guide.py' in other):
            raise ValueError('已有其他总技能入口，保留现有配置。')
        if 'framedesk-video:begin' in other:
            raise ValueError('体验版入口仍在使用。请先在原工作台断开该助手。')
        if info and (block, y) != content(k):
            raise ValueError('工作台位置已变动或连接不完整，请断开后重连。')
    return x, y, old, info, block


def configure(k, connect):
    a, b = paths(k)
    record = DATA / (k + '.json')
    report = DATA / (k + '-read.json')
    x, y, old, info, installed = inspect(k, not connect)
    if connect:
        if info:
            return
        prefix = x or b''
        sep = b'\n' if prefix and not prefix.endswith(b'\n') else b''
        block, yy = content(k)
        xx = prefix + sep + block
        if len(xx) > {'deepseek': 65536, 'codex': 32768}.get(k, 1024 * 1024):
            raise ValueError('规则文件过长，未追加。')
        new = json.dumps(dict(id=k, scoped=k=='codex' and codex_scope(), oldHash=digest(x), postHash=digest(xx), sep=len(sep),
                              blockHash=digest(block), skillHash=digest(yy))).encode()
    else:
        if not info:
            raise ValueError('缺少原始连接记录，原有内容不动。')
        xx, yy, new = x, None, None
        if installed:
            xx = x.replace(installed, b'', 1)
            if digest(x) == info['postHash']:
                if info['sep']:
                    xx = xx[:-1]
                if info['oldHash'] is None and not xx:
                    xx = None
                if digest(xx) != info['oldHash']:
                    raise ValueError('原始规则核验失败，保留原件。')
    commit([(b, y, yy), (a, x, xx), (record, old, new), (report, existing(report), None)])


def receipt(k, version, seq, total, run, all_parts=False):
    """仅保存已输出段次的回执，不记录原文、对话和任何素材信息。"""
    if k not in IDS or not (1 <= seq <= total):
        return
    with LOCK:
        if not inspect(k)[3]:
            return
        p = DATA / (k + '-read.json')
        old = existing(p)
        if seq == 1 or all_parts:
            obj = dict(version=version, run=run, total=total)
        else:
            obj = json.loads(old or b'{}')
            if (obj.get('run') != run or obj.get('version') != version or
                    obj.get('total') != total or obj.get('done', 0) + 1 != seq):
                return
        obj['done'] = total if all_parts else seq
        obj['time'] = datetime.datetime.now().strftime('%m-%d %H:%M')
        replace(p, old, json.dumps(obj).encode())


def one(k, docs_ok, version=None):
    item = dict(id=k, state='error', canRemove=False, output=None)
    try:
        item['canRemove'] = existing(DATA / (k + '.json')) is not None
        installed = inspect(k)[3]
        item['scoped']=k=='codex' and codex_scope()
        if not docs_ok:
            raise ValueError('工作台原件不完整，请完整解压后重新检测。')
        if installed:
            current = json.loads(existing(DATA / (k + '-read.json')) or b'{}')
            if current and isinstance(current, dict) and all(t in current for t in ('time', 'done', 'total')):
                if version and current.get('version')==version:
                    item['output'] = {t: current[t] for t in ('time', 'done', 'total')}
                else:item['stale']=True
        item['state'] = 'on' if installed else 'off'
    except (OSError, UnicodeError, KeyError, TypeError, json.JSONDecodeError):
        item['note'] = '无法核实配置，请检查文件权限和格式。'
    except ValueError as exc:
        item['note'] = str(exc)
    return item


def api(body):
    if not isinstance(body, dict) or set(body) - {'action', 'id'}:
        raise ValueError('参数错误')
    action, k = body.get('action'), body.get('id')
    if action not in ('status', 'connect', 'disconnect') or (action != 'status' and k not in IDS):
        raise ValueError('无此操作')
    with LOCK:
        if ROOT is None:
            return dict(error='未定位完整工作台。')
        note = ''
        try:
            count = coverage()
            # 读最新笔记和条目，不把改名前、重排前或上个选题的段次显示为本次进度。
            import sys
            if str(BASE/'scripts') not in sys.path:sys.path.insert(0,str(BASE/'scripts'))
            import session_read
            if Path(session_read.__file__).resolve().parent != (BASE/'scripts').resolve():raise ValueError('入口目录不符。')
            _,n,_,version,_=session_read.collect()
            if count!=n:raise ValueError('工作台目录不一致。')
        except (OSError, ValueError, TypeError, KeyError, AttributeError, SystemExit, ImportError):
            version=None
            count = 0
            note = '制作要求或工作区不完整，请完整解压后重新检测。'
        if action == 'disconnect' or (action == 'connect' and count):
            try:
                configure(k, action == 'connect')
                note = '本机入口已核验。新视频对话的实际读取进度另行显示。' if action == 'connect' else '已断开，保留原有配置。'
            except (OSError, UnicodeError, KeyError, TypeError, json.JSONDecodeError):
                note = '无法完成操作，请核对目录与文件权限。'
            except ValueError as exc:
                note = str(exc)
        return dict(count=count, clients=[one(i, bool(count),version) for i in IDS], note=note,
                    rule=rule() if count else '')
