# 本地渲染及验收

本包自带合成代码、动效图标、字体、声音、示例数据和画面。按照口播做分镜、校准字幕、获取实操素材由调用它的助手负责。合成器只读计划中指定的本地媒体，不登录、不发送、不下载素材，不需要原工程。

## 先试运行

进入本 SKILL.md 所在目录。以下命令用 node 表示本机的 Node.js 18 或更高版本。首次可在终端用 `command -v node` 或 PowerShell 的 `Get-Command node` 定位。也可以检查本机已有的 Codex 运行时，常见位置为 `~/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node` 或 `~/.local/share/ui-motion-explainer-runtime/bin/node`。找不到则说明缺失项，按宿主权限使用可信来源补装。

```sh
node scripts/render.cjs doctor
node scripts/render.cjs demo "/项目/示例试片.mp4"
```

运行前将第二行输出路径改成用户允许写入的项目目录下的新文件。示例为 14.4 秒、1280×720、25 fps，只有画面、字幕和按钮等音效。可先用 `--width 768` 快速试片。不要在安装目录内做项目。无需联网即可运行已配置好的环境。

### 如果 doctor 报缺依赖

- 需要 Node.js、与操作系统和 CPU 架构相符的 `@napi-rs/canvas`、含 libx264、AAC 和常用音频滤镜的 FFmpeg 及 ffprobe。测试组合为 Node.js 24.22.3、canvas 0.1.100 和 FFmpeg 4.4。doctor 检查可执行文件、字体和素材，实际编码能力以 demo 为准。
- 优先复用本机依赖。doctor 会显示 FFmpeg 和 ffprobe 的实际位置。渲染和 Python 验收脚本可从 PATH、用户目录下的 .local/share/ui-motion-explainer-runtime/bin 和 .fangmu-motion/bin 等位置查找。也可分别用环境变量 FFMPEG、FFPROBE 指向本机可执行文件的绝对路径。Windows 路径含 .exe。Node 模块会从本包脚本目录、用户目录下 .fangmu-motion、Codex 自带 Node 环境查找。自定义 FM_RUNTIME 为包含 node_modules 的目录。
- 若缺画布模块且已允许从 npm 安装，在工作目录运行下方命令，macOS 与 PowerShell 均可用。安装器本身不下载这些软件。装完再跑 doctor 和 demo。

```sh
npm install --prefix "$HOME/.fangmu-motion" --no-audit --no-fund @napi-rs/canvas@0.1.100
```

### 字体

自带江城圆体及 [OFL 许可](../assets/fonts/OFL-JiangCheng.txt)。macOS 如有 Python 3、fontTools 及相应本机字体，可在内存中匹配兰亭黑、苹方、Avenir Next。FM_PYTHON 可指定 Python。FM_PORTABLE=1 跳过此项。也可用 FM_FONT_LT、FM_FONT_PFS、FM_FONT_AVH、FM_FONT_AVB 指向获准使用的本地字体文件，依次为中文标题、正文、重数字和粗数字。换机器后字宽、粗细和换行可能略有差别。先看中文、数字、少见字、币种和英文商标，缺字时换有覆盖的字体。不要转发系统字体。

## 出本期片子

在用户工作目录新建项目，按 [镜头参数](plan.md) 创建 UTF-8 的 plan.json。相对素材路径以计划所在目录为准。给脚本传的计划与输出路径以终端当前目录为准。建议用带引号的绝对路径。将下面路径替换为真实路径，Windows 可用盘符。试帧目录和输出文件均须不存在。

```sh
node scripts/render.cjs proof "/项目/plan.json" "/项目/试帧01" 0 0.24 0.8 1.68 2.2 3.1 --width 960
node scripts/render.cjs render "/项目/plan.json" "/项目/带声预览01.mp4" --seconds 12 --width 960
node scripts/render.cjs render "/项目/plan.json" "/项目/精修01.mp4"
```

- 先把计划检查一遍。不要引用旧示例数据，尤其要同时替换 images、frames、file、result、captions 和品牌。秒点来自本期音轨。需要试帧的时刻都要小于片长。按所选关键段增补试帧，含动作前后和收尾。
- 渲染使用第一个有效视频流与第一路音轨，独立 audio 优先。多音轨、内嵌字幕、旋转、隔行、非方形像素和音画错位先检查，按需求做保留原件的中间文件。实录 clip 仅提供画面。需要保留现场音时另混入旁白并复核同步。
- 最终渲染默认沿用 source 的显示尺寸与帧时间。宽高需为 128 到 8192 的偶数。没有 source 时按计划生成画面。内置输出为 SDR BT.709、H.264、yuv420p、双声道 48 kHz AAC。HDR 或其他色彩交付需另外配置适配的合成流程。只做预览才用 --seconds 和 --width。
- 音画长度不符、镜头重叠、图片缺失、实录不足时按报错修正原计划，不要盲目循环、不透明地截短原声或覆盖已有作品。长录屏优先用 screen，连续图片只处理短动画。出错可设 FM_DEBUG=1 获取本地调用栈。

## 验收

合成器导出前会读回成片，核验音轨、尺寸、帧数和显示时间。另用 FFmpeg 做全片解码，确保没有损坏。带原声的口播可用随包 Python 3 脚本检查原片与成片的帧率、时长、峰值和响度。需能查到 FFmpeg、ffprobe，并具备 ebur128 滤镜。终端若无法直接运行下面第一行的 ffmpeg，用 doctor 显示的完整路径替换它。Windows 可用 py -3 代替 python3。

```sh
ffmpeg -v error -xerror -i "/项目/精修01.mp4" -f null -
python3 scripts/qc.py "/项目/原景.mp4" "/项目/精修01.mp4"
```

有意剪过停顿时，与保序底片比较。只给配音或静音样片时改查实际音轨与计划，跳过双视频对照。原速带声复看开头、按钮、输入、状态变化、每次换镜和片尾。区分完整观看、段落抽查和自动检测。不能试听时如实标明。
