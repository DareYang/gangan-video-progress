# Gangan Video Progress · 敢敢进度条

**[Download skill](https://github.com/DareYang/gangan-video-progress/releases/download/v1.1.1/gangan-progress.zip) · [Offline gallery](https://github.com/DareYang/gangan-video-progress/releases/download/v1.1.1/gangan-progress-gallery.html) · [17-second demo](https://github.com/DareYang/gangan-video-progress/releases/download/v1.1.1/gangan-progress-demo.mp4) · [Release notes](https://github.com/DareYang/gangan-video-progress/releases/tag/v1.1.1)**

[简体中文](README.md) · [Character styles](docs/styles-a.png) · [Minimal styles](docs/styles-b.png)

**Add animated chapters to a video from captions or local speech recognition.** Attach a clip in Codex and ask `$gangan-progress` to identify chapters, apply A01 and export an MP4 with audio. The offline gallery remains a manual editor.

With FFmpeg and ffprobe on PATH, run these commands in a Python 3.11 or 3.12 environment. The first transcription may download model weights. For English, use `--language en`. A matching SRT skips speech recognition. Review the resulting chapter JSON and sampled placement. If detection is unavailable, the video is fitted below a dedicated bar.

```bash
python3 -m pip install playwright faster-whisper opencv-python-headless
python3 -m playwright install chromium
python3 gangan-progress/scripts/auto_video.py --input video.mp4 --language en --style A01 --out finished.mp4
```

**Manual mode** Use it in a tutorial, a screen recording or a web presentation. Choose from 10 character animations and 10 minimal designs.

**All 20 styles in motion** · 10 character animations above, 10 minimal designs below. If playback is paused, [open the looping GIF](https://raw.githubusercontent.com/DareYang/gangan-video-progress/main/docs/preview.gif) or [watch the 8-second video](docs/preview-20.mp4).

![All 20 green progress bars animate together through four chapters from intro to recap](docs/preview.gif)

## Try it offline

Download and extract the repository. Open **`docs/index.html`** in a modern browser. This self-contained file works offline without Codex or Python. The editor interface is in Chinese. Labels can be in English.

1. Choose a style in **动画样式**. Drag the timeline to inspect a transition.
2. Edit up to eight chapter names, their durations in seconds, and the accent color.
3. Click **下载 HTML 动画** for a standalone animation, **保存 PNG** for a transparent still, or **复制调用语句** to copy a prompt for Codex.

![Editor with the preview on the left and chapter settings on the right](docs/editor.png)

## Install the Codex skill

Ask Codex to install the skill with this prompt.

```text
Use $skill-installer to install the gangan-progress subdirectory from the GitHub repository DareYang/gangan-video-progress. Include assets, scripts and agents.
```

For manual installation, copy the entire [gangan-progress](gangan-progress/) directory into `~/.codex/skills/` or `$CODEX_HOME/skills/`. The installed folder should contain `SKILL.md` directly. Restart Codex and try this prompt in a new session.

```text
Use $gangan-progress to make an A01 progress bar for a 30-second tutorial. Intro 3s, Tools 7s, Demo 16s, Recap 4s. Export a transparent ProRes 4444 MOV at 1920 pixels wide and 30 fps.
```

The demo starts at 10 seconds. The recap starts at 26 seconds. Try B06 to check off each completed chapter, or A06 for a character riding a wave.

## Run from the command line

Run these commands from the repository root. HTML export only needs Python 3.9 or later.

```bash
python3 gangan-progress/scripts/render.py --list
python3 gangan-progress/scripts/render.py --style A01 --labels Intro Tools Demo Recap --durations 3 7 16 4 --out tutorial.html
```

For image or video export from the command line, install Playwright in your Python environment and install Chromium. A local Chrome installation can also be used. Video export additionally requires FFmpeg on your PATH with the relevant encoder.

```bash
python3 -m pip install playwright
python3 -m playwright install chromium
python3 gangan-progress/scripts/render.py --style B06 --labels Intro Tools Demo Recap --durations 3 7 16 4 --width 1920 --fps 30 --out steps.mov
```

| Output | Best for |
| --- | --- |
| HTML | Standalone looping animation. Press Space to pause or resume. Use `--no-loop` to play once. |
| PNG | Transparent still. Set `--at 10` to capture the frame at ten seconds. |
| MOV | ProRes 4444 with alpha for a video editor. Place on a track above your footage. |
| WebM | VP9 with alpha for compatible web players. |
| MP4 | H.264 with a solid background for easy playback. |

Use `--seconds 30` for equal durations or `--durations 3 7 16 4` for individual timings. Chapter widths fit their labels, while transitions follow the supplied timestamps. Short labels work best on narrow screens. Standalone render.py clips are silent. auto_video.py retains the original audio.

For browser integration, load [progress.js](gangan-progress/assets/progress.js) and call `bar.seek(seconds)` from your media clock. See the [integration example](docs/guide.md#web) for a working snippet.

Created by **杨敢敢Go**.
