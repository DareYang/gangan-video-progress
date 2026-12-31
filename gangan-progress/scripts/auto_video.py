#!/usr/bin/env python3
"""Add a timed chapter bar to a local video without modifying the source."""
import argparse
import base64
from fractions import Fraction
from importlib.util import find_spec
import json
import math
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile

import chapters
import placement
import render


def probe(src):
    data = json.loads(sp.check_output(["ffprobe", "-v", "error", "-show_streams",
                                      "-show_format", "-of", "json", str(src)]))
    streams, fmt = data["streams"], data["format"]
    v = next((s for s in streams if s["codec_type"] == "video" and
              not s.get("disposition", {}).get("attached_pic")), None)
    if not v:
        raise ValueError("没有可读取的视频轨。")
    w, h = v["width"], v["height"]
    sar = v.get("sample_aspect_ratio", "1:1")
    if sar not in ("N/A", "0:1"):
        w *= float(Fraction(sar.replace(":", "/")))
    rotation = next((s["rotation"] for s in v.get("side_data_list", []) if "rotation" in s), 0)
    if round(rotation / 90) % 2:
        w, h = h, w
    t = float(v.get("duration", fmt.get("duration", 0)))
    if not math.isfinite(t) or t <= 0 or w < 100 or h < 64:
        raise ValueError("视频过小或时长无效。")
    fps = v.get("avg_frame_rate", "0/0")
    if fps == "0/0" or Fraction(fps) <= 0:
        fps = "30"
    audio = [s for s in streams if s["codec_type"] == "audio"]
    sub = next((s for s in streams if s["codec_name"] in ("mov_text","subrip","ass","webvtt")), None)
    start = float(v.get("start_time", 0))
    return dict(width=placement.even(w), height=placement.even(h), stream=v["index"], duration=t,
                fps=fps, audio=[s["codec_name"] for s in audio],
                audio_shift=float(audio[0].get("start_time", start))-start if audio else 0,
                lead=max(0, start-float(fmt.get("start_time", 0))),
                subtitle=sub["index"] if sub else None)


def transcript(a, m, tmp):
    src, duration = a.input, m["duration"]
    sidecar = a.srt or src.with_suffix(".srt")
    if a.srt or sidecar.is_file():
        rows = chapters.parse_srt(sidecar.read_text(encoding="utf-8-sig"), duration)
        if not rows:
            raise ValueError("SRT 没有有效时间段，请检查字幕格式和时间轴。")
        return "srt", rows
    if m["subtitle"] is not None:
        data = sp.check_output(["ffmpeg","-v","error","-i",str(src),"-map",f'0:{m["subtitle"]}',
                                "-f","srt","pipe:1"])
        rows = chapters.parse_srt(data.decode("utf8"), duration, -m["lead"])
        if rows:
            return "embedded", rows
    if not m["audio"]:
        return "silent", []
    wav, words = tmp/"audio.wav", tmp/"words.json"
    sp.run(["ffmpeg","-v","error","-i",str(src),"-map","0:a:0","-ac","1","-ar","16000",
            "-c:a","pcm_s16le",str(wav)], check=True)
    runtime = Path.home()/".local/share/codex-runtimes/whisper-skill/venv/bin/python"
    python = a.asr_python or (str(runtime) if not find_spec("faster_whisper") and runtime.is_file()
                              else sys.executable)
    cmd = [python, str(Path(__file__).with_name("speech.py")), str(wav), str(words),
           "--model", a.model, "--language", a.language]
    sp.run(cmd + (["--offline"] if a.offline else []), check=True)
    data = json.loads(words.read_text(encoding="utf8"))
    rows = chapters.sentences(data["words"], duration, m["audio_shift"])
    return ("whisper" if rows else "no-speech"), rows


def compose(a, m, r, items, dest):
    end = m["duration"]
    times = [i["start"] for i in items]+[end]
    cfg = dict(style=a.style, width=r["width"], color=a.color, background="transparent",
               labels=[i["title"] for i in items], durations=[y-x for x,y in zip(times,times[1:])])
    w, h, band = m["width"], m["height"], r["band"]
    base = f'[{0}:{m["stream"]}]scale={w}:{h},setsar=1'
    if band:
        sw = placement.even(w*(h-band)/h)
        base += f',scale={sw}:{h-band},pad={w}:{h}:(ow-iw)/2:{band}:color=0xF4F8F0'
    # Assign each overlay frame a timestamp from its index, independent of pipe timing.
    fps = min(Fraction(30), Fraction(m["fps"]))
    graph = (base + f'[bg];[1:v]settb=AVTB,setpts=N*{fps.denominator}/({fps.numerator}*TB)+{m["lead"]}/TB[bar];'
             f'[bg][bar]overlay={r["x"]}:{r["y"]}:eof_action=repeat[v]')
    cmd = ["ffmpeg","-v","error","-i",str(a.input),"-framerate",str(fps),"-f","image2pipe",
           "-vcodec","png","-i","pipe:0","-filter_complex",graph,"-map","[v]","-map","0:a?",
           "-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-fps_mode:v","passthrough"]
    for i, codec in enumerate(m["audio"]):
        if codec in ("aac", "mp3", "ac3", "alac", "eac3"):
            cmd += [f"-c:a:{i}", "copy"]
        else:
            cmd += [f"-c:a:{i}", "aac", f"-b:a:{i}", "192k"]
    if m["subtitle"] is not None:
        cmd += ["-map",f'0:{m["subtitle"]}',"-c:s","mov_text"]
    cmd += ["-movflags","+faststart",str(dest)]
    count = max(1, math.ceil(end*float(fps)-1e-6))
    with render.canvas_page(cfg) as page:
        page.evaluate("""() => {
          const c=canvas.getContext('2d'),w=canvas.width,h=canvas.height;
          window.frame=t=>{
            bar.seek(t);
            c.save(); c.resetTransform(); c.globalCompositeOperation='destination-over';
            c.fillStyle='rgba(251,254,249,.94)'; c.beginPath();
            c.roundRect(0,0,w,h,w*.044); c.fill(); c.restore();
            if (c.isContextLost() || c.getImageData(w>>1,h>>1,1,1).data[3]<220)
              throw Error('动画画布丢失，请重新导出。');
            return canvas.toDataURL().split(',')[1];
          }
        }""")
        with sp.Popen(cmd, stdin=sp.PIPE) as proc:
            try:
                for i in range(0,count,8):
                    batch = [end if k==count-1 and k else float(k/fps) for k in range(i,min(i+8,count))]
                    for png in page.evaluate("ts=>ts.map(window.frame)",batch):
                        proc.stdin.write(base64.b64decode(png))
                proc.stdin.close()
                if proc.wait():
                    raise RuntimeError("FFmpeg 合成失败。")
            except BaseException:
                if proc.poll() is None:
                    proc.kill()
                raise
    result = probe(dest)
    if (abs(result["duration"]-end) > max(.1, 2/float(fps)) or
            len(result["audio"]) != len(m["audio"]) or (result["width"],result["height"]) != (w,h)):
        raise RuntimeError("导出时长、音轨数量或画幅异常，未交付此文件。")
    return result["audio"]


def main():
    p = argparse.ArgumentParser(description="从口播或字幕自动分章，将动态进度条合成到视频副本。")
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--out", "-o", type=Path, help="成片 MP4，--analyze-only 时为 JSON")
    p.add_argument("--style", default="A01")
    p.add_argument("--color", default="#56A632")
    p.add_argument("--position", choices=("auto","top","bottom","band"), default="auto")
    p.add_argument("--width-ratio", type=float)
    p.add_argument("--max-chapters", type=int, default=5, choices=range(1,9))
    source = p.add_mutually_exclusive_group()
    source.add_argument("--srt", type=Path)
    source.add_argument("--chapters", type=Path)
    p.add_argument("--analyze-only", action="store_true")
    p.add_argument("--model", default="small")
    p.add_argument("--language", default="zh")
    p.add_argument("--asr-python")
    p.add_argument("--offline", action="store_true")
    a = p.parse_args()
    src = a.input = a.input.expanduser().resolve(strict=True)
    a.style = next((key for key,name in render.STYLES.items() if a.style.upper() in (key,name)),None)
    if not a.style or not re.fullmatch("#[0-9a-fA-F]{6}",a.color):
        p.error("请检查样式编号和主色 #RRGGBB。")
    if a.width_ratio is not None and not .2 <= a.width_ratio <= .96:
        p.error("--width-ratio 范围为 0.2 到 0.96。")
    ext = ".json" if a.analyze_only else ".mp4"
    out = (a.out or src.with_name(src.stem+"-进度条"+ext)).expanduser().absolute()
    if out.suffix.lower() != ext:
        p.error("输出后缀应为 "+ext)
    plan = out if a.analyze_only else out.with_suffix(".chapters.json")
    srt = out.with_suffix(".transcript.srt")
    for target in (out, plan, srt):
        if os.path.lexists(target):
            raise FileExistsError(f"{target} 已存在，请换一个输出名。")
    out.parent.mkdir(parents=True,exist_ok=True)
    m = probe(src)
    with tempfile.TemporaryDirectory(dir=out.parent) as d:
        tmp = Path(d)
        if a.chapters:
            data = json.loads(a.chapters.read_text(encoding="utf-8-sig"))
            items = chapters.validate(data.get("chapters") if isinstance(data,dict) else data,m["duration"])
            method, rows = "provided", []
        else:
            method, rows = transcript(a,m,tmp)
            items = chapters.suggest(rows,m["duration"],a.max_chapters)
        report = dict(video=m, source=method, chapters=items)
        print(method, items, flush=True)
        files = []
        if rows:
            (tmp/"text.srt").write_text(chapters.write_srt(rows),encoding="utf8")
            files.append((tmp/"text.srt",srt))
        if not a.analyze_only:
            r = placement.choose(src,m,tmp,a.style,a.position,a.width_ratio)
            print(r,flush=True)
            report.update(style=a.style, color=a.color, placement=r)
            report["output_audio"] = compose(a,m,r,items,tmp/"final.mp4")
            files.append((tmp/"final.mp4",out))
        (tmp/"plan.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
        for path, target in [(tmp/"plan.json",plan), *files]:
            if os.path.lexists(target):
                raise FileExistsError(target)
            os.replace(path,target)
            print(target)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError, sp.SubprocessError) as exc:
        sys.exit(f"处理失败，{exc}")
