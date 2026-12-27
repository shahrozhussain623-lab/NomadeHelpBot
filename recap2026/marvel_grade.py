"""Teal & orange blockbuster grade on the rendered recap segments.
Usage: python3 marvel_grade.py <work_dir> <audio_from.mp4> <out.mp4>
Dark clips are never darkened: they only get colour separation and a small mid lift."""
import subprocess, sys, os
W, AUD, OUT = sys.argv[1].rstrip("/") + "/", sys.argv[2], sys.argv[3]
G = W + "graded/"; os.makedirs(G, exist_ok=True)
def run(c): subprocess.run(c, check=True)
def stats(p):
    o = subprocess.run(["ffmpeg", "-i", p, "-vf", "fps=4,scale=270:-2,signalstats,metadata=print:file=-",
                        "-f", "null", "-"], capture_output=True, text=True).stdout
    def m(k):
        v = [float(l.split("=")[1]) for l in o.splitlines() if f".{k}=" in l]
        return sum(v) / len(v)
    return m("YAVG"), m("VAVG") - m("UAVG")      # brightness, warmth
def look(name, y, warm):
    curve = ("0/0 0.25/0.27 0.5/0.54 1/1" if y < 75 else "0/0 0.2/0.185 0.5/0.52 0.8/0.83 1/1")
    if name == "s000.mp4":                       # intro: keep the black clean
        cb = "colorbalance=rm=0.02:bm=-0.01"
    elif warm > 12:                              # already warm: only cool the shadows, balance skin
        cb = "colorbalance=rs=-0.08:gs=0.01:bs=0.08:rm=-0.03:bm=0.03:rh=-0.02:bh=0.03"
    else:
        cb = "colorbalance=rs=-0.07:gs=0.015:bs=0.07:rm=0.03:bm=-0.015:rh=0.025:bh=-0.02"
    vib = 0.08 if warm > 12 else 0.22
    return f"curves=all='{curve}',{cb},vibrance=intensity={vib}"
segs = [l.split("'")[1] for l in open(W + "list.txt") if l.strip()]
def one(p):
    n = os.path.basename(p); y, w = stats(p)
    run(["ffmpeg", "-v", "error", "-y", "-i", p, "-vf", look(n, y, w) + ",unsharp=5:5:0.35:5:5:0,format=yuv420p",
         "-c:v", "libx264", "-crf", "16", "-preset", "fast", G + n])
    return n, round(y), round(w)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(3) as ex:
    print(list(ex.map(one, segs)))
with open(G + "list.txt", "w") as fh:
    fh.writelines(f"file '{G}{os.path.basename(p)}'\n" for p in segs)
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", G + "list.txt", "-c", "copy", G + "joined.mp4"])
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", G + "joined.mp4"],
                         capture_output=True, text=True).stdout)
run(["ffmpeg", "-v", "error", "-y", "-i", G + "joined.mp4", "-i", AUD, "-map", "0:v", "-map", "1:a",
     "-vf", f"fade=t=in:st=0:d=0.3,fade=t=out:st={d-1.0}:d=1.0", "-c:v", "libx264", "-preset", "medium",
     "-b:v", "14M", "-maxrate", "16M", "-bufsize", "24M", "-pix_fmt", "yuv420p", "-c:a", "copy",
     "-movflags", "+faststart", OUT])
print("done", OUT, round(d, 2), len(segs))
