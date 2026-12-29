# 导出与接入指南

[返回项目首页](../README.md) · [English quick start](../README.en.md)

先确定你手里的文件。下载仓库源码后，在包含 `README.md` 的目录执行下方命令。如果下载的是单独的 Skill 安装包，在解压后能看到 `gangan-progress` 文件夹的位置运行。

## 从时间点得到章节秒数

假设原视频长 30 秒，演示从第 10 秒开始，总结从第 26 秒开始。把相邻起点相减，最后一章用视频总长减去最后的起点。

| 章节 | 开始 | 结束 | 传给脚本的秒数 |
| --- | ---: | ---: | ---: |
| 开场 | 0 | 3 | 3 |
| 工具介绍 | 3 | 10 | 7 |
| 实操演示 | 10 | 26 | 16 |
| 总结 | 26 | 30 | 4 |

```bash
python3 gangan-progress/scripts/render.py --style A01 --labels 开场 工具介绍 实操演示 总结 --durations 3 7 16 4 --color '#56A632' --no-loop --out chapters.html
```

双击 `chapters.html`，按空格暂停或继续。删去 `--no-loop` 可循环播放。要分享整个选款页，运行下面这条命令即可生成独立文件。

```bash
python3 gangan-progress/scripts/render.py --gallery --out gallery.html
```

## 导出图片或视频

浏览器页面可以直接保存透明 PNG。需要批量导出、精确截帧或渲染视频时，使用命令行。

在 Python 3.9+ 的虚拟环境里准备 Playwright 和 Chromium。视频还需要系统可执行的 FFmpeg。请根据目标格式检查对应的编码器。

```bash
python3 -m pip install playwright
python3 -m playwright install chromium
ffmpeg -version
ffmpeg -hide_banner -encoders
```

如果系统使用 `python` 或 `py` 启动 Python，请相应替换 `python3`。脚本会优先尝试 Chromium，失败后尝试已经安装的 Chrome。

**剪辑叠层**　生成与上方示例对应的透明 MOV。默认主色为草木绿。

```bash
python3 gangan-progress/scripts/render.py --style A01 --labels 开场 工具介绍 实操演示 总结 --durations 3 7 16 4 --width 1920 --fps 30 --out chapters.mov
```

**截取指定时刻**　下面的命令会把第 12 秒的画面保存成 PNG。这时「实操演示」已开始 2 秒。

```bash
python3 gangan-progress/scripts/render.py --style A01 --labels 开场 工具介绍 实操演示 总结 --durations 3 7 16 4 --at 12 --out demo.png
```

**网页和预览视频**　以下两条命令均生成 12 秒动画，三章各 4 秒。

```bash
python3 gangan-progress/scripts/render.py --style B08 --labels 准备 处理 完成 --seconds 12 --color '#4784DE' --out loading.webm
python3 gangan-progress/scripts/render.py --style B06 --labels 准备 处理 完成 --seconds 12 --background '#FFFFFF' --out checklist.mp4
```

| 参数 | 说明 |
| --- | --- |
| `--style` | A01–A10、B01–B10 或完整中文款名。默认 A01。 |
| `--labels` | 1–8 个单行名称，空格分隔。名称内部有空格时用双引号括起。 |
| `--seconds` | 总时长，平均分配给每章。省略时间设置时为 12 秒。 |
| `--durations` | 各章时长，可以用小数，每章一个正数。与 `--seconds` 二选一。 |
| `--color` / `--background` | 六位十六进制色值，带 # 并用引号包住。除 MP4 外，默认透明。 |
| `--width` | 输出宽度 100–8192 像素，默认 1600。视频用偶数宽度。高度按款式自动计算。 |
| `--fps` | 视频帧率，整数 1–120，默认 30。 |
| `--at` | 仅 PNG，按秒指定截帧位置。默认第一章中点。 |
| `--out` | 按文件后缀选择格式。默认保留同名文件，只有确定要替换时才加 `--force`。 |

<a id="web"></a>

## 让进度条跟随网页视频

将 [progress.js](../gangan-progress/assets/progress.js) 和一段名为 `lesson.mp4` 的 30 秒视频放在 HTML 旁边。把下方示例保存为 HTML。视频暂停、跳转或重播时，进度条会读取同一个播放时间。

```html
<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<title>教程章节</title>
<video id="lesson" src="./lesson.mp4" controls style="width:100%"></video>
<canvas id="chapters" style="display:block;width:100%"></canvas>
<script src="./progress.js"></script>
<script>
  const video = document.getElementById('lesson');
  const bar = GanganProgress.create(document.getElementById('chapters'), {
    style: 'A01',
    labels: ['开场', '工具介绍', '实操演示', '总结'],
    durations: [3, 7, 16, 4],
    color: '#56A632'
  });
  let raf = 0;
  function sync() {
    cancelAnimationFrame(raf);
    bar.seek(video.currentTime);
    if (!video.paused && !video.ended) raf = requestAnimationFrame(sync);
  }
  for (const event of ['loadedmetadata', 'play', 'pause', 'seeked', 'ended']) {
    video.addEventListener(event, sync);
  }
  sync();
</script>
</html>
```

按秒同步用 `bar.seek(12)`，完成比例用 `bar.setProgress(0.4)`。独立播放用 `bar.play()`，循环播放用 `bar.play(true)`。接入外部播放时钟时只调用 `seek`。在单页应用中卸载组件时取消动画帧、移除事件监听并调用 `bar.destroy()`。

## 常见问题

**为什么 30 秒视频过了 15 秒，圆点没有正好在中间？**  
标签宽度会随文字长度变化。动画按设定时间切章，圆点在对应标签范围内移动。需要显示精确百分比时，应使用播放时间除以总时长。

**为什么透明素材显示黑底？**  
先将素材放在一段有颜色的视频上方检查。有些播放器会用黑色显示透明区域。MOV 使用 `prores_ks` 编码，WebM 使用 `libvpx-vp9`，播放端需要支持对应的透明通道。MP4 使用 `libx264`，导出的背景为实色。

**为什么中文变成方框，或字号特别小？**  
导出环境要有可用的中文字体，例如苹方、微软雅黑或 Noto Sans CJK SC。标签过长时，各章会一起缩小字号。建议在手机上先看一遍实际大小。

**为什么安装后找不到 Skill？**  
检查 `gangan-progress/SKILL.md` 和同级的 `agents/`、`assets/`、`scripts/` 是否齐全。确认安装目录后重启 Codex，再在新会话里输入 `$gangan-progress`。
