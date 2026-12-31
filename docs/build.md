# 在 Windows x64 构建和检查

## 直接运行

只想使用软件时，从 [Releases](https://github.com/WSJ694/Reel/releases/latest) 下载 Windows x64 压缩包并完整解压。已发布的程序未做代码签名。可在下载目录运行以下命令，把结果与发行页的 `SHA256SUMS.txt` 比较。

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath .\Reel-2.1.4-Windows-x64.zip
```

## 构建

准备 Windows 10 或 11、.NET Framework 4.8（含 Framework64 下的 csc.exe）、Python 3.11 或更新版本。运行软件需要 Microsoft Edge WebView2。仓库根目录下执行以下命令。

```powershell
python -B -X utf8 .\build.py
Expand-Archive -LiteralPath .\dist\Reel-2.1.4-Windows-x64.zip -DestinationPath .\dist\check
python -B -X utf8 .\tests\smoke.py .\dist\check\Reel
```

第一次构建从 Python 和 NuGet 获取两个固定依赖包。脚本按 SHA-256 校验后放入 `.cache`。也可以把已核实的 `python-3.13.17-embed-amd64.zip` 和 `wv2.zip` 放到单独目录，再使用 `python build.py --cache 目录` 离线构建。输出放到 `dist`。重新解压时请选择新的测试目录。

## 代码入口

| 路径 | 用途 |
| --- | --- |
| `desktop/Launch.cs` | 单实例、入口和独立工作区 |
| `desktop/Desk.cs` 和 `desktop/Commands.cs` | WebView2 容器、窗口尺寸、文件对话框和消息传递 |
| `app/程序/worker.py` | 本地索引、导入、取用和写入 |
| `app/程序/full_link.py` | 助手入口状态、配置和撤销 |
| `app/技能/make-vertical-tutorial/assets` | 工作台界面。`branches.js` 管侧栏，`film.js` 管转盘与胶片，`pins.js` 管选材 |
| `app/技能/make-vertical-tutorial/scripts` | 读取要求、思路树和长期记忆 |
| `app/资源` | 与卡片编号对应的 SVG、封面和使用提示 |

## 验证

自动检查会在临时用户目录里读取要求、取出 34 个副本、导入图片并验证分支顺序、版本冲突和禁止投放。只检查本地连接入口，不调用任何模型。

另请在真实窗口执行[教程](guide.md)中的拖放。收起思路树，从右侧拖入左栏，松手后位置、分支和数量应一致。在小窗里收起再展开，检查边签没有覆盖卡片。快速横拖胶片后反向，检查悬停预览能恢复。退出、重开、再检查「本人指定」。

