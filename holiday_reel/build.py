import subprocess, sys, os
U = "/root/.claude/uploads/2dd05a5e-7581-5778-bf95-7f278a77bd5c/"
S = "/tmp/claude-0/s/513878963660/scratchpad/"
OUT = S + "seg/"; os.makedirs(OUT, exist_ok=True)
WITH_TEXT = sys.argv[1] == "text"
NAME = sys.argv[2]

# (kind, file, src_start, start_on_timeline, end_on_timeline, speed)
B = [0.0, 2.72, 4.62, 6.46, 8.24, 10.01, 11.33, 12.54, 13.77, 14.37, 15.0,
     15.6, 16.81, 19.23, 20.48, 21.11, 22.31, 23.55, 25.5]
TOTAL = B[-1]
SONG = S + "song25.mp3"  # full song 98.8s-124.3s ("come on, don't leave me" ... "that easy babe")
segs = [
 ("v", "6e1c3d36-20260930_203956.mp4", 1.0, 1.0),     # car at night - start
 ("v", "4b005d99-20261001_010127.mp4", 0.8, 1.0),     # walking into plane
 ("v", "9e92f51c-20261001_0141392.mp4", 1.5, 1.0),    # night flight city lights
 ("v", "3e18d868-20261001_0433442.mp4", 0.6, 1.0),    # sunrise from window
 ("v", "d407c244-20261001_0629582.mp4", 1.5, 1.0),    # landing
 ("p", "ad73e222-image.webp", 0, 0),                   # Jinnah airport
 ("v", "256b0c1c-VID-20261009-WA00192.mp4", 1.5, 1.0),# street
 ("p", "ce2f594a-image.jpg", 0, 0),                    # lift selfie
 ("v", "72f29c99-VID-20261025-WA00162.mp4", 2.0, 1.0),# cards dinner
 ("v", "91cfb667-20261031_2133472.mp4", 1.0, 1.0),    # friends
 ("v", "2cb11c2e-20261031_2209192.mp4", 1.5, 1.0),    # chai
 ("v", "982deade-20261101_205721.mp4", 1.59, 1.0),    # family, ends while he is still sitting
 ("v", "eb63767f-VID-20261109-WA0050.mp4", 4.4, 1.0), # boys, camera pan
 ("v", "9486ca70-VID-20261109-WA00522.mp4", 1.0, 1.0),# cricket
 ("v", "0232d0b4-VID-20261109-WA0057.mp4", 3.0, 1.0), # room laughs
 ("p", "1ebe8b3f-image.jpg", 0, 0),                    # farewell family selfie
 ("v", "51bcb971-20261113_070240.mp4", 1.0, 1.0),     # flight back, wing
 ("v", "66a93a76-20261113_0725333.mp4", 2.0, 0.6),    # clouds - ending (slow)
]
assert len(segs) == len(B) - 1

# Adaptive Snyder-ish tone: only bright clips get mild darkening; dark/night clips stay as they are.
def luma(path):
    out = subprocess.run(["ffmpeg", "-i", path, "-vf", "fps=2,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-",
                          "-f", "null", "-"], capture_output=True, text=True).stdout
    v = [float(l.split("=")[1]) for l in out.splitlines() if "YAVG" in l]
    return sum(v) / len(v)
def grade(y):
    if y < 95:   # already dark / night: no darkening, just a slightly cooler, muted tone
        return "eq=saturation=0.85,colorbalance=bs=0.03:bm=0.02"
    if y < 112:  # medium: very light
        return ("eq=contrast=1.04:brightness=-0.015:saturation=0.78,"
                "colorbalance=bs=0.04:bm=0.02:rh=0.02,vignette=PI/6")
    return ("eq=contrast=1.08:brightness=-0.035:saturation=0.70,"   # bright: mild steel tone
            "colorbalance=rs=-0.03:bs=0.05:bm=0.02:rh=0.03:bh=-0.02,vignette=PI/5")
FPS = 30
files = []
for i, (k, f, ss, sp) in enumerate(segs):
    d = round(B[i+1] - B[i], 3)
    o = f"{OUT}{i:02d}.mp4"; files.append(o)
    zoom = f"scale=w='trunc(1080*(1+0.07*t/{d})/2)*2':h=-2:eval=frame,crop=1080:1920"
    if k == "v":
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", U + f],
                                   capture_output=True, text=True).stdout)
        if d * sp > dur - 0.15:          # clip too short for the longer slot: slow it down a little
            sp = (dur - 0.15) / d
        ss = max(0.0, min(ss, dur - d * sp - 0.1))
        srcd = d * sp
        vf = (f"setpts=PTS-STARTPTS,setpts=PTS/{sp},fps={FPS},"
              f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
              f"{zoom},{grade(luma(U + f))},noise=alls=5:allf=t,setsar=1,format=yuv420p")
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(srcd + 0.1), "-i", U + f,
               "-vf", vf, "-t", str(d), "-an", "-r", str(FPS), "-c:v", "libx264", "-crf", "16", "-preset", "fast", o]
    else:
        # photo: blurred fill background + photo fit to width, slow push-in
        fc = (f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3[bg];"
              f"[0:v]scale=1080:1920:force_original_aspect_ratio=decrease[fg];"
              f"[bg][fg]overlay=(W-w)/2:(H-h)/2,fps={FPS},{zoom},setsar=1,format=yuv420p[v]")
        cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(d + 0.1), "-i", U + f,
               "-filter_complex", fc, "-map", "[v]", "-t", str(d), "-r", str(FPS),
               "-c:v", "libx264", "-crf", "16", "-preset", "fast", o]
    subprocess.run(cmd, check=True)

with open(OUT + "list.txt", "w") as fh:
    for o in files: fh.write(f"file '{o}'\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", OUT + "list.txt",
                "-c", "copy", OUT + "joined.mp4"], check=True)

FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraLight.otf"
def txt(t, a, b, y="h*0.80", size=54):
    fade = f"if(lt(t,{a}+0.4),(t-{a})/0.4,if(gt(t,{b}-0.4),({b}-t)/0.4,1))"
    return (f"drawtext=fontfile={FONT}:text='{t}':fontsize={size}:fontcolor=white:"
            f"x=(w-text_w)/2:y={y}:alpha='{fade}':enable='between(t,{a},{b})':"
            f"shadowcolor=black@0.6:shadowx=0:shadowy=2")

post = [
        # quick white-ish flash on the drop, fade from / to black
        "fade=t=in:st=0:d=0.6", f"fade=t=out:st={TOTAL-0.9}:d=0.9"]
if WITH_TEXT:
    post += [txt("k u c h   c h h u t t i y a a n . . .", 0.3, 1.8),
             txt("y a a d e i n   b a n   j a a t i   h a i n", 3.2, 4.6),
             txt("p o h a n c h   g a y e", 7.25, 8.05),
             txt("p h i r   m i l e n g e", 16.6, 17.9, y="h*0.47", size=62)]
vf = ",".join(post)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT + "joined.mp4", "-i", SONG,
                "-vf", vf, "-af", f"afade=t=out:st={TOTAL-1.2}:d=1.2", "-map", "0:v", "-map", "1:a",
                "-t", str(TOTAL), "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", S + NAME], check=True)
print("done", NAME)
