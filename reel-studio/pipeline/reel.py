#!/usr/bin/env python3
"""Reel Studio pipeline — runs in the CLOUD container, never on the laptop.

Two stages, with Claude doing the creative planning in between:

  1. assemble  : numbered clips (1,2,3...) -> 1080x1920 30fps, pauses removed,
                 joined in order.            -> work/assembled.mp4 + work/cuts.json
  2. render    : assembled.mp4 + edit.json (zooms, b-roll, captions, SFX, music,
                 titles) -> final reel.      -> out/<name>.mp4

Usage:
  python reel.py assemble <clips_dir> <work_dir> [--style style.json]
  python reel.py render   <work_dir> <edit.json> <out.mp4> [--style style.json]
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import build_ass  # noqa: E402

VIDEO_EXT = (".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi")
FMT = "reel"
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".webp")
W, H, FPS = 1080, 1920, 30  # changed by set_format()
FORMATS = {"reel": (1080, 1920), "short": (1080, 1920), "youtube": (1920, 1080)}


def set_format(name):
    global W, H
    W, H = FORMATS[name]


def run(cmd):
    print("+", " ".join(cmd[:6]), "..." if len(cmd) > 6 else "", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-4000:])
        raise SystemExit(f"command failed: {cmd[0]}")
    return r


def duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", path])
    return float(r.stdout.strip())


def has_audio(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "a",
             "-show_entries", "stream=index", "-of", "csv=p=0", path])
    return bool(r.stdout.strip())


def load_style(path):
    with open(path or os.path.join(HERE, "..", "style.json")) as f:
        return json.load(f)


def _num(name):
    m = re.search(r"\d+", name)
    return int(m.group()) if m else None


def numbered_files(folder, exts):
    """Files of the given types, sorted by the first number in the name (1, 2, 10...)."""
    if not os.path.isdir(folder):
        return []
    items = []
    for name in os.listdir(folder):
        if name.startswith(".") or not name.lower().endswith(exts):
            continue
        n = _num(name)
        items.append((n if n is not None else 10**9, name.lower(), name))
    items.sort()
    return [os.path.join(folder, n) for _, _, n in items]


def speech_segments(path, total, cfg):
    """Keep-segments of a clip after removing pauses longer than min_pause."""
    if not cfg.get("enabled", True) or not has_audio(path):
        return [(0.0, total)]
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", path, "-af",
         f"silencedetect=noise={cfg['noise_db']}dB:d={cfg['min_pause']}",
         "-f", "null", "-"], capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    pad = cfg["pad"]
    keep, cur = [], 0.0
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else total
        seg_end = min(total, s + pad)
        if seg_end - cur > 0.05:
            keep.append((cur, seg_end))
        cur = max(0.0, e - pad)
    if total - cur > 0.05:
        keep.append((cur, total))
    return keep or [(0.0, total)]


def assemble(clips_dir, work, style):
    os.makedirs(work, exist_ok=True)
    clips = numbered_files(clips_dir, VIDEO_EXT)
    shots = numbered_files(clips_dir, IMAGE_EXT)
    if not clips:
        print(json.dumps({"status": "NO_CONTENT", "folder": clips_dir,
                          "screenshots": len(shots),
                          "message": "No videos available in this folder."}))
        raise SystemExit(2)
    parts, cuts, t = [], [], 0.0
    for i, clip in enumerate(clips):
        total = duration(clip)
        keep = speech_segments(clip, total, style["silence"])
        sel = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in keep)
        vf = (f"select='{sel}',setpts=N/FRAME_RATE/TB,"
              f"scale={W}:{H}:force_original_aspect_ratio=increase,"
              f"crop={W}:{H},setsar=1,fps={FPS},format=yuv420p")
        out = os.path.join(work, f"part_{i:03d}.mp4")
        cmd = ["ffmpeg", "-y", "-hide_banner", "-i", clip]
        if has_audio(clip):
            af = f"aselect='{sel}',asetpts=N/SR/TB,aresample=48000"
            cmd += ["-vf", vf, "-af", af]
        else:  # silent clip: add a silent track so concat works
            cmd = ["ffmpeg", "-y", "-hide_banner", "-i", clip, "-f", "lavfi",
                   "-i", "anullsrc=r=48000:cl=stereo", "-vf", vf, "-shortest"]
        cmd += ["-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                "-c:a", "aac", "-ar", "48000", "-ac", "2", out]
        run(cmd)
        d = duration(out)
        cuts.append({"clip": os.path.basename(clip),
                     "number": _num(os.path.basename(clip)), "start": round(t, 3),
                     "end": round(t + d, 3),
                     "removed_pause_sec": round(total - sum(b - a for a, b in keep), 2)})
        t += d
        parts.append(out)
    listfile = os.path.join(work, "parts.txt")
    with open(listfile, "w") as f:
        f.writelines(f"file '{os.path.abspath(p)}'\n" for p in parts)
    run(["ffmpeg", "-y", "-hide_banner", "-f", "concat", "-safe", "0", "-i", listfile,
         "-c", "copy", os.path.join(work, "assembled.mp4")])
    run(["ffmpeg", "-y", "-hide_banner", "-i", os.path.join(work, "assembled.mp4"),
         "-vn", "-ac", "1", "-ar", "16000", os.path.join(work, "audio16k.wav")])
    with open(os.path.join(work, "cuts.json"), "w") as f:
        json.dump({"duration": round(t, 3), "format": FMT, "clips": cuts,
                   "screenshots": [{"file": os.path.abspath(x),
                                    "number": _num(os.path.basename(x))} for x in shots]},
                  f, indent=2)
    print(json.dumps({"assembled": os.path.join(work, "assembled.mp4"),
                      "duration": round(t, 2), "clips": len(cuts)}))


def zoom_expr(zooms, ramp):
    """Smooth punch-in factor z(t) built from [{start,end,scale}]."""
    terms = []
    for z in zooms:
        a, b, s = z["start"], z["end"], z.get("scale", 1.12)
        r = min(ramp, (b - a) / 2)
        terms.append(f"{s - 1:.4f}*clip((t-{a})/{r},0,1)*clip(({b}-t)/{r},0,1)")
    return "1+" + "+".join(terms) if terms else "1"


def render(work, edit_path, out, style):
    with open(edit_path) as f:
        edit = json.load(f)
    with open(os.path.join(work, "cuts.json")) as f:
        fmt = json.load(f).get("format", "reel")
    set_format(fmt)
    cap = {**style["captions"], **style.get("format_overrides", {}).get(fmt, {}),
           "play_w": W, "play_h": H}
    base = os.path.join(work, "assembled.mp4")
    total = duration(base)
    inputs = ["-i", base]
    fc, n = [], 1

    # zoom in / zoom out (punch-ins)
    z = zoom_expr(edit.get("zooms", []), style["zoom"]["ramp_sec"])
    en = style.get("enhance", {})
    look = (f"eq=contrast={en.get('contrast', 1.05)}:saturation={en.get('saturation', 1.12)}"
            f":brightness={en.get('brightness', 0.01)},unsharp=5:5:{en.get('sharpen', 0.4)},"
            if en.get("video", True) else "")
    fc.append(f"[0:v]{look}scale=w='trunc(iw*({z})/2)*2':h='trunc(ih*({z})/2)*2':eval=frame,"
              f"crop={W}:{H},setsar=1[v0]")
    last = "v0"

    # b-roll (video or image), full-screen, placed on the timeline
    for i, b in enumerate(edit.get("broll", [])):
        a, e, src = b["start"], b["end"], b["file"]
        if src.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            inputs += ["-loop", "1", "-t", f"{e - a:.3f}", "-i", src]
            kb = (f"zoompan=z='min(zoom+0.0012,1.15)':d=1:s={W}x{H}:fps={FPS},")
        else:
            inputs += ["-ss", str(b.get("from", 0)), "-t", f"{e - a:.3f}", "-i", src]
            kb = ""
        fc.append(f"[{n}:v]scale={W}:{H}:force_original_aspect_ratio=increase,"
                  f"crop={W}:{H},{kb}fps={FPS},format=yuva420p,"
                  f"fade=t=in:st=0:d=0.15:alpha=1,setpts=PTS-STARTPTS+{a}/TB[b{i}]")
        fc.append(f"[{last}][b{i}]overlay=eof_action=pass:"
                  f"enable='between(t,{a},{e})'[vb{i}]")
        last, n = f"vb{i}", n + 1

    # screenshot pop-ups over the talking video (voice keeps playing)
    for i, o in enumerate(edit.get("overlays", [])):
        a, e = o["start"], o["end"]
        inputs += ["-loop", "1", "-t", f"{e - a:.3f}", "-i", o["file"]]
        mw = o.get("max_w", int(W * 0.87))
        mh = o.get("max_h", int(H * 0.52) if H > W else int(H * 0.72))
        fc.append(f"[{n}:v]scale={mw}:{mh}:force_original_aspect_ratio=decrease,"
                  f"pad=iw+16:ih+16:8:8:white,fps={FPS},format=yuva420p,"
                  f"fade=t=in:st=0:d=0.18:alpha=1,"
                  f"fade=t=out:st={max(0, e - a - 0.18):.3f}:d=0.18:alpha=1,"
                  f"setpts=PTS-STARTPTS+{a}/TB[o{i}]")
        fc.append(f"[{last}][o{i}]overlay=x=(W-w)/2:y={o.get('y', int(H * 0.094) if H > W else int(H * 0.08))}:eof_action=pass:"
                  f"enable='between(t,{a},{e})'[vo{i}]")
        last, n = f"vo{i}", n + 1

    # captions + titles (ASS, animated word highlight)
    ass = os.path.join(work, "captions.ass")
    build_ass(edit.get("captions", []), edit.get("titles", []), cap, ass)
    fc.append(f"[{last}]ass='{ass}'[vout]")

    # audio: voice + SFX + music
    clean = ("highpass=f=80,afftdn=nf=-25,deesser,"
             "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,"
             if en.get("voice", True) else "")
    amix = [f"[0:a]{clean}loudnorm=I=-14:TP=-1.5:LRA=11[voice]"]
    mixins = ["[voice]"]
    for i, s in enumerate(edit.get("sfx", [])):
        inputs += ["-i", s["file"]]
        ms = int(s["at"] * 1000)
        amix.append(f"[{n}:a]volume={s.get('gain_db', -10)}dB,"
                    f"adelay={ms}|{ms},aresample=48000[s{i}]")
        mixins.append(f"[s{i}]")
        n += 1
    m = edit.get("music")
    if m:
        inputs += ["-stream_loop", "-1", "-i", m["file"]]
        amix.append(f"[{n}:a]volume={m.get('gain_db', -22)}dB,atrim=0:{total:.3f},"
                    f"afade=t=out:st={max(0, total - 1.5):.3f}:d=1.5,aresample=48000[mus]")
        mixins.append("[mus]")
        n += 1
    amix.append(f"{''.join(mixins)}amix=inputs={len(mixins)}:normalize=0:"
                f"duration=first,alimiter=limit=0.95[aout]")
    fc += amix

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    run(["ffmpeg", "-y", "-hide_banner", *inputs, "-filter_complex", ";".join(fc),
         "-map", "[vout]", "-map", "[aout]", "-t", f"{total:.3f}",
         "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "19",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart", out])
    print(json.dumps({"final": out, "duration": round(duration(out), 2)}))


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("assemble")
    a.add_argument("clips_dir")
    a.add_argument("work_dir")
    a.add_argument("--style")
    a.add_argument("--format", choices=list(FORMATS), default="reel",
                   help="reel/short = 1080x1920, youtube = 1920x1080")
    r = sub.add_parser("render")
    r.add_argument("work_dir")
    r.add_argument("edit_json")
    r.add_argument("out")
    r.add_argument("--style")
    args = p.parse_args()
    style = load_style(args.style)
    if args.cmd == "assemble":
        global FMT
        FMT = args.format
        set_format(FMT)
        assemble(args.clips_dir, args.work_dir, style)
    else:
        render(args.work_dir, args.edit_json, args.out, style)


if __name__ == "__main__":
    main()
