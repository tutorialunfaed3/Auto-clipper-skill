#!/usr/bin/env python3
"""Download a YouTube video and transcribe it with word timestamps.

Usage: transcribe.py <youtube_url> <work_dir>
Outputs in work_dir: video.mp4, audio.wav, transcript.json, transcript.txt
"""
import json
import os
import subprocess
import sys

import shutil
YTDLP = shutil.which("yt-dlp") or os.path.expanduser("~/workspace/tools/clipper-venv/bin/yt-dlp")


def run(cmd):
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def main():
    url, work = sys.argv[1], sys.argv[2]
    os.makedirs(work, exist_ok=True)
    video = os.path.join(work, "video.mp4")
    audio = os.path.join(work, "audio.wav")

    if not os.path.exists(video):
        run([YTDLP,
             "-f", "bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[height<=720][ext=mp4]/b",
             "--merge-output-format", "mp4",
             "-o", video, url])
    if not os.path.exists(audio):
        run(["ffmpeg", "-y", "-i", video, "-vn", "-ac", "1", "-ar", "16000", audio])

    from faster_whisper import WhisperModel
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segments, info = model.transcribe(audio, word_timestamps=True, vad_filter=True)

    out = {"language": info.language, "duration": info.duration, "segments": []}
    lines = []
    for seg in segments:
        words = [{"start": round(w.start, 2), "end": round(w.end, 2), "word": w.word}
                 for w in (seg.words or [])]
        out["segments"].append({
            "start": round(seg.start, 2), "end": round(seg.end, 2),
            "text": seg.text.strip(), "words": words,
        })
        lines.append(f"[{seg.start:07.2f} - {seg.end:07.2f}] {seg.text.strip()}")

    with open(os.path.join(work, "transcript.json"), "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    with open(os.path.join(work, "transcript.txt"), "w") as f:
        f.write("\n".join(lines))
    print(f"OK language={info.language} duration={info.duration:.0f}s segments={len(out['segments'])}")


if __name__ == "__main__":
    main()
