"""Time-aligned transcript handling and extractive chapter suggestions."""
from collections import Counter
import html
import math
import re

STAMP = r"(\d{1,3}):(\d{2}):(\d{2})[,.](\d{1,3})"
RANGE = re.compile(r"^" + STAMP + r"\s*-->\s*" + STAMP)
CUE = re.compile(
    r"^(?:第[一二三四五六七八九十两0-9]+(?:个步骤|部分|个方法|个技巧|个问题|步|章|节|段|点|招|项|种)"
    r"|第[一二三四五六七八九十0-9]+(?=[，,、：:\s])|[一二三四五六七八九]是"
    r"|首先|接下来|接着[，,]|然后[，,]|最后(?:一步|一点|一部分)?|总结(?:一下)?|小结|注意事项"
    r"|step\s+(?:\d+|one|two|three|four|five|six|seven|eight)\b|(?:first|next|finally|in summary)\b)"
    r"[\s，,。.!！、:：\-]*", re.I)
ENDING = re.compile(r"[。！？.!?；;]$")
CLEAN = re.compile(r"[^\w\u3400-\u9fff]+")
FILLER = re.compile(r"^(?:(?:我们|咱们|大家|现在|这里|今天|可以|需要|先来|来说说|来看一下|来看看|来讲讲|就是|要|请|如何|怎么|是|把|先|再|来|去)\s*)+")


def seconds(groups):
    h, m, s, ms = groups
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, "0")) / 1000


def normalize(rows, duration, offset=0):
    """Drop empty and out-of-range captions without shifting later timestamps."""
    result = []
    for start, end, text in rows:
        start, end = max(0., start + offset), min(duration, end + offset)
        text = re.sub(r"\s+", " ", text).strip()
        if end > start and CLEAN.sub("", text):
            result.append((round(start, 3), round(end, 3), text))
    return sorted(result, key=lambda row: row[0])


def parse_srt(data, duration, offset=0):
    rows = []
    for block in re.split(r"\n\s*\n", data.replace("\r", "").lstrip("\ufeff")):
        lines = block.strip().splitlines()
        for i, line in enumerate(lines):
            match = RANGE.match(line.strip())
            if not match:
                continue
            body = " ".join(lines[i+1:])
            body = re.sub(r"<[^>]*>|\{\\[^}]*\}", "", body)
            rows.append((seconds(match.groups()[:4]), seconds(match.groups()[4:]), html.unescape(body)))
            break
    return normalize(rows, duration, offset)


def timestamp(t):
    minutes, ms = divmod(round(t * 1000), 60000)
    return f"{minutes//60:02}:{minutes%60:02}:{ms//1000:02},{ms%1000:03}"


def write_srt(rows):
    return "\n".join(f"{i}\n{timestamp(s)} --> {timestamp(e)}\n{text}\n"
                     for i, (s, e, text) in enumerate(rows, 1))


def sentences(words, duration, offset=0):
    rows, text, start, end = [], "", 0., 0.
    for i, (a, b, token) in enumerate(words):
        # Whisper may omit punctuation between two numbered steps.
        cue = token.lstrip().startswith(("第", "最", "首", "接")) and CUE.match(
            "".join(v[2] for v in words[i:i+7]).lstrip())
        if text and (a-end >= .65 or ENDING.search(text.rstrip()) or
                     (cue and (a-end >= .14 or text[-1] in "，,、")) or
                     (a-start >= 5 and (a-end >= .18 or text[-1] in ",，")) or a-start >= 9):
            rows.append((start, end, text))
            text = ""
        if not text:
            start = a
        text += token
        end = b
    if text:
        rows.append((start, end, text))
    if len(rows) == 1 and len(words) > 1:
        # Keep a real word timestamp when Whisper merges short clauses.
        midpoint = (words[0][0] + words[-1][1]) / 2
        breaks = [i for i in range(1, len(words))
                  if words[i-1][2].rstrip().endswith((",", "，", "﹑", "、", ";", "；", "。", "."))]
        if breaks:
            k = min(breaks, key=lambda i: abs(words[i][0] - midpoint))
            rows = [(part[0][0], part[-1][1], "".join(w[2] for w in part))
                    for part in (words[:k], words[k:])]
    return normalize(rows, duration, offset)


def validate(items, duration):
    if not isinstance(items, list) or not 1 <= len(items) <= 8:
        raise ValueError("章节表需要 1–8 个 {start, title} 对象。")
    result = []
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("章节表格式错误。")
        t, name = item.get("start"), item.get("title")
        if type(t) not in (float, int) or not math.isfinite(t) or not 0 <= t < duration:
            raise ValueError("章节起点必须是小于视频时长的非负秒数。")
        if (not result and t != 0) or (result and t <= result[-1]["start"]):
            raise ValueError("第一章从 0 秒开始，之后的起点必须严格递增。")
        if not isinstance(name, str) or not name.strip() or len(name.splitlines()) != 1 or "\n" in name or "\r" in name:
            raise ValueError("每章需要非空的单行标题。")
        result.append({"start": t, "title": name.strip()})
    return result


def terms(text):
    tokens = re.findall(r"[\u3400-\u9fff]+|[a-z0-9]+", text.lower())
    return Counter(t for w in tokens for t in
                   ([w] if w.isascii() else [w[i:i+2] for i in range(len(w)-1)]))


def novelty(left, right):
    a, b = terms(left), terms(right)
    total = math.sqrt(sum(x*x for x in a.values()) * sum(x*x for x in b.values()))
    return 1 - sum(a[x]*b[x] for x in a.keys() & b.keys()) / total if total else 0


def title_for(texts, index, intro):
    if intro:
        return "开场"
    whole = "".join(texts)
    cue = CUE.match(whole)
    body = whole[cue.end():] if cue else texts[0]
    if cue and cue[0].startswith(("总结", "小结", "注意事项")):
        return "注意事项" if "注意" in cue[0] else "总结"
    phrases = re.split(r"[,，﹑:：;；。！？!?、.]", body)
    for phrase in phrases:
        phrase = FILLER.sub("", phrase.strip())
        if len(phrase) < 2:
            continue
        if re.search(r"[\u3400-\u9fff]", phrase):
            clean = CLEAN.sub("", phrase)
            if 2 <= len(clean) <= 7:
                return clean
            break
        return " ".join(phrase.split()[:3])[:24].strip()
    # Prefer a short phrase shared by several clauses over cutting a word in half.
    counts = terms(whole)
    repeated = [word for word, n in counts.most_common() if n > 1 and
                word not in {"这个", "一个", "我们", "然后", "可以", "就是", "一下", "时候", "这样", "大家"}]
    if repeated:
        return repeated[0]
    if cue:
        label = re.sub(r"[\W_]+", "", cue[0])
        if label.startswith("第"):
            return label
        if label.startswith("最后"):
            return "收尾"
    return f"第{index+1}段"


def suggest(rows, duration, limit=5):
    if not rows:
        return [{"start": 0, "title": "进度"}]
    # Prioritize explicit steps. Otherwise use actual pauses and topic breaks.
    gaps = [max(0, rows[i][0] - rows[i-1][1]) for i in range(1, len(rows))]
    explicit, other = [], []
    for i, gap in enumerate(gaps, 1):
        t, _, line = rows[i]
        if t < 1.6 or duration-t < 1.0:
            continue
        marker = CUE.match(line)
        if marker and not marker[0].startswith(("然后", "接着")):
            explicit.append((5 + 2*marker[0].startswith("第") + min(gap, 1), i))
        else:
            left = "".join(x[2] for x in rows[max(i-3, 0):i])
            right = "".join(x[2] for x in rows[i:i+3])
            score = min(gap*2, 2) + novelty(left, right) + .5*bool(ENDING.search(rows[i-1][2])) + bool(marker)
            other.append((score, i))
    selected = [0]
    def choose(candidates, count, spacing):
        for score, i in sorted(candidates, key=lambda v: -v[0]):
            if len(selected) >= count:
                break
            if all(abs(rows[i][0] - (rows[j][0] if j else 0)) >= spacing for j in selected):
                selected.append(i)
    choose(explicit, limit, 1.6)
    if len(selected) <= 2:
        target = min(limit, 1 + int(duration // 14), max(1, len(rows)//2))
        choose(other, target, max(4, duration / (target * 2)))
    if len(selected) == 1 and limit > 1:
        middle = (rows[0][0] + rows[-1][1]) / 2
        candidates = [i for i in range(1, len(rows)) if 0 < rows[i][0] < duration]
        if candidates:
            selected.append(min(candidates, key=lambda i: abs(rows[i][0] - middle)))
        else:
            # A single utterance has no topic boundary. Label playback phases honestly.
            split = middle if 0 < middle < duration else duration / 2
            return [{"start": 0, "title": "前半段"}, {"start": split, "title": "后半段"}]
    selected.sort()
    result, used = [], set()
    for k, i in enumerate(selected):
        end = selected[k+1] if k+1 < len(selected) else len(rows)
        intro = k == 0 and len(selected)>1 and not CUE.match(rows[0][2]) and (
            rows[end][0] <= min(12, duration*.35) or re.search(r"开场|大家好|今天|[？?]", rows[0][2]))
        name = title_for([r[2] for r in rows[i:end]], k, intro)
        if name in used:
            name = f"第{k+1}段"
        used.add(name)
        result.append({"start": rows[i][0] if k else 0, "title": name})
    return validate(result, duration)
