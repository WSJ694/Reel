<div align="center">
  <img src="docs/mark.png" width="72" height="72" alt="Reel 应用图标">
  <h1>Reel</h1>
  <p><strong>给视频创作者的本地工作台</strong></p>
  <p>悬停预览动效，把模板拖进思路树，让 AI 助手按你的选材继续制作。</p>
  <p>
    <a href="https://github.com/WSJ694/Reel/releases/download/v2.1.4-windows/Install-Reel.exe"><img src="docs/download.svg" width="292" alt="下载 Reel 四库完整版，适用于 Windows x64"></a>
  </p>
  <p><a href="https://github.com/WSJ694/Reel/releases/download/v2.1.4-windows/Install-Reel.exe"><strong>Install-Reel.exe</strong></a>　·　Windows 10 / 11　·　完整数据 5.71 GB</p>
  <p><a href="docs/guide.md">图文教程</a>　 · 　<a href="docs/catalog.md">素材与技能</a>　 · 　<a href="https://github.com/WSJ694/Reel/releases/tag/v2.1.4-windows">更新说明</a>　 · 　<a href="https://github.com/WSJ694/Reel/issues">反馈问题</a></p>
</div>

![Reel 的制作思路树与可拖动胶片带](docs/workbench.png)

## 第一次打开

1. **安装。** 只下载上方的 `Install-Reel.exe`，选择本地目录，点「下载并打开」。建议预留 13 GB。中断后选原目录即可续传。下次直接打开 `Reel.exe`。
2. **选镜头。** 在「灵感库」搜索「字幕下小图标」。悬停看动作，拖到亮起的「模板改造」。想改图标和出现时机，点「取用副本」。
3. **交给助手。** 等到「已存本地」，点「连接助手」。在支持本地文件的客户端开新对话，让它核对这期选材。也可以先不选素材，由 AI 选择。

[跟着截图试一次 →](docs/guide.md)　　[离线安装与文件校验 →](docs/build.md)

## 四库完整版

| 在工作台里找 | 内容 |
| :--- | :--- |
| [灵感库](docs/catalog-1.md) | **363** 项模板、配方和动效组件 |
| [效果与转场](docs/catalog-2.md) | **328** 项效果与转场，附可取用参数或实现 |
| [MotionFace](docs/catalog-3.md) | **110** 项案例，含 47 项整理工程和 63 项独立实现 |
| [E 盘源码库](docs/catalog-4.md) | **282** 项，含 273 个来源压缩包和 9 个独立实现，任意本地盘均可安装 |

**制作要求**　[33 段主文](app/技能/make-vertical-tutorial/references/制作要求全文.md)与 [18 份手册](docs/catalog.md#制作要求)涵盖开场五秒、视觉锚点、模板、三维、口播和交付复核。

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

- 需要 Windows x64、.NET Framework 4.8 和 [WebView2](https://developer.microsoft.com/microsoft-edge/webview2/)。应用与安装器未签商业证书，可先[核对 SHA-256](docs/build.md)。
- 自带 Python 和 Node.js。勾选方木依赖会另行获取约 135 MB。Blender、语音工具、第三方账号和部分工程环境按需配置。
- 个人选材和进度保存在本机。安装包不含原用户的账号、聊天记录、历史项目、私人原片或声纹。接入外部模型前请留意自己的文件名、笔记和使用费用。
- 请按各条目来源核对代码、字体和音画的使用范围。预览、独立实现与原工程的条件可能不同。详见[来源与依赖](NOTICE.md)。

</details>

<details>
<summary><strong>从源码安装或参与开发</strong></summary>

下载源码后先完整解压，双击根目录的 `安装完整版.cmd` 可编译安装器并取得同一套四库。Fork 前可阅读[构建与测试](docs/build.md)和[制作总技能](app/技能/make-vertical-tutorial/SKILL.md)。提交问题请附版本、复现步骤和脱敏截图。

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

感谢 [Three.js](https://github.com/mrdoob/three.js)、[jsMind](https://github.com/hizzgdev/jsmind) 等上游项目。更多来源见[致谢与依赖](NOTICE.md)。
