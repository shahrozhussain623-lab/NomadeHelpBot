"""2026 recap reel: Makkah -> Madina -> trip moments -> plane window sunset.
Usage: python3 build_recap.py <media_dir> <work_dir> <out.mp4>
Fast cuts (0.5 s grid) like the reference recap reels, vivid colours, a "2026" intro
with the Makkah clip inside the digits, and a soft pure-tone melody (no song, no nasheed).
"""
import subprocess, sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

M, W, OUT = sys.argv[1].rstrip("/") + "/", sys.argv[2].rstrip("/") + "/", sys.argv[3]
os.makedirs(W, exist_ok=True)
FPS, WD, HT = 30, 1080, 1920
BEAT = 0.5

# (file, start_in_source or None=middle, beats, speed)
SHOTS = [
    ("1000011920.mp4", 1.0, 3, 1.0),   # Makkah - Kaaba (first)
    ("1000011705.jpg", None, 2, 1),    # Makkah clock tower photo
    ("1000011698.jpg", None, 3, 1),    # road sign to Masjid Nabawi (longer)
    ("1000011919.mp4", 0.8, 3, 1.0),   # Madina - Masjid Nabawi (second)
    ("1000011917.mp4", 2.0, 2, 1.0),   # Nabawi gold grill
    ("1000011670.mp4", None, 1, 1.0),
    ("1000011932.mp4", None, 1, 1.0),  # tunnel drive
    ("1000011933.mp4", None, 2, 1.0),  # celebration in mall
    ("1000011659.mp4", None, 1, 1.0),  # museum
    ("1000011658.mp4", None, 1, 1.0),
    ("1000011697.jpg", None, 1, 1),    # mural
    ("1000011699.jpg", None, 2, 1),    # Qiddiya cliffs
    ("1000012865.mp4", None, 1, 1.0),  # Six Flags sign
    ("1000012866.mp4", None, 1, 1.0),
    ("1000012869.mp4", None, 1, 1.0),  # tent globe
    ("1000011702.jpg", None, 1, 1),
    ("1000012867.mp4", None, 1, 1.0),
    ("1000012870.mp4", None, 1, 1.0),
    ("1000011700.jpg", None, 1, 1),    # fountain
    ("1000011706.jpg", None, 2, 1),    # I love Aquarabia
    ("1000012864.mp4", None, 1, 1.0),
    ("1000012862.mp4", None, 1, 1.0),  # water slide
    ("1000011921.mp4", None, 1, 1.0),
    ("1000011922.mp4", None, 1, 1.0),
    ("1000012863.mp4", None, 1, 1.0),
    ("1000011923.mp4", None, 1, 1.0),
    ("1000012902.mp4", None, 1, 1.0),  # turf
    ("1000012920.mp4", None, 1, 1.0),
    ("1000012904.mp4", None, 1, 1.0),
    ("1000011929.mp4", None, 1, 1.0),  # food
    ("1000011928.mp4", None, 1, 1.0),
    ("1000011927.mp4", None, 1, 1.0),  # family cards
    ("1000011710.mp4", None, 2, 1.0),  # family room
    ("1000011709.jpg", None, 2, 1),    # family selfie
    ("1000013936.jpg", None, 2, 1),    # lift selfie
    ("1000012903.mp4", None, 2, 1.0),  # goodbye hug
    ("1000011924.mp4", None, 1, 1.0),  # airport
    ("1000011931.mp4", None, 2, 1.0),  # night city from plane
    ("1000011925.mp4", None, 2, 1.0),  # clouds
    ("1000011926.mp4", 0.0, 6, 0.45), # END: sun from the window seat (slow)
]
import random
_names = [x[0] for x in SHOTS]
_a, _b = _names.index("1000011670.mp4"), _names.index("1000013936.jpg") + 1
_mid = SHOTS[_a:_b]
random.Random(int(os.environ.get("SEED", "2026"))).shuffle(_mid)
for _ in range(50):  # avoid two photos back to back
    bad = [i for i in range(1, len(_mid)) if _mid[i][0].endswith(".jpg") and _mid[i-1][0].endswith(".jpg")]
    if not bad: break
    i = bad[0]; j = random.Random(i).randrange(len(_mid)); _mid[i], _mid[j] = _mid[j], _mid[i]
SHOTS = SHOTS[:_a] + _mid + SHOTS[_b:]
_drop = set(x for x in os.environ.get("DROP", "").split(",") if x)
SHOTS = [x for x in SHOTS if x[0].split(".")[0] not in _drop]
SONG = os.environ.get("SONG")          # optional real song as background
if SONG and os.environ.get("BEATS"):     # cut on the real beat times of the track
    _bt = [x for x in json.load(open(os.environ["BEATS"])) if x > 0.2]
    snap = lambda x: round(x * FPS) / FPS
    k = min(range(len(_bt)), key=lambda i: abs(_bt[i] - 2.8))
    INTRO, new = snap(_bt[k]), []
    for f, ss, b, sp in SHOTS:
        e_ = min(k + b, len(_bt) - 1)
        new.append((f, ss, snap(_bt[e_]) - snap(_bt[k]), sp)); k = e_
    SHOTS, BEAT = new, 1.0
elif SONG:
    UNIT = float(os.environ.get("UNIT", "0.3517"))   # half a beat of the song
    SHOTS = [(f, ss, max(2, round(b * BEAT / UNIT)), sp) for f, ss, b, sp in SHOTS]
    INTRO = 8 * UNIT
    BEAT = UNIT
else:
    INTRO = 5 * BEAT  # "2026" reveal

def run(cmd):
    subprocess.run(cmd, check=True)

def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", path],
                         capture_output=True, text=True).stdout
    return float(json.loads(out)["format"].get("duration", 0) or 0)

def luma(path, ss, d):
    out = subprocess.run(["ffmpeg", "-ss", str(ss), "-t", str(d), "-i", path, "-vf",
                          "fps=4,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-",
                          "-f", "null", "-"], capture_output=True, text=True).stdout
    v = [float(l.split("=")[1]) for l in out.splitlines() if "YAVG" in l]
    return sum(v) / len(v) if v else 100

def look(y):
    # vivid recap look; lift dark night clips a little, never darken
    if y < 60:
        return "eq=saturation=1.22:contrast=1.06:brightness=0.05:gamma=1.18"
    if y < 90:
        return "eq=saturation=1.2:contrast=1.06:brightness=0.02:gamma=1.07"
    return "eq=saturation=1.18:contrast=1.07"

FILL = f"scale={WD}:{HT}:force_original_aspect_ratio=increase,crop={WD}:{HT}"
segs = []

# ---------- intro: "2026" with the Makkah clip inside the digits ----------
intro_raw = W + "intro_src.raw"
run(["ffmpeg", "-v", "error", "-y", "-ss", "0.2", "-t", str(INTRO), "-i", M + "1000011920.mp4",
     "-vf", f"fps={FPS},{FILL},eq=saturation=1.2:contrast=1.08", "-f", "rawvideo", "-pix_fmt", "rgb24", intro_raw])
frames = np.fromfile(intro_raw, dtype=np.uint8).reshape(-1, HT, WD, 3)
font = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", 640)
# 2x2 block "20" / "26", centred, digits appear one by one
order = [(0, 0, "2"), (0, 1, "0"), (1, 0, "2"), (1, 1, "6")]
cw, rh, gap = 470, 560, 20
x0 = (WD - 2 * cw) // 2
y0 = (HT - 2 * rh) // 2
masks = []
for k in range(1, 5):
    im = Image.new("L", (WD, HT), 0)
    dr = ImageDraw.Draw(im)
    for r, c, ch in order[:k]:
        cx = x0 + c * cw + cw // 2
        cy = y0 + r * rh + rh // 2
        dr.text((cx, cy), ch, font=font, fill=255, anchor="mm")
    masks.append(np.asarray(im, dtype=np.float32)[..., None] / 255.0)
intro_out = W + "intro.raw"
with open(intro_out, "wb") as fh:
    n = len(frames)
    for i in range(n):
        t = i / FPS
        k = min(3, int(t / 0.4))                    # a new digit every 0.4 s
        m = masks[k]
        fr = frames[i].astype(np.float32)
        bg = np.zeros_like(fr) + 6
        if t > INTRO - 0.5:                         # last half beat: picture floods in
            a = (t - (INTRO - 0.5)) / 0.5
            m = np.clip(m + a, 0, 1)
        fh.write((fr * m + bg * (1 - m)).astype(np.uint8).tobytes())
run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WD}x{HT}", "-r", str(FPS),
     "-i", intro_out, "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p", W + "s000.mp4"])
segs.append(W + "s000.mp4")

# ---------- shots ----------
for i, (f, ss, beats, sp) in enumerate(SHOTS, 1):
    d = beats * BEAT
    o = f"{W}s{i:03d}.mp4"
    zoom = f"scale=w='trunc({WD}*(1+0.06*t/{d})/2)*2':h=-2:eval=frame,crop={WD}:{HT}"
    if f.endswith(".jpg"):
        fc = (f"[0:v]{FILL},boxblur=28:3[bg];[0:v]scale={WD}:{HT}:force_original_aspect_ratio=decrease[fg];"
              f"[bg][fg]overlay=(W-w)/2:(H-h)/2,fps={FPS},{zoom},eq=saturation=1.1:contrast=1.04,setsar=1,format=yuv420p[v]")
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(d + 0.1), "-i", M + f, "-filter_complex", fc,
             "-map", "[v]", "-t", str(d), "-r", str(FPS), "-c:v", "libx264", "-crf", "17", "-preset", "fast", o])
    else:
        dur = probe(M + f)
        need = d * sp
        if need > dur - 0.05:
            sp = (dur - 0.05) / d
            need = d * sp
        if ss is None:
            ss = max(0.0, (dur - need) / 2)
        ss = max(0.0, min(ss, dur - need - 0.02))
        y = luma(M + f, ss, need)
        vf = (f"setpts=PTS-STARTPTS,setpts=PTS/{sp},fps={FPS},{FILL},{zoom},{look(y)},setsar=1,format=yuv420p")
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(need + 0.1), "-i", M + f, "-vf", vf,
             "-t", str(d), "-an", "-r", str(FPS), "-c:v", "libx264", "-crf", "17", "-preset", "fast", o])
    segs.append(o)

with open(W + "list.txt", "w") as fh:
    for s in segs:
        fh.write(f"file '{s}'\n")
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", W + "list.txt", "-c", "copy", W + "joined.mp4"])
TOTAL = INTRO + sum(b for _, _, b, _ in SHOTS) * BEAT

# ---------- pure melody (no song, no nasheed, no beat) ----------
SR = 44100
n = int(SR * (TOTAL + 0.5))
t = np.arange(n) / SR
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

def note(f0, L, kind):
    tt = np.arange(L) / SR
    if kind == "piano":   # soft piano-like tone: decaying harmonics
        y = sum((1 / k ** 1.6) * np.exp(-tt * (1.2 + 0.9 * k)) * np.sin(2 * np.pi * f0 * k * (1 + 0.0004 * k * k) * tt)
                for k in range(1, 7))
        return y * np.minimum(1, tt / 0.006)
    return np.exp(-tt * 2.2) * np.minimum(1, tt / 0.01) * (np.sin(2 * np.pi * f0 * tt) + 0.25 * np.sin(4 * np.pi * f0 * tt))

def pad_layer(chords, cl, warm):
    pad = np.zeros(n)
    for ci in range(int(TOTAL / cl) + 2):
        ch = chords[ci % len(chords)]
        a0, b0 = int(ci * cl * SR), int(min(n, (ci + 1) * cl * SR + SR))
        if a0 >= n: break
        tt = t[a0:b0] - t[a0]
        env = np.minimum(1, tt / 1.5) * np.minimum(1, np.maximum(0, (cl + 1 - tt)) / 1.5)
        for m in ch:
            f0 = hz(m)
            v = np.sin(2 * np.pi * f0 * tt) + 0.35 * np.sin(2 * np.pi * f0 * 1.004 * tt)
            if warm: v += 0.15 * np.sin(2 * np.pi * 2 * f0 * tt)
            pad[a0:b0] += env * v / len(ch)
    return pad

def reverb(x, taps):
    x = x.copy()
    for dl, g in taps:
        s_ = int(dl * SR)
        x[s_:] += g * x[:-s_].copy()
    return x

def melody(kind):
    if kind == "piano":   # emotional A minor: Am F C G
        chords = [[45, 52, 57, 60], [41, 48, 53, 57], [48, 55, 60, 64], [43, 50, 55, 59]]
        pad = pad_layer(chords, 4.0, True)
        line = [76, 72, 74, 76, None, 79, 76, 74, 72, None, 69, 72, 74, None, 71, 67]   # one slot per beat pair
        mel = np.zeros(n)
        for k in range(int(TOTAL / (2 * BEAT))):
            m = line[k % len(line)]
            if m is None: continue
            a0 = int(k * 2 * BEAT * SR); L = int(min(n - a0, 3.0 * SR))
            mel[a0:a0 + L] += note(hz(m), L, "piano")
            if k % 4 == 0:   # soft bass note on each chord
                bm = chords[(k // 4) % 4][0] - 12
                mel[a0:a0 + L] += 0.6 * note(hz(bm), L, "piano")
        mix = 0.35 * pad + 0.6 * mel
        return reverb(mix, [(0.11, 0.3), (0.29, 0.25), (0.53, 0.2), (0.9, 0.14), (1.4, 0.08)])
    # "pad": airy, D major, bell tones
    chords = [[50, 57, 62, 66], [47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61]]
    pad = pad_layer(chords, 4.0, False)
    scale = [62, 64, 66, 69, 71, 74, 76, 78]
    pattern = [0, 2, 4, 3, 5, 4, 2, 1]
    bell = np.zeros(n)
    for k in range(int(TOTAL / (2 * BEAT))):
        m = scale[pattern[k % 8] + (1 if (k // 8) % 2 else 0)]
        a0 = int(k * 2 * BEAT * SR); L = int(min(n - a0, 2.5 * SR))
        bell[a0:a0 + L] += note(hz(m), L, "bell")
    return reverb(0.55 * pad + 0.35 * bell, [(0.23, 0.35), (0.41, 0.25), (0.67, 0.18), (1.1, 0.1)])

def finish(mix, path):
    fade = np.ones(n)
    fi, fo = int(1.0 * SR), int(2.5 * SR)
    fade[:fi] = np.linspace(0, 1, fi)
    end = int(TOTAL * SR)
    fade[end - fo:end] = np.linspace(1, 0, fo)
    fade[end:] = 0
    mix = mix * fade
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.8
    st = np.stack([mix, np.roll(mix, int(0.012 * SR))], 1)
    (st * 32767).astype(np.int16).tofile(W + "m.raw")
    run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", W + "m.raw", path])

for kind in ("piano", "pad"):
    finish(melody(kind), W + f"melody_{kind}.wav")
KIND = os.environ.get("MELODY", "piano")
os.replace(W + f"melody_{KIND}.wav", W + "melody.wav")
if SONG:
    st0 = float(os.environ.get("SONG_START", "0"))
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(st0), "-t", str(TOTAL), "-i", SONG,
         "-af", f"volume={os.environ.get('SONG_VOL', '1.0')},afade=t=in:st=0:d=0.3,afade=t=out:st={TOTAL - 2.5}:d=2.5", "-ar", "44100", "-ac", "2", W + "melody.wav"])

run(["ffmpeg", "-v", "error", "-y", "-i", W + "joined.mp4", "-i", W + "melody.wav",
     "-vf", f"fade=t=in:st=0:d=0.3,fade=t=out:st={TOTAL - 1.0}:d=1.0", "-map", "0:v", "-map", "1:a",
     "-t", str(TOTAL), "-c:v", "libx264", "-preset", "medium", "-b:v", "14M", "-maxrate", "16M", "-bufsize", "24M",
     "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT])
print("done", OUT, TOTAL)
