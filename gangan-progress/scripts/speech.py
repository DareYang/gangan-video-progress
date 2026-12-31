"""Local Whisper worker. Can run in a different Python environment from Playwright."""
import argparse
import json
from pathlib import Path
import sys


def recognize(wav, model_name, language, offline):
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError("请在识别环境中安装 faster-whisper，或用 --srt 指定已有字幕。") from exc

    # Try the user's cache first, including when networking is available.
    try:
        model = WhisperModel(model_name, device="cpu", compute_type="int8", local_files_only=True)
    except (OSError, ValueError, RuntimeError) as exc:
        if offline or Path(model_name).is_dir():
            raise RuntimeError("找不到可用的本地模型，请用 --model 指定含 model.bin 的目录。") from exc
        print("首次使用该语音模型，正在下载模型权重…", file=sys.stderr)
        model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        str(wav), language=None if language == "auto" else language,
        beam_size=3, word_timestamps=True, condition_on_previous_text=False,
        vad_filter=True, vad_parameters={"min_silence_duration_ms": 550},
        initial_prompt="以下是简体中文的口播内容，请使用标点符号。" if language == "zh" else None,
    )
    words = []
    for s in segments:
        if s.no_speech_prob > .75 and s.avg_logprob < -.8:
            continue
        if s.words:
            words.extend([w.start, w.end, w.word] for w in s.words)
        elif s.text.strip():
            words.append([s.start, s.end, s.text])
    return {"language": info.language, "words": words}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("wav", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--model", default="small")
    p.add_argument("--language", default="zh")
    p.add_argument("--offline", action="store_true")
    a = p.parse_args()
    try:
        result = recognize(a.wav, a.model, a.language, a.offline)
        a.output.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    except Exception as exc:
        sys.exit(f"语音识别失败，{exc}")
