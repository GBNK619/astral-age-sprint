#!/usr/bin/env python3
"""Build the Astral Age pilot video and its judge sheet.

This is the program that made the video. It runs on the builder's own
machine (not in the make.fun sandbox): it screenshots the eight scene
pages, assembles them into a 60 second vertical video with a slow zoom
and crossfades, synthesises an original synth-pad soundtrack, and
extracts the eight-still sheet with exactly the kit's commands.

Outputs, both written next to this file:
  video.mp4     1080x1920, H.264 + AAC, 60 seconds, under 100 MiB
  keyframes.jpg 1004x886 sheet of 8 stills, under 1 MiB

Standard library only. Requires ffmpeg, ffprobe, awk, and a headless
Chromium binary on PATH or at the path below.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = os.path.expanduser(
    "~/.cache/ms-playwright/chromium_headless_shell-1255/"
    "chrome-headless-shell-linux64/chrome-headless-shell"
)
WIDTH, HEIGHT = 1080, 1920
FPS = 30
SHOT_FRAMES = 248          # 8.25 s of zoom per shot at 30 fps
FADE = 0.75                # crossfade seconds between shots
DURATION = 60              # final video length, seconds
SCENES = 8


def run(cmd, cwd=None, check=True):
    print("+ " + " ".join(str(c) for c in cmd), flush=True)
    result = subprocess.run(cmd, cwd=cwd, check=False)
    if check and result.returncode != 0:
        raise SystemExit("command failed (%d): %s" % (result.returncode, cmd[0]))
    return result


def screenshot_scenes(tmp):
    """Render each scene HTML to a 1080x1920 PNG with headless Chromium."""
    shots = []
    for i in range(SCENES):
        html = os.path.join(HERE, "scene-%d.html" % i)
        png = os.path.join(tmp, "shot-%d.png" % i)
        run([
            CHROME, "--headless", "--disable-gpu", "--no-sandbox",
            "--hide-scrollbars", "--screenshot=" + png,
            "--window-size=%d,%d" % (WIDTH, HEIGHT),
            "--virtual-time-budget=5000",
            "file://" + html,
        ])
        if not os.path.exists(png):
            raise SystemExit("missing screenshot: " + png)
        shots.append(png)
    return shots


def build_video(shots, tmp):
    """Assemble the 8 shots into a 60 s video with zoompan + xfade."""
    inputs = []
    for png in shots:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-i", png]
    parts = []
    for i in range(SCENES):
        parts.append(
            "[%d:v]zoompan=z='min(zoom+0.00035,1.08)':"
            "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            "d=%d:s=%dx%d:fps=%d,setpts=PTS-STARTPTS[v%d]"
            % (i, SHOT_FRAMES, WIDTH, HEIGHT, FPS, i)
        )
    seg = SHOT_FRAMES / FPS
    offset = seg - FADE
    parts.append("[v0][v1]xfade=transition=fade:duration=%.2f:offset=%.4f[x1]" % (FADE, offset))
    for i in range(1, SCENES - 1):
        offset += seg - FADE
        parts.append(
            "[x%d][v%d]xfade=transition=fade:duration=%.2f:offset=%.4f[x%d]"
            % (i, i + 1, FADE, offset, i + 1)
        )
    parts.append("[x%d]format=yuv420p[vout]" % (SCENES - 1))
    graph = ";".join(parts)
    video_only = os.path.join(tmp, "video-only.mp4")
    run([
        "ffmpeg", "-y", *inputs, "-filter_complex", graph,
        "-map", "[vout]", "-t", str(DURATION),
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-movflags", "+faststart", video_only,
    ])
    return video_only


def build_audio(tmp):
    """Synthesise the original A-minor-add9 synth pad, 60 s, AAC."""
    chord = [(110.0, 0.25), (164.81, 0.18), (246.94, 0.15), (261.63, 0.12)]
    inputs = []
    for freq, _vol in chord:
        inputs += ["-f", "lavfi", "-i",
                   "sine=frequency=%.2f:duration=%d" % (freq, DURATION)]
    vols = "".join(
        "[%d:a]volume=%.2f[a%d];" % (i, vol, i) for i, (_f, vol) in enumerate(chord)
    )
    mix = "".join("[a%d]" % i for i in range(len(chord)))
    graph = (
        vols + mix + "amix=inputs=%d:normalize=0,"
        "tremolo=f=0.1:d=0.4,"
        "afade=t=in:st=0:d=3,afade=t=out:st=56:d=4,"
        "aecho=0.8:0.7:60|90:0.3|0.2[aout]" % len(chord)
    )
    audio = os.path.join(tmp, "audio.m4a")
    run([
        "ffmpeg", "-y", *inputs, "-filter_complex", graph,
        "-map", "[aout]", "-t", str(DURATION),
        "-c:a", "aac", "-b:a", "128k", audio,
    ])
    return audio


def mux(video_only, audio, out_path):
    run([
        "ffmpeg", "-y", "-i", video_only, "-i", audio,
        "-map", "0:v", "-map", "1:a", "-c", "copy",
        "-shortest", out_path,
    ])


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams",
         "-of", "json", path],
        capture_output=True, text=True, check=True,
    )
    return json.loads(out.stdout)


def verify_video(path):
    info = probe(path)
    duration = float(info["format"]["duration"])
    if not 59.0 <= duration <= 61.0:
        raise SystemExit("bad duration: %.3f s" % duration)
    video = [s for s in info["streams"] if s["codec_type"] == "video"]
    audio = [s for s in info["streams"] if s["codec_type"] == "audio"]
    if len(video) != 1 or video[0]["codec_name"] != "h264":
        raise SystemExit("video stream is not H.264")
    if video[0]["width"] != WIDTH or video[0]["height"] != HEIGHT:
        raise SystemExit("video is not 1080x1920")
    if len(audio) != 1:
        raise SystemExit("missing audio stream")
    size = os.path.getsize(path)
    if size >= 100 * 1024 * 1024:
        raise SystemExit("video over 100 MiB: %d bytes" % size)
    print("video OK: %.3f s, 1080x1920, H.264 + %s, %d bytes"
          % (duration, audio[0]["codec_name"], size))


KEYFRAME_SCRIPT = r"""
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 video.mp4)
for i in 0 1 2 3 4 5 6 7; do
  T=$(awk -v i=$i -v d="$D" 'BEGIN { printf "%.3f", (i + 0.5) * d / 8 }')
  ffmpeg -v error -y -ss "$T" -i video.mp4 -frames:v 1 \
    -vf "scale=248:441:force_original_aspect_ratio=decrease,pad=248:441:(ow-iw)/2:(oh-ih)/2:black" still-$i.png
done
ffmpeg -v error -y -i still-%d.png -vf "tile=4x2:padding=4:color=black" -frames:v 1 -q:v 3 keyframes.jpg
"""


def build_keyframes(video_path, out_path):
    """Extract the 8-still sheet with exactly the kit's commands."""
    tmp = tempfile.mkdtemp(prefix="astral-keyframes-")
    try:
        shutil.copyfile(video_path, os.path.join(tmp, "video.mp4"))
        run(["bash", "-c", KEYFRAME_SCRIPT], cwd=tmp)
        sheet = os.path.join(tmp, "keyframes.jpg")
        size = os.path.getsize(sheet)
        if size >= 1048576:
            run([
                "ffmpeg", "-v", "error", "-y", "-i", "still-%d.png",
                "-vf", "tile=4x2:padding=4:color=black",
                "-frames:v", "1", "-q:v", "8", "keyframes.jpg",
            ], cwd=tmp)
            size = os.path.getsize(sheet)
        info = probe(sheet)
        stream = info["streams"][0]
        if stream["width"] != 1004 or stream["height"] != 886:
            raise SystemExit(
                "sheet is %dx%d, expected 1004x886"
                % (stream["width"], stream["height"]))
        if size >= 1048576:
            raise SystemExit("sheet over 1 MiB even at -q:v 8: %d bytes" % size)
        shutil.copyfile(sheet, out_path)
        print("sheet OK: 1004x886, %d bytes" % size)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    video_path = os.path.join(HERE, "video.mp4")
    sheet_path = os.path.join(HERE, "keyframes.jpg")
    tmp = tempfile.mkdtemp(prefix="astral-video-")
    try:
        shots = screenshot_scenes(tmp)
        video_only = build_video(shots, tmp)
        audio = build_audio(tmp)
        mux(video_only, audio, video_path)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    verify_video(video_path)
    build_keyframes(video_path, sheet_path)
    print(video_path)
    print(sheet_path)


if __name__ == "__main__":
    main()
