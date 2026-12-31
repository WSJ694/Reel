# 安装、校验与开发

日常使用请选择 [Install-Reel.exe](https://github.com/WSJ694/Reel/releases/download/v2.1.4-windows/Install-Reel.exe)。安装器内嵌[固定分段清单](../distribution/Reel-2.1.4-Full.json)，不需要 Git、GitHub 登录或另装 Python。程序暂未签商业证书，请从本仓库下载并先核验文件。

在 PowerShell 中进入下载目录。将下列输出与[发布页校验表](https://github.com/WSJ694/Reel/releases/download/v2.1.4-full/SHA256SUMS.txt)中同名文件一行比较。

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath '.\Install-Reel.exe'
```

安装器先按 SHA-256 检查各段，再将它们按顺序作为一个 ZIP64 文件读取，复核整包摘要和解压长度。安装成功后会清理本次下载缓存，已有的 Reel 文件夹会被保留。

| 四库原包 | 发布值 |
| --- | --- |
| 字节数 | 5,707,925,762 |
| 装入内容 | 40,488 个原始文件，解压后共 6,001,467,723 字节 |
| SHA-256 | `0ad32fefd3a17f7133f8cff682017047f9e11fa7ec90d182f2e5f077dfc5a5e8` |

## 离线安装与命令行

要给另一台电脑离线安装，从[发行页](https://github.com/WSJ694/Reel/releases/tag/v2.1.4-full)把 `Install-Reel.exe`、`.001` 至 `.057` 共 57 段放进同一个文件夹，保留完整文件名。双击安装器，它会识别全套分段。也可以用以下命令只安装四库，暂不打开软件。离线文件不会被删除。

```powershell
& '.\Install-Reel.exe' --offline 'D:\Downloads\ReelFiles' 'D:\Apps' | Out-Host
```

联网自动安装也可以使用 `--install-only "D:\Apps"`。退出码 0 表示成功。无界面模式不自动联网安装方木依赖，不打开客户端。安装器生成的 `Fangmu.cmd` 和 `程序\fangmu.py` 是独立辅助文件，四库原包保持不变。

方木第一次环境检查会按需获取 [FFmpeg Windows 构建](https://github.com/GyanD/codexffmpeg/releases/tag/9.1) 与 [Canvas](https://github.com/Brooooooklyn/canvas) 的两个 npm 包，大小和 SHA-256 都在 [fangmu.py](../installer/fangmu.py) 中锁定。要在断网电脑准备，按脚本中的原文件名把三个未解压的包放入 `Reel\程序\.fangmu-cache` 后双击 `Fangmu.cmd`。成功后会清理这三个缓存包。后续使用示例见 [方木说明](../app/技能/fangmu-motion/references/run.md)，将示例中的 `node scripts/render.cjs` 换成安装目录里的 `Fangmu.cmd` 即可使用便携依赖。

## 从源码构建

仓库里的 `app/技能` 保存总技能、制作要求、方木和全部配套目录。四库媒体、第三方运行库和原工程通过发行附件分发。Windows x64、.NET Framework 4.8 下可双击根目录的 `安装完整版.cmd` 来编译并启动下载器。只想编译时使用下列任一命令。

```powershell
& '.\安装完整版.cmd' --build-only
python -B -X utf8 build.py
```

输出在 `dist\Install-Reel.exe`。重新编译会更改可执行文件的构建信息，官方安装器校验值仅适用于发布的原文件。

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
```

`--all` 会逐一取用 1,141 个条目，临时目录建议另留 2 GB。通过表示能获取实际文件及来源记录。商业使用、每个工程的渲染和第三方模型读取结果还需要单独核实。
