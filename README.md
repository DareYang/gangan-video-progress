# 敢敢进度条 · Gangan Video Progress

**[下载 Skill 安装包](https://github.com/DareYang/gangan-video-progress/releases/download/v1.1.0/gangan-progress.zip) · [下载离线选款页](https://github.com/DareYang/gangan-video-progress/releases/download/v1.1.0/gangan-progress-gallery.html) · [下载 17 秒演示](https://github.com/DareYang/gangan-video-progress/releases/download/v1.1.0/gangan-progress-demo.mp4) · [版本说明](https://github.com/DareYang/gangan-video-progress/releases/tag/v1.1.0)**

[English](README.en.md) · [20 款样式](#styles) · [安装 Skill](#install) · [视频导出与网页接入](docs/guide.md)

**把口播视频交给 Codex，就能自动分章、加进度条，导出保留原声的 MP4。** 支持 20 款动画，也能单独生成透明素材。

> 用 `$gangan-progress` 给这个视频加绿色 A01 进度条，自动提炼章节，避开字幕和人物，保留原声。

安装 Skill 后附上视频或提供本地路径。已有字幕可直接用，否则在本机转写。分章和位置检测可能有误，成片旁会保存可改的章节表。首次使用请看[自动合成环境与命令](docs/guide.md#auto)。离线选款网页仅用于预览和手动编辑。

**20 款同步演示**　上方是 10 款角色动画，下方是 10 款简约动画。若页面未自动播放，可[打开循环 GIF](https://raw.githubusercontent.com/DareYang/gangan-video-progress/main/docs/preview.gif) 或 [查看 8 秒视频](docs/preview-20.mp4)。

![20 款草木绿进度条同步播放，从开场、工具介绍、实操演示走到总结](docs/preview.gif)

> 用 `$gangan-progress` 的 A01 直线滑轨，给这条 30 秒的教程做进度条。开场 3 秒，工具介绍 7 秒，实操演示 16 秒，总结 4 秒。导出透明 MOV。

第 10 秒进入「实操演示」，第 26 秒切到「总结」。如果想换一种效果，把 A01 换成 B06，每讲完一章就会多一个对勾。

## 先试一下

下载并解压仓库，在浏览器里打开 **`docs/index.html`**。这个文件可以单独保存、离线打开，无需安装 Codex 或 Python。

1. 在下方选一款动画，拖动时间轴看切章效果。
2. 填写 1–8 个章节，分别设置秒数和主色。预览会同步更新。
3. 点「下载 HTML 动画」保存可播放的单款动画，或点「保存 PNG」截取当前帧。需要视频时，点「复制调用语句」，把最后一句改为「导出透明 MOV」。

![离线选款页，左侧为实时预览与播放控制，右侧可编辑章节、时长和主色](docs/editor.png)

<a id="install"></a>

## 在 Codex 里调用

**让 Codex 安装**。将下面这句话发给可以访问 GitHub 的 Codex。

```text
用 $skill-installer 从 GitHub 仓库 DareYang/gangan-video-progress 安装子目录 gangan-progress，保留其中的 assets、scripts 和 agents。
```

**手动安装**。将解压后直接包含 [SKILL.md](gangan-progress/SKILL.md) 的整个 `gangan-progress` 文件夹放进 `~/.codex/skills/`。如果设置了 `CODEX_HOME`，使用该目录下的 `skills/`。安装完成后的路径应为 `~/.codex/skills/gangan-progress/SKILL.md`，留意解压时多出的一层目录。

重新启动 Codex，在新会话中试试以下任一句。

```text
用 $gangan-progress 打开 20 款进度条的交互预览，我想先选款。
```

```text
用 $gangan-progress 的 A06 波浪分页，分为「问题」「演示」「答案」三章，分别为 2、8、3 秒。生成可离线播放的 HTML。
```

```text
用 $gangan-progress 做 B06 对勾步骤。视频全长 45 秒，0 秒选题，5 秒写稿，17 秒录制，36 秒剪辑。主色 #209883，导出宽 1920 像素、30 fps 的透明 MOV。
```

<a id="styles"></a>

## 20 款样式

编号和中文款名都能用。需要观众跟着角色看步骤，可以选 A 组。画面已经有字幕或录屏控件时，可以先试 B 组。

| 角色款 | 动作 | 简约款 | 动作 |
| --- | --- | --- | --- |
| A01 直线滑轨 | 跟随圆点行走 | B01 经典双段 | 上轨推进，下方切章 |
| A02 胶囊包边 | 沿胶囊外框移动 | B02 圆角描边 | 高亮区域拉伸换位 |
| A03 分段断点 | 跳过章节间隙 | B03 分段模块 | 当前卡片抬起 |
| A04 节点圆环 | 沿圆环计时，再跳到下一站 | B04 滑块节点 | 空心滑块穿过节点 |
| A05 大胶囊填充 | 经过的文字随填色反转 | B05 波浪填充 | 水波起伏前进 |
| A06 波浪分页 | 角色踏浪，标签换页 | B06 对勾步骤 | 完成一章打一个勾 |
| A07 转角路径 | 沿折线转弯 | B07 箭头接力 | 箭头逐段扫过 |
| A08 双层卡片 | 同时显示总进度和章内进度 | B08 条纹加载 | 斜纹滚动填充 |
| A09 极简下划线 | 跳到当前标签左侧 | B09 下划线标签 | 下划线从中心向两侧延伸 |
| A10 里程碑节点 | 跳到数字节点上 | B10 数字节点 | 数字亮起，连线向前延伸 |

[查看角色款大图](docs/styles-a.png) · [查看简约款大图](docs/styles-b.png)

## 选哪种文件

| 用途 | 选择 | 如何生成 |
| --- | --- | --- |
| 离线演示、HTML 课件 | HTML 动画 | 选款页直接下载，或用 Python 3.9+ 标准库生成 |
| 配图、截图 | 透明 PNG | 选款页直接保存，命令行导出需 Playwright 和浏览器 |
| 在剪辑软件里叠到原视频上 | MOV · ProRes 4444 | Playwright、Chromium 或 Chrome、FFmpeg |
| 网页透明视频 | WebM · VP9 | 同上，播放端需支持透明通道 |
| 发给别人直接观看 | MP4 · H.264 | 同上，实色背景 |

**剪辑提示**　进度条素材本身没有声音。把透明 MOV 放在原视频上方的轨道，对齐起点，再调大小和位置。需要透明背景时请选 MOV 或兼容的 WebM。

## 不用 Codex 也能生成

在仓库根目录运行以下命令。第一条列出款式，第二条生成可双击打开的 HTML。

```bash
python3 gangan-progress/scripts/render.py --list
python3 gangan-progress/scripts/render.py --style A01 --labels 开场 工具介绍 实操演示 总结 --durations 3 7 16 4 --out tutorial.html
```

[完整用法](docs/guide.md) 包含视频环境准备、导出示例、时间轴同步和常见问题。遇到问题时，欢迎在 Issues 里附上款式编号、章节时长、运行环境和可复现步骤。

由 **杨敢敢Go** 制作。
