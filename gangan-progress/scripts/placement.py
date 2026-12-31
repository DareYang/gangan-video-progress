"""Find one stable placement for the entire clip, or reserve a separate band."""
from collections import Counter
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys


def cv_regions(files):
    """Portable fallback for frontal faces and horizontal rows of glyphs."""
    import cv2
    import numpy as np

    detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    if detector.empty():
        raise RuntimeError("OpenCV 缺少人脸检测模型。")
    frames = []
    for file in files:
        img = cv2.imdecode(np.fromfile(str(file), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
        h, w = img.shape
        faces = detector.detectMultiScale(cv2.equalizeHist(img), 1.12, 5, minSize=(24, 24))
        items = [{"kind": "face", "rect": [x/w, y/h, (x+fw)/w, (y+fh)/h]} for x,y,fw,fh in faces]
        edges = cv2.Canny(img, 65, 145)
        glyphs = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, np.ones((3, max(7, w//42)), np.uint8))
        contours, _ = cv2.findContours(glyphs, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for contour in contours:
            x,y,tw,th = cv2.boundingRect(contour)
            if tw >= w*.07 and .012*h <= th <= h*.18 and tw >= th*1.7:
                density = np.count_nonzero(edges[y:y+th,x:x+tw]) / (tw*th)
                if .08 < density < .64:
                    items.append({"kind": "text", "rect": [x/w, y/h, (x+tw)/w, (y+th)/h]})
        frames.append(items)
    return frames


def detect(src, meta, temp):
    # Keep the first frame, cap work on long videos and look near the end too.
    step = max(.45, meta["duration"]/32)
    shape = f'scale={min(meta["width"], 640)}:{min(meta["height"], 768)}:force_original_aspect_ratio=decrease'
    vf = f"select='isnan(prev_selected_t)+gte(t-prev_selected_t,{step})',{shape}"
    base = ["ffmpeg", "-nostdin", "-v", "error"]
    mapping = ["-map", f'0:{meta["stream"]}', "-an"]
    subprocess.run([*base, "-i", str(src), *mapping, "-vf", vf, "-fps_mode", "vfr",
                    "-frames:v", "34", "-q:v", "3", str(temp/"sample%03d.jpg")], check=True)
    if meta["duration"] > .5:
        subprocess.run([*base, "-ss", str(meta["duration"]-.2), "-i", str(src), *mapping,
                        "-vf", shape, "-frames:v", "1", str(temp/"tail.jpg")], check=True)
    files = sorted(temp.glob("*.jpg"))
    if not files:
        raise RuntimeError("无法抽帧。")
    if sys.platform == "darwin" and shutil.which("swift"):
        cmd = ["swift", str(Path(__file__).with_name("regions.swift")), *map(str, files)]
        try:
            proc = subprocess.run(cmd, capture_output=True, check=True, timeout=120)
            return "Vision", json.loads(proc.stdout)
        except (OSError, ValueError, subprocess.SubprocessError):
            print("Vision 不可用，尝试 OpenCV。", file=sys.stderr)
    return "OpenCV", cv_regions(files)


def even(n):
    return int(n/2+.5)*2


def layout(width, height, style, position, frames, ratio=None):
    factor = .312 if style.startswith("A") else .164
    preferred = ratio or min(.90, (.275 if factor > .2 else .19)*height/(width*factor))
    margin = even(.038*height)
    def geometry(scale, location):
        w = min(8192, width, max(100, even(width*scale)))
        h = even(w*factor)
        if h+2*margin >= height:
            raise ValueError("进度条过高，请缩小 --width-ratio。")
        return dict(position=location, x=even((width-w)/2),
                    y=margin if location=="top" else height-margin-h,
                    width=w, height=h, band=0)
    if position in ("top", "bottom"):
        return geometry(preferred, position)

    def clear(r):
        x, y = r["x"]/width, r["y"]/height
        right, bottom = x+r["width"]/width, y+r["height"]/height
        for items in frames:
            for item in items:
                a,b,c,d = item["rect"]
                pad = .016 if item["kind"]=="text" else .035
                if right > a-pad and x < c+pad and bottom > b-pad and y < d+pad:
                    return False
        return True

    if position=="auto" and frames:
        for scale in ([preferred] if ratio else [preferred, preferred*.86, preferred*.72]):
            for location in ("top", "bottom"):
                r = geometry(scale, location)
                if clear(r):
                    return r
    # Both sides occupied or no reliable detector. Fit the entire uncropped frame below.
    r = geometry(ratio or min(preferred, .18*height/(width*factor)), "top")
    r.update(position="band", y=even(height*.016))
    r["band"] = r["height"]+2*r["y"]
    return r


def choose(src, meta, temp, style, position, ratio):
    method, frames = "manual", []
    if position == "auto":
        try:
            method, frames = detect(src, meta, temp)
        except (ImportError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
            print(f"无法检测主体和文字，将预留独立区域。{exc}", file=sys.stderr)
            method = "unavailable"
    r = layout(meta["width"], meta["height"], style, position, frames, ratio)
    counts = Counter(item["kind"] for items in frames for item in items)
    r.update(detector=method, samples=len(frames), detections=dict(counts))
    return r
