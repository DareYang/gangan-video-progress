#!/usr/bin/env python3
"""Offline HTML/PNG/video export for 敢敢进度条. Python 3.9+."""
import argparse
from contextlib import contextmanager
import base64
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ASSETS = Path(__file__).resolve().parent.parent / "assets"
ENGINE = (ASSETS / "progress.js").read_text(encoding="utf-8")
STYLES = dict(re.findall(r"([AB][0-9]{2}):'([^']+)'", ENGINE))
LABELS = ["杨敢敢Go", "文科生", "AI博主", "小白教程"]
VIDEO = {".mov", ".webm", ".mp4"}


def options():
    p = argparse.ArgumentParser(description="敢敢进度条 · 离线生成章节动画与透明视频")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true", help="列出 20 款样式")
    mode.add_argument("--gallery", action="store_true", help="生成自带全部样式的选款页")
    p.add_argument("--style", default="A01", help="A01–A10、B01–B10 或完整中文款名")
    p.add_argument("--labels", nargs="+", default=LABELS, help="1–8 个章节名，用空格分隔，含空格的名称请加引号")
    timing = p.add_mutually_exclusive_group()
    timing.add_argument("--seconds", type=float, help="总秒数，等分给各章，默认 12 秒")
    timing.add_argument("--durations", nargs="+", type=float, help="每章秒数，数量须与章节名一致")
    p.add_argument("--color", default="#56A632", help="主色 #RRGGBB")
    p.add_argument("--background", help="透明用 transparent，或指定 #RRGGBB。MP4 默认米白底")
    p.add_argument("--width", type=int, default=1600, help="像素宽度，默认 1600，高度按样式自动计算")
    p.add_argument("--fps", type=int, default=30, help="视频每秒帧数，默认 30")
    p.add_argument("--at", type=float, help="PNG 截取秒数，默认第一章中点")
    p.add_argument("--no-loop", action="store_true", help="HTML 到末尾停住")
    p.add_argument("--out", "-o", type=Path, help="目标 .html / .png / .mov / .webm / .mp4")
    p.add_argument("--force", action="store_true", help="替换同名输出文件")
    a = p.parse_args()
    if a.list:
        for key, name in STYLES.items():
            print(key, name)
        sys.exit(0)
    if not a.out:
        p.error("请用 --out 指定保存文件名。")
    a.out = a.out.expanduser().absolute()
    a.ext = a.out.suffix.lower()
    if a.ext not in VIDEO | {".html", ".png"}:
        p.error("请使用 .html、.png、.mov、.webm 或 .mp4 后缀。")
    if a.gallery and a.ext != ".html":
        p.error("--gallery 仅输出 .html。")
    if a.out.exists() and not a.force:
        p.error(f"{a.out} 已存在。请换名，或者确认覆盖后加 --force。")
    a.style = a.style.strip().upper()
    a.style = next((k for k,v in STYLES.items() if a.style in (k,v)), None)
    if not a.style:
        p.error("未知样式。请用 --list 查看编号。")
    a.labels = [s.strip() for s in a.labels]
    if not 1 <= len(a.labels) <= 8 or any(not s or '\n' in s or '\r' in s for s in a.labels):
        p.error("请提供 1–8 个非空的单行章节名。")
    if a.durations is None:
        duration = 12 if a.seconds is None else a.seconds
        a.durations = [duration / len(a.labels)] * len(a.labels)
    a.seconds = sum(a.durations)
    if len(a.durations) != len(a.labels) or not math.isfinite(a.seconds) or any(x <= 0 for x in a.durations):
        p.error("每一章都需要一个有限且大于 0 的秒数。")
    if a.at is not None and (a.ext != ".png" or not 0 <= a.at <= a.seconds):
        p.error("--at 仅适用于 PNG，取值范围为 0 到总时长。")
    if not 100 <= a.width <= 8192 or (a.ext in VIDEO and a.width % 2):
        p.error("宽度范围为 100–8192，视频需使用偶数宽度。")
    if not 1 <= a.fps <= 120:
        p.error("帧率范围为 1–120。")
    if a.background is None:
        a.background = "#F8FBF4" if a.ext == ".mp4" else "transparent"
    if a.background == "transparent" and a.ext == ".mp4":
        p.error("MP4 导出不保留透明通道。请改用 .mov 或 .webm。")
    hex_color = re.compile(r"#[a-fA-F0-9]{6}")
    if not hex_color.fullmatch(a.color) or (a.background != "transparent" and not hex_color.fullmatch(a.background)):
        p.error("主色和不透明底色使用 #RRGGBB，例如 '#56A632'。")
    return a


def config(a):
    return {k:getattr(a,k) for k in ("style","labels","durations","width","color","background")}


def webpage(a):
    if a.gallery:
        template = (ASSETS / "gallery.html").read_text(encoding="utf-8")
        return template.replace('<script src="progress.js"></script>', '<script>\n'+ENGINE+'\n</script>')
    data = json.dumps(config(a),ensure_ascii=True).replace("<", r"\u003c")
    loop = json.dumps(not a.no_loop)
    return f"""<!doctype html><html lang="zh-CN">
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{a.style} · {STYLES[a.style]}</title>
<style>*{{margin:0}}body{{min-height:100vh;display:grid;place-items:center}}canvas{{display:block;width:100%}}</style>
<canvas id="progress"></canvas>
<script>
{ENGINE}
window.bar=GanganProgress.create(document.getElementById("progress"),{data}).play({loop});
addEventListener("keydown",e=>{{if(e.code==="Space"){{e.preventDefault();bar.playing?bar.pause():bar.play({loop})}}}});
</script></html>"""


def encode(a, dest, frame):
    codecs = {
        ".mov":["-c:v","prores_ks","-profile:v","4","-pix_fmt","yuva444p10le","-alpha_bits","16"],
        ".webm":["-c:v","libvpx-vp9","-pix_fmt","yuva420p","-auto-alt-ref","0","-b:v","0","-crf","18","-row-mt","1"],
        ".mp4":["-c:v","libx264","-pix_fmt","yuv420p","-crf","16","-movflags","+faststart"],
    }
    count = max(1,math.floor(a.seconds * a.fps + 0.5))
    command = ["ffmpeg","-v","error","-y","-f","image2pipe","-framerate",str(a.fps),
               "-vcodec","png","-i","pipe:0","-an",*codecs[a.ext],str(dest)]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as proc:
        try:
            for i in range(count):
                proc.stdin.write(frame(a.seconds if i==count-1 else i/a.fps))
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError("FFmpeg 编码失败，请检查上方错误及可用编码器。")
        except BaseException:
            if proc.poll() is None:
                proc.kill()
            raise


@contextmanager
def canvas_page(cfg):
    try:
        from playwright.sync_api import sync_playwright, Error
    except ImportError as exc:
        raise RuntimeError("PNG 和视频需安装 Python Playwright 及 Chromium。详见 SKILL.md。") from exc
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Error:
            try:
                browser = pw.chromium.launch(channel="chrome")
            except Error as exc:
                raise RuntimeError("未能启动浏览器，请运行 python3 -m playwright install chromium。") from exc
        try:
            page = browser.new_page()
            page.set_content('<meta charset="utf-8"><canvas id="progress"></canvas>')
            page.add_script_tag(content=ENGINE)
            page.evaluate("""cfg => {
                window.canvas=document.querySelector('canvas');
                canvas.getContext('2d',{willReadFrequently:true});
                window.bar=GanganProgress.create(canvas,cfg);
            }""",cfg)
            yield page
        finally:
            browser.close()


def media(a, dest):
    if a.ext in VIDEO and not shutil.which("ffmpeg"):
        raise RuntimeError("视频导出需要 FFmpeg，请确认它在 PATH 中。")
    with canvas_page(config(a)) as page:
        def frame(seconds):
            data = page.evaluate("t=>{bar.seek(t);return canvas.toDataURL('image/png').split(',')[1]}",seconds)
            return base64.b64decode(data)

        if a.ext == ".png":
            dest.write_bytes(frame(a.at if a.at is not None else a.durations[0]/2))
        else:
            encode(a, dest, frame)


def main():
    a = options()
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=a.out.parent) as temp:
        dest = Path(temp) / a.out.name
        if a.ext == ".html":
            dest.write_text(webpage(a),encoding="utf-8")
        else:
            media(a,dest)
        if not dest.is_file() or dest.stat().st_size == 0:
            raise RuntimeError("未生成有效输出。")
        if a.out.exists() and not a.force:
            raise FileExistsError(a.out)
        os.replace(dest,a.out)
    print(a.out)


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError,OSError,ValueError) as exc:
        sys.exit("导出失败：" + str(exc))
