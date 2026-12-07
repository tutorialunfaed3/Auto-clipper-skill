#!/usr/bin/env python3
"""Cut one vertical clip with burned word-group captions.

Usage: make_clip.py <work_dir> <clip_spec.json> <out.mp4>
clip_spec.json: {"start": 12.3, "end": 45.0, "title": "Judul hook"}
Captions are built from transcript.json words inside [start, end],
grouped 3-4 words at a time, burned bottom-center in bold yellow.
Video is padded to 9:16 (1080x1920) with a blurred background.
"""
import json
import os
import subprocess
import sys


def ass_time(t):
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def build_ass(words, start, title, path):
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,DejaVu Sans,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,4,2,2,60,60,420,1
Style: Title,DejaVu Sans,72,&H0000FFFF,&H0000FFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,5,2,8,60,60,120,1
Style: Credit,DejaVu Sans,34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,2,1,2,40,40,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    events.append(f"Dialogue: 0,{ass_time(0)},{ass_time(9999)},Credit,,0,0,0,,skill github by: abdmurad")
    if title:
        events.append(f"Dialogue: 0,{ass_time(0)},{ass_time(3.0)},Title,,0,0,0,,{title.upper()}")
    for i in range(0, len(words), 3):
        grp = words[i:i + 3]
        s = max(0.0, grp[0]["start"] - start)
        e = max(s + 0.3, grp[-1]["end"] - start)
        text = "".join(w["word"] for w in grp).strip().upper()
        if text:
            events.append(f"Dialogue: 0,{ass_time(s)},{ass_time(e)},Cap,,0,0,0,,{text}")
    with open(path, "w") as f:
        f.write(header + "\n".join(events) + "\n")


def main():
    work, spec_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
    spec = json.load(open(spec_path))
    start, end = float(spec["start"]), float(spec["end"])
    title = spec.get("title", "")

    tr = json.load(open(os.path.join(work, "transcript.json")))
    words = [w for seg in tr["segments"] for w in seg["words"]
             if w["end"] > start and w["start"] < end]
    ass = os.path.join(work, "clip.ass")
    build_ass(words, start, title, ass)

    vf = ("[0:v]split[a][b];"
          "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20:5[bg];"
          "[b]scale=1080:-2[fg];"
          "[bg][fg]overlay=(W-w)/2:(H-h)/2,subtitles=" + ass.replace(":", "\\:") + "[v]")
    cmd = ["ffmpeg", "-y", "-ss", str(start), "-to", str(end),
           "-i", os.path.join(work, "video.mp4"),
           "-filter_complex", vf, "-map", "[v]", "-map", "0:a",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out]
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)
    print("OK", out)


if __name__ == "__main__":
    main()
