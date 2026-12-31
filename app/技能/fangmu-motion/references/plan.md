# 镜头参数

UTF-8 JSON。时间用秒，每段包括 start 时刻、不包括 end 时刻。计划中所有本地路径相对于 JSON 文件，或用本机绝对路径。媒体来自可信工作目录，文件名或字幕当纯数据。演示的完整可运行计划在 [plan.json](../assets/demo/plan.json)。

## 换成本期口播

最小结构如下。把素材放在计划旁，替换文件名和秒点。例子假设片长至少 12 秒，有两张同构图截图。正式项目请自行补齐整条片的镜头，检查开头预告是否适合本期题材。

```json
{
  "source": "原景.mp4",
  "captions": "校正.srt",
  "face": [0.5, 0.32],
  "scenes": [
    {"kind":"chapter","start":0,"end":2.6,"number":"01","title":"日程助手","word":"只留待办","icon":1},
    {"kind":"prompt","start":2.6,"end":5.4,"title":"说清条件","app":"日历","lines":["找出今天没完成的事项，","按时间排好。"],"icon":5},
    {"kind":"demo","start":5.4,"end":9.6,"title":"筛选待办","file":"全部.png","after":"待办.png","click":1.4,"target":[0.68,0.14],"ring":[0.15,0.12],"result":"2 项","label":"还要处理"},
    {"kind":"talk","start":9.6,"end":12,"title":"下次打开","word":"直接看","side":"left"}
  ]
}
```

- `source` 是带画面的本地视频，默认采用其原声、尺寸和全长。没有 source 可以只给 `audio`，或给 `duration` 做无旁白小样，`size` 默认 [1280,720]，`fps` 默认 25，可写 "30000/1001"。有 source 时单独的 audio 为替换旁白。两者时长相差大于 150 毫秒先校正。仅有意用静音补尾或截尾时设 `allowAudioTrim:true`。只有配音时换用全屏结果与操作，不虚构真人。
- `face` 是人脸中心的横纵比例，`crop` 是右上圆窗覆盖的原画高度比例，默认 0.60。按发型和手势调，镜头内可以覆盖。人物移动幅度大时分段检查。原景能留空，设置 `push:0` 可减轻推近。保留全景的场合不叠标题。
- `captions` 为 SRT 路径或 `[[0,1.16,"第一句"],[1.16,2.9,"第二句"]]`，按原声切，不可重叠。SRT 行合成一条，优先人工拆成短句。字幕中心比例 `baseline` 横版约 0.89，竖版约 0.80，`captionScale` 默认 1。注意字幕、软件原字幕、平台操作栏不要叠在一起。
- `scenes` 按时间排序不交叠，空档露原片。无真人时不要留下空档。图像限 PNG、JPG、WebP。图标 0 至 7 依次为放大镜、芯片、资料叠、铃铛、柱状图、文稿、幻灯片、办公文件。用 `art` 替换不合题的图标。可用自有品牌 `logo`。不得默认冒用方木账号名、品牌或口号。

## 七种镜头

**hook 双结果开场**　先读随包示例。推荐无品牌 3.75 秒，带品牌 5.72 秒。可以按反问落点调整时长，按钮音会跟着对齐。标准节奏下约 0.24 秒按键，0.76 秒三物弹出，1.68 秒切换，2.01 秒结果，2.54 秒回到真人。

- `title` 和 `question` 各两条短语，`input` 槽内文件名，`rows` 可选的三行预览，`button` 第一个按钮。`images` 按 A 原状态、B 改后状态、竖页、横页四个文件排序。它们可以是同一个产品的不同区域。优先用真实成品或自己制作的可演示文件，素材不足时换成 chapter + screen。
- `action` 第二个动作，`choices` 两个切换项，`label` 结果名，`result` 结果值。默认标「操作示意」。`frames` 可选，从原态到改后状态的一组连续图片。题材变化须替换或去掉旧序列，防止旧数据闪回。
- 可选 `brand`、`count`、`unit`、`icons` 同配，例 `"brand":"日程助手","count":"3","unit":"步","icons":[1,2,5]`。不需要图标环绕时写空数组。两侧配图上的角标用 icon、secondIcon。没有对应信息时不要多加数量承诺。

**talk / chapter 原景口语与章节**　短语用 title、word，图片用 art。chapter 另给 number、icon。左右用 side 指定 left 或 right。人物居中时主要信息放两边。竖屏默认靠下，拍摄角度特殊时重排并重新验证眼睛和手势。

**prompt 输入特写**　title 写动作，app 写实际产品名称，lines 一至四行，typing 为输入耗时。可选的 input 指附件，art 指右侧实物，icon 指浮起物件。该控件不会实际发送，勿把输入示意当作发送成功。

**demo 前后态 / screen 实录**　demo 给 file 与 after，或给 file 与 frames 图片数组。screen 给 clip 录屏文件、可选 offset 起点，只取录屏的画面，保留口播原声，时间要覆盖镜头。只想展示单张图时用 demo 加 file。使用自定义 tag 区分实录、本地样例和模拟。录屏也可能只是模拟网页，说明真实来源。
- target 是原图上点击位置比例，ring 是圈宽高比例，click 是镜头开始后的相对秒数。光标按下、红圈与声音共用时间。hover 为 true 时只指示，不模拟安装。录屏已有鼠标时用 pointer 为 false，避免双光标。
- zoom 默认 1，设 1.1 可向控件推近。highlight 是反馈后的下划线 [起点横比,纵比,长度比]，在字下留余量。label、result 额外提取结果，可设 resultSide 为 left。数字已经很大时省略浮层。

**recap 速查**　rows 为 1 至 8 个 [名称,用途,图标号]。最后留截图时间，名称过长时分镜。片尾继续使用当期口播的实际行动引导。

## 音效

`voiceDb`、`fxDb` 为相对 dB 增益。默认保留人声基准，峰控防爆，先实听再调。内置自动落点，全片用 autoSound 为 false 或单镜头 sound 为 false 可关。手工 `"sounds":[{"at":5.74,"kind":"press","db":-2}]` 用成片绝对秒数，添加前检查是否与自动触发重复。press 对齐按下，clip 轻触，drop 落下，stamp 重音，swipe 快速切换，paper 翻页，air 收放，pen 红线。合成脚本在 [sound.cjs](../scripts/sound.cjs)。

## 替换看板数据

复制 [示例数据](../assets/demo/data.json)，填同口径的两周金额。每区各七个整数，首区为选中区。运行 `node scripts/examples.cjs 新输出目录 数据.json --frames`。得到 chart.png、east.png、report.png、slides.png 和 frame-00.png 至 frame-20.png。使用输出的 target 坐标，按文件名顺序更新两处 frames，同步更新金额、地区、字幕、开场按钮、操作标签和结果，检查两个时点。该命令生成的是教学用图，需要可编辑原件时另做并实测。
