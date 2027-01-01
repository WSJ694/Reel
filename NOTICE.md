# 来源与依赖

Reel 是独立的 Windows 和 macOS 桌面项目。程序中提到的助手和产品名称用于说明兼容入口。平台名称、商标及使用条款归相应权利人。

- [OpenFilm 0.6.4](https://github.com/openfilm/openfilm) 提供本地时间线编辑器。Reel 独立维护入口、宿主界面与手动编辑保护。保留 [MIT 许可](app/程序/声明/OpenFilm-LICENSE)、[第三方说明](app/程序/声明/OpenFilm-THIRD_PARTY_NOTICES.md)与[名称使用说明](app/程序/声明/OpenFilm-TRADEMARK.md)。
- macOS 包含 [Node.js 24.21.0](https://nodejs.org/dist/v24.21.0/) 的两种架构与对应许可。剪辑依赖版本和摘要见[锁文件](app/程序/剪辑台/package-lock.json)。
- [jsMind](app/程序/声明/jsmind-0.9.1.txt) 提供思路树布局。
- [Three.js](app/程序/声明/three-0.160.1.txt) 用于中央片盘的三维显示。
- 胶片轮播参考 [Codrops 3D Carousel](app/程序/声明/codrops-3dcarousel.txt)，已改为本地拖放和父层旋转。
- Windows 程序通过 [Microsoft WebView2](app/程序/声明/WebView2-LICENSE.txt) 载入本地页面。另见 [WebView2 第三方声明](app/程序/声明/WebView2-NOTICE.txt)。
- 发行包使用 [Python 嵌入式运行环境](app/程序/声明/Python-LICENSE.txt)。原始运行库的声明随包保留。

- macOS 版本使用 [Python Build Standalone](https://github.com/astral-sh/python-build-standalone) 的两种 macOS 发行包和 [PyObjC](https://github.com/ronaldoussoren/pyobjc) 的 Cocoa 与 WebKit 桥接组件。版本及摘要见[依赖清单](macos/runtimes.json)，[核心许可](macos/LICENSE-pyobjc-core.txt)、框架许可和运行包内的说明随附。
- 转场示例只描述动作和检查方法，未随附示例原片。

## 四库与配套技能

发布包保留各条目的来源信息、配套目录、工程声明和本地实现说明。素材、字体、音画、品牌、代码和第三方工程各有自己的条款。Reel 的提供不代表另行授予第三方作品的商用或再分发权限。连接图标由 Reel 绘制，产品名称仅用于说明对应的客户端，Reel 与各厂商无官方合作或背书关系。请查看 [资源与工具声明](app/程序/声明/资源与工具.txt)、[应用图标说明](app/程序/声明/应用图标.txt) 和各目录内的许可。

- Node.js 的声明在安装包的 `程序/node/LICENSE`。Remotion、React 及其扩展在相应工程依赖目录下保存各自声明。
- 若启用方木依赖准备，辅助程序会直接从 [Gyan 的 Windows FFmpeg 构建](https://github.com/GyanD/codexffmpeg/releases/tag/9.1) 和 [Canvas 的 npm 发行包](https://www.npmjs.com/package/@napi-rs/canvas) 获取对应文件。校验值、地址及版本见[辅助程序](installer/fangmu.py)。FFmpeg 声明和 Canvas 声明随运行库落在安装目录。其他软件、第三方账号和服务额度需使用者自行配置。
- 47 份参考拆解和 8 份课程笔记用于学习。未附带私人录音、参考原片、人物原图与历史项目。部分外部技能的带音乐演示媒体未随附。
