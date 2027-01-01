# 安装、校验与开发

Windows 请下载 [Install-Reel.exe](https://github.com/WSJ694/Reel/releases/download/v2.1.7/Install-Reel.exe)。安装器内嵌[固定分段清单](../distribution/Reel-2.1.4-Full.json)，不需要 Git、GitHub 登录或另装 Python。两端暂未签商业证书，请从本仓库下载并先核验文件。

Mac 请下载 [Reel-macOS.zip](https://github.com/WSJ694/Reel/releases/download/v2.1.7/Reel-macOS.zip)，要求 macOS 13.5 或以上，内含 Apple 芯片和 Intel 的 Python 与 Node.js 运行库。解压后将 Reel.app 放入「应用程序」，在访达打开。Mac 是未经 Apple 公证、尚未在实机验收的预览版。[初次使用说明](guide.md)列出了限制。

两端安装器都内含本版[程序与规则更新](../distribution/Reel-2.1.7-update.zip)。大文件复用已有的 57 个固定四库分段。分段名中的 `2.1.4` 是基础数据版本。本次安装会应用 2.1.7 程序、入口、转场手册与检查，Mac 跳过 Windows 运行库。Windows 校验 43,566 个文件，Mac 校验 43,521 个文件，均另附一份校验清单。三种转场方法为文字说明，安装无需私人参考原片。

在 Mac 终端进入下载目录，核对压缩包的 SHA-256。

```sh
shasum -a 256 Reel-macOS.zip
```

Windows 在 PowerShell 中进入下载目录。将下列输出与[发布页校验表](https://github.com/WSJ694/Reel/releases/download/v2.1.7/SHA256SUMS.txt)中同名文件一行比较。

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath '.\Install-Reel.exe'
```

安装器先按 SHA-256 检查各段，再将它们按顺序作为一个 ZIP64 文件读取，复核整包摘要和解压长度。安装成功后会清理本次下载缓存，已有的 Reel 文件夹会被保留。

| 四库基础包（应用更新前） | 发布值 |
| --- | --- |
| 字节数 | 5,707,925,762 |
| 装入内容 | 40,488 个原始文件，解压后共 6,001,467,723 字节 |
| SHA-256 | `0ad32fefd3a17f7133f8cff682017047f9e11fa7ec90d182f2e5f077dfc5a5e8` |

## 离线安装与命令行

从[基础资源发行页](https://github.com/WSJ694/Reel/releases/tag/v2.1.4-full)只取原名为 `.001` 至 `.057` 的全部 57 个分段。配套使用[本版 Windows 安装器](https://github.com/WSJ694/Reel/releases/download/v2.1.7/Install-Reel.exe)或[本版 Mac 压缩包](https://github.com/WSJ694/Reel/releases/download/v2.1.7/Reel-macOS.zip)。校验值见[本版校验表](https://github.com/WSJ694/Reel/releases/download/v2.1.7/SHA256SUMS.txt)。

- Mac 把所有分段放入 `~/Downloads/ReelFiles`，再打开 `Reel.app`。不需要事先拼接。
- Windows 将本版安装器与这些分段放在同一目录，双击安装器，或使用下列命令只安装四库。

```powershell
& '.\Install-Reel.exe' --offline 'D:\Downloads\ReelFiles' 'D:\Apps' | Out-Host
```

联网自动安装也可以使用 `--install-only "D:\Apps"`。退出码 0 表示成功。无界面模式不自动联网安装方木依赖，不打开客户端。安装器生成的 `Fangmu.cmd` 和 `程序\fangmu.py` 是独立辅助文件，四库原包保持不变。

方木第一次环境检查会按需获取 [FFmpeg Windows 构建](https://github.com/GyanD/codexffmpeg/releases/tag/9.1) 与 [Canvas](https://github.com/Brooooooklyn/canvas) 的两个 npm 包，大小和 SHA-256 都在 [fangmu.py](../installer/fangmu.py) 中锁定。要在断网电脑准备，按脚本中的原文件名把三个未解压的包放入 `Reel\程序\.fangmu-cache` 后双击 `Fangmu.cmd`。成功后会清理这三个缓存包。后续使用示例见 [方木说明](../app/技能/fangmu-motion/references/run.md)，将示例中的 `node scripts/render.cjs` 换成安装目录里的 `Fangmu.cmd` 即可使用便携依赖。

## 从源码构建

### Mac

用 Python 3.13 构建。脚本按照[固定依赖清单](../macos/runtimes.json)核对两个处理器架构的解释器和 PyObjC 组件，生成 `dist/Reel-macOS.zip`。不需要将 Mac 的个人文件打入软件。构建不包含 Apple 签名或公证步骤。

```sh
python3 -B macos/build.py
```

在 Mac 本机打开应用，等待安装结束后，可执行以下验收。请核对窗口居中、缩放、选择文件夹、导入、取用、关闭和重新打开后的思路树。检查不发模型请求，不制作视频。

```sh
py="$HOME/Library/Application Support/Reel/Runtime/3.13.18-215-$(uname -m)/python/bin/python3.13"
root="$HOME/Library/Application Support/Reel/Versions/2.1.7"
"$py" -B tests/verify.py "$root"
"$py" -B tests/smoke.py "$root"
"$py" -I -B "$root/技能/make-vertical-tutorial/scripts/test_continuity.py"
```

### Windows

仓库里的 `app/技能` 保存总技能、制作要求、方木和全部配套目录。四库媒体、第三方运行库和原工程通过发行附件分发。Windows x64、.NET Framework 4.8 下可双击根目录的 `安装完整版.cmd` 来编译并启动下载器。只想编译时使用下列任一命令。

```powershell
& '.\安装完整版.cmd' --build-only
python -B -X utf8 build.py
```

输出在 `dist\Install-Reel.exe`。重新编译会更改可执行文件的构建信息，官方安装器校验值仅适用于发布的原文件。

重新生成更新包时，在 Windows 使用 `python installer/pack_update.py 根目录`。根目录需指向原始 2.1.4 安装目录或原始四库 ZIP。需要 npm。安装脚本按锁文件执行 `npm ci --ignore-scripts`，仅收集剪辑运行依赖，排除示例视频。Mac 另校验对应架构的 Node.js 可执行文件。工作台源文件由[更新清单](../distribution/update-files.txt)限定。重新编译启动器后文件摘要会改变，应同步更新两端校验值并重新测试。正式发布包的校验值仅适用于相应发布文件。

### 修改桌面端

在 Windows 上用 Python 3.11 或更高版本执行。先安装干净的四库版，随后在仓库根目录运行以下命令。开发目录应不存在，建议选短路径，并另外留出 7 GB 空间。

```powershell
python -B -X utf8 build_app.py "D:\Apps\Reel" "D:\ReelDev"
```

构建脚本检查发行清单，按清单复制原始资源和运行库，用仓库中的对应文件替换后编译 `desktop` 目录的 C# 代码。新增文件需自己加入开发目录。脚本不扫描或复制用户工作区。开发目录再次运行发行校验会报告变更，这是预期行为。正式版本和开发版正常启动时都指向本机 Complete 工作区，调试时建议使用独立测试账号或下面的隔离测试。

### 验收

在仓库根目录运行。校验脚本只读正式发行包。测试脚本在临时文件夹中创建数据，用随包的 Python 调用工作台后端，检查五个本地入口、制作要求、取用、导入、顺序保存和不匹配分支拦截。不会请求模型或渲染视频。

```powershell
python -B -X utf8 tests/verify.py "D:\Apps\Reel"
python -B -X utf8 tests/smoke.py "D:\Apps\Reel"
python -B -X utf8 tests/smoke.py "D:\Apps\Reel" --all
python -B -X utf8 tests/editor.py "D:\Apps\Reel"
```

`--all` 会逐一取用 1,141 个条目，临时目录建议另留 2 GB。通过表示能获取实际文件及来源记录。商业使用、每个工程的渲染和第三方模型读取结果还需要单独核实。
