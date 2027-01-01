<div align="center">
  <img src="docs/mark.png" width="72" height="72" alt="Reel 应用图标">
  <h1>Reel</h1>
  <p><strong>给视频创作者的本地工作台</strong></p>
  <p>把模板拖进思路树，在时间线上看助手剪到哪了。你动过的片段，下一轮接着用。</p>
  <p>
    <a href="https://github.com/WSJ694/Reel/releases/download/v2.1.7/Install-Reel.exe"><img src="docs/download.svg" width="298" height="60" alt="下载 Windows x64 完整版"/></a>
    &nbsp;
    <a href="https://github.com/WSJ694/Reel/releases/download/v2.1.7/Reel-macOS.zip"><img src="docs/download-mac.svg" width="298" height="60" alt="下载 Mac 预览版，支持 Apple 芯片和 Intel"/></a>
  </p>
  <p><a href="https://github.com/WSJ694/Reel/releases/download/v2.1.7/Install-Reel.exe">Windows 10 / 11 · x64</a>　 |　<a href="https://github.com/WSJ694/Reel/releases/download/v2.1.7/Reel-macOS.zip">macOS 13.5+ · Apple 芯片与 Intel · 预览版</a></p>
  <p>两端共用 1,083 项素材与 52 项制作要求。首次安装另下载约 5.71 GB 素材，请预留 14 GB。</p>
  <p><a href="docs/guide.md">图文教程</a>　 · 　<a href="docs/catalog.md">素材与技能</a>　 · 　<a href="https://github.com/WSJ694/Reel/releases/tag/v2.1.7">更新说明</a>　 · 　<a href="https://github.com/WSJ694/Reel/issues">反馈问题</a></p>
</div>

![Reel 的制作思路树与可拖动胶片带](docs/workbench.png)

## 第一次打开

1. **选择系统。** Windows 运行 `Install-Reel.exe`，选空目录后点「下载并打开」。Mac 解压 `Reel-macOS.zip`，将 `Reel.app` 放进「应用程序」后打开。Mac 版尚未在苹果电脑实机验证或完成 Apple 公证，请先看[安装说明](docs/guide.md)。
2. **选镜头。** 在「灵感库」搜索「字幕下小图标」。悬停看动作，拖到亮起的「模板改造」。想改图标和出现时机，点「取用副本」。
3. **交给助手。** 等到「已存本地」，点「连接助手」。在支持本地文件的客户端开新对话，让它核对这期选材。也可以先不选素材，由 AI 选择。

[跟着截图试一次 →](docs/guide.md)　　[离线安装与文件校验 →](docs/build.md)

## 直接进剪辑台

点击顶栏 **剪辑台**。已关联本期时直接看到对应轨道，还没有本期时进入独立保存的自由剪辑区。只想找其他工程，再点「工程列表 → 从文件夹载入」。

![使用 Reel 自有图标测试手调分割、移动和后续接剪](docs/editor.png)

图中第一段已手动缩短并分成两段，第二条轨道也换过位置。使用 Reel 写入工具的助手会先读当前时间线，保留手改，再往后添加内容。你可以随时点「暂停 AI 写入」。[查看操作与冲突处理 →](docs/guide.md#editor)

## 每一次换画面，先找到观众正在看的东西

唱片翻到最窄的一瞬间，图标沿原来的轴心展开。手机从全景推到特写时，上边框始终给视线指路。新版要求开场、正文、模板内部和片尾全部禁用硬切。分镜写清中间一帧发生了什么，粗剪和成片各自静音原速连看，再逐帧复查。[查看三种方法与验收举例 →](docs/transitions.md)

## 四库完整版

| 在工作台里找 | 内容 |
| :--- | :--- |
| [灵感库](docs/catalog-1.md) | **363** 项模板、配方和动效组件 |
| [效果与转场](docs/catalog-2.md) | **328** 项效果与转场，附可取用参数或实现 |
| [MotionFace](docs/catalog-3.md) | **110** 项案例，含 47 项整理工程和 63 项独立实现 |
| [E 盘源码库](docs/catalog-4.md) | **282** 项，含 273 个来源压缩包和 9 个独立实现，任意本地盘均可安装 |

**制作要求**　[33 段主文](app/技能/make-vertical-tutorial/references/制作要求全文.md)与 [19 份手册](docs/catalog.md#制作要求)涵盖开场五秒、视觉锚点、模板、三维、口播和交付复核。

**配套技能**　[方木实操动效](app/技能/fangmu-motion/SKILL.md)等 [56 个 Skill 和两套工具](docs/catalog.md#配套技能)，另有 47 份参考片拆解、8 份方法课笔记和 31 项字效。

<details>
<summary><strong>查看选材、拖放和助手界面</strong></summary>

### 在灵感库悬停预览

![带思路树的灵感库](docs/library.png)

### 将模板指定给正文

![把字幕下小图标拖向左侧的模板改造分支](docs/drag.png)

### 连接支持本地文件的客户端

![连接助手的本地检测状态](docs/assist.png)

</details>

<details>
<summary><strong>安装环境、数据和授权</strong></summary>

- Windows 版需要 Windows x64、.NET Framework 4.8 和 [WebView2](https://developer.microsoft.com/microsoft-edge/webview2/)。应用与安装器未签商业证书，可先[核对 SHA-256](docs/build.md)。
- Windows 版自带 Python 和 Node.js。勾选方木依赖会另行获取约 135 MB。Blender、语音工具、第三方账号和部分工程环境按需配置。
- Mac 预览版使用系统 WebKit 和包内 Python、Node.js，支持两种芯片。窗口、访达和第三方客户端需在 Mac 实机进一步验证。方木渲染另需 Node.js、Canvas 和 FFmpeg。
- 个人选材和进度保存在本机。安装包不含原用户的账号、聊天记录、历史项目、私人原片或声纹。接入外部模型前请留意自己的文件名、笔记和使用费用。
- 请按各条目来源核对代码、字体和音画的使用范围。预览、独立实现与原工程的条件可能不同。详见[来源与依赖](NOTICE.md)。

</details>

<details>
<summary><strong>从源码安装或参与开发</strong></summary>

Mac 构建见[开发指南](docs/build.md)。Windows 下载源码后先完整解压，双击根目录的 `安装完整版.cmd` 可编译安装器并取得同一套四库。Fork 前可阅读[构建与测试](docs/build.md)和[制作总技能](app/技能/make-vertical-tutorial/SKILL.md)。提交问题请附版本、复现步骤和脱敏截图。

</details>

## 支持连接的 AI 助手

<table>
  <tr>
    <td align="center" width="132"><a href="docs/guide.md"><img src="app/技能/make-vertical-tutorial/assets/assistants/codex.svg" width="44" height="44" alt="Codex"></a><br>Codex</td>
    <td align="center" width="132"><a href="docs/guide.md"><img src="app/技能/make-vertical-tutorial/assets/assistants/claude.svg" width="44" height="44" alt="Claude Code"></a><br>Claude Code</td>
    <td align="center" width="132"><a href="docs/guide.md"><img src="app/技能/make-vertical-tutorial/assets/assistants/deepseek.svg" width="44" height="44" alt="DeepSeek"></a><br>DeepSeek</td>
    <td align="center" width="132"><a href="docs/guide.md"><img src="app/技能/make-vertical-tutorial/assets/assistants/doubao.svg" width="44" height="44" alt="豆包工作"></a><br>豆包工作</td>
    <td align="center" width="132"><a href="docs/guide.md"><img src="app/技能/make-vertical-tutorial/assets/assistants/antigravity.svg" width="44" height="44" alt="Antigravity"></a><br>Antigravity</td>
  </tr>
</table>

五枚图标由 Reel 绘制，名称仅用于说明对应客户端。请先配置自己的客户端，再[连接本地规则和选材](docs/guide.md)。

## 贡献与致谢

<a href="https://github.com/WSJ694"><img src="https://avatars.githubusercontent.com/u/314543612?s=88&amp;v=4" width="44" height="44" alt="WSJ694 的 GitHub 头像"></a>

[WSJ694](https://github.com/WSJ694) 维护项目，Codex 协助开发与测试。 [查看全部贡献者 →](https://github.com/WSJ694/Reel/graphs/contributors)

剪辑台基于 [OpenFilm](https://github.com/openfilm/openfilm) 的 MIT 许可代码独立集成。感谢 [Three.js](https://github.com/mrdoob/three.js)、[jsMind](https://github.com/hizzgdev/jsmind) 等上游项目。更多来源见[致谢与依赖](NOTICE.md)。
