#!/usr/bin/env python3
"""Put the person on a clean studio backdrop (reference-reel look): rembg cut-out per frame,
off-white radial backdrop, soft shadow, graphics BEHIND him (back layer) and person moves
(scale / side shift / vertigo) on a synthetic set — no zoom-crop limits.
usage: studio.py in.mp4 out.mp4 studio.json
studio.json: {"bg":["#f5f3ef","#d9d5cd"], "back":"back.mov" (optional, starts at 0),
  "keys":[{"t":0,"s":0.86,"dx":0,"dy":0,"bz":1.0}, ...],   # s = person scale (bottom anchored), dx/dy px, bz = backdrop zoom (vertigo)
  "outlines":[{"start":..,"end":..,"color":[13,13,13],"width":7}], "drop_hue":[38,135], "person_tint":[b,g,r],
  "temporal":5, "cuts":[clip join times], "flat":true (plain colour = bg[0]), "bg_image":"set.png", outline "boil":false,
  "clones":[{start,end,s,dx,offset,t2?,dx2?}],
  "matte":"green.mp4" (green-screen copy of in.mp4 -> chroma key instead of AI mask)}"""
import sys, json, subprocess, numpy as np, cv2
from rembg import new_session, remove
from PIL import Image
W, H, FPS = 1080, 1920, 30
src, out, cfg = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
keys = sorted(cfg["keys"], key=lambda k: k["t"])
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]))
n = int(dur * FPS)
ss = lambda x: x * x * (3 - 2 * x)
def at(t, k):
    if t <= keys[0]["t"]: return keys[0].get(k, 1.0 if k in ("s", "bz") else 0)
    for a, b in zip(keys, keys[1:]):
        if a["t"] <= t <= b["t"]:
            p = ss((t - a["t"]) / max(1e-6, b["t"] - a["t"]))
            va, vb = a.get(k, 1.0 if k in ("s", "bz") else 0), b.get(k, 1.0 if k in ("s", "bz") else 0)
            return va + (vb - va) * p
    return keys[-1].get(k, 1.0 if k in ("s", "bz") else 0)
hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (5, 3, 1)], np.float32)   # #rrggbb -> BGR
c1, c2 = hx(cfg.get("bg", ["#f5f3ef", "#d9d5cd"])[0]), hx(cfg.get("bg", ["#f5f3ef", "#d9d5cd"])[1])
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
BGI = cv2.resize(cv2.imread(cfg["bg_image"]), (W, H)).astype(np.float32) if cfg.get("bg_image") else None   # designed studio set (png/jpg)
def backdrop(bz):
    if BGI is not None:
        return cv2.warpAffine(BGI, np.float32([[bz, 0, W / 2 * (1 - bz)], [0, bz, H * .42 * (1 - bz)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if cfg.get("flat"): return np.ones((H, W, 3), np.float32) * c1          # plain single-colour background
    r = np.sqrt(((xx - W / 2) / (W * .75 / bz)) ** 2 + ((yy - H * .42) / (H * .62 / bz)) ** 2)
    r = np.clip(r, 0, 1)[..., None]
    img = c1 * (1 - r) + c2 * r
    floor = np.clip((yy - H * .78) / (H * .22), 0, 1)[..., None] * .06      # slightly darker floor
    return img * (1 - floor)
sess = new_session("u2net_human_seg")
DROP = cfg.get("drop_hue")   # e.g. [38,135] (OpenCV hue 0-180) to cut leaves/sky that the model glues to him
def mask(img):
    sm = Image.fromarray(cv2.cvtColor(cv2.resize(img, (540, 960)), cv2.COLOR_BGR2RGB))
    m = np.asarray(remove(sm, session=sess, only_mask=True), np.float32) / 255
    if DROP:                                       # plants/sky stuck to him: drop green-cyan-blue pixels (skin/shirt are warm hues)
        hsv = cv2.cvtColor(np.asarray(sm)[..., ::-1], cv2.COLOR_BGR2HSV); h, s_, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        lf = cv2.morphologyEx(((h >= DROP[0]) & (h <= DROP[1]) & (s_ > 25) & (v > 45)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        m = m * (1 - cv2.GaussianBlur(lf.astype(np.float32), (5, 5), 0))
    b = cv2.morphologyEx((m > .35).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    nlab, lab, st, _ = cv2.connectedComponentsWithStats(b)
    if nlab > 1:                                   # keep only the person (largest blob): no leaf/background leaks
        keep = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); m = m * cv2.dilate((lab == keep).astype(np.uint8), np.ones((9, 9), np.uint8))
    body = (m > .35).astype(np.uint8)              # fill holes inside him (model misses shirt behind a fast/blurred hand)
    hn, hl, hs, _ = cv2.connectedComponentsWithStats(1 - body, connectivity=4)
    for j in range(1, hn):
        x, y, w, h, a = hs[j]
        if x > 0 and y > 0 and x + w < 540 and y + h < 960 and a < 0.05 * 540 * 960:
            m[hl == j] = 1.0
    return m
TW = int(cfg.get("temporal", 5))                   # frames in the temporal median: kills 1-2 frame dropouts (no flicker)
def finish(m):                                     # low-res smoothed mask -> full-res clean matte
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC)
    m = np.clip((m - .3) / .45, 0, 1)              # firm edges: no ghost of the old background
    m = cv2.erode(m, np.ones((3, 3), np.uint8))
    return cv2.GaussianBlur(m, (5, 5), 0)
back = None
if cfg.get("back"):
    back = subprocess.Popen(["ffmpeg", "-v", "error", "-i", cfg["back"], "-f", "rawvideo", "-pix_fmt", "bgra", "-"], stdout=subprocess.PIPE, bufsize=W * H * 4)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
cap = cv2.VideoCapture(src); bcache = {}
GREEN = cfg.get("matte")                           # green-screen version of the same edit (e.g. Canva bg remover): chroma key, no AI mask
def chroma(gf):
    g = gf.astype(np.float32); B, G, R = g[..., 0], g[..., 1], g[..., 2]
    a = 1 - np.clip((G - np.maximum(R, B) - 25) / 70, 0, 1)                    # green-ness -> alpha
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (3, 3), 0)   # pull the edge in 1px: no green fringe
    band = cv2.dilate((a < .99).astype(np.uint8), np.ones((11, 11), np.uint8)) > 0   # despill only near the edge
    g[..., 1] = np.where(band, np.minimum(G, np.maximum(R, B)), G)
    return a, g
MS = np.zeros((1 if GREEN else n, 960, 540), np.uint8); frames_ok = n if GREEN else 0
for i in range(0 if GREEN else n):                 # pass 1: raw masks (AI mode only)
    ok, f = cap.read()
    if not ok: break
    MS[i] = np.clip(mask(f) * 255, 0, 255).astype(np.uint8); frames_ok = i + 1
    if i % 100 == 0: print("mask", i, flush=True)
n = frames_ok; cap.release(); cap = cv2.VideoCapture(src)
CUTS = sorted(round(c * FPS) for c in cfg.get("cuts", []))   # clip joins: the median never mixes two different clips
def smooth_mask(i):
    a, b = max(0, i - TW // 2), min(n, i + TW // 2 + 1)
    for c in CUTS:
        if a < c <= i: a = c
        if i < c < b: b = c
    return np.median(MS[a:b], axis=0).astype(np.float32) / 255
outl = cfg.get("outlines", [])
def person(canvas, f, m, s, dx, dy, t, op):
    M = np.float32([[s, 0, W / 2 * (1 - s) + dx], [0, s, H * (1 - s) + dy]])          # bottom-anchored (+dy down)
    pf = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    pf = pf * np.array(cfg.get("person_tint", [1.0, 1.0, 1.0]), np.float32)   # BGR gain to match the studio light
    pm = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR) * op
    sh = cv2.GaussianBlur(cv2.warpAffine(pm, np.float32([[1, 0, 18], [0, 1, 14]]), (W, H)), (61, 61), 0)[..., None] * .22   # soft shadow
    canvas = canvas * (1 - sh)
    for o in outl:
        if o["start"] <= t <= o["end"]:
            w = max(3, int((o.get("width", 7) + (int(t * 8) % 3 if o.get("boil", True) else 0)) * min(1, s / .8)))
            k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * w + 1, 2 * w + 1))
            ring = cv2.GaussianBlur(cv2.dilate(np.clip((pm - .3) / .4, 0, 1), k), (3, 3), 0)[..., None]   # smooth (anti-aliased) outline
            canvas = canvas * (1 - ring) + np.array(o.get("color", [13, 13, 13])[::-1], np.float32) * ring
    return canvas * (1 - pm[..., None]) + pf * pm[..., None]
CLONES = cfg.get("clones", [])   # [{start,end,s,dx,dy?,offset(sec, other moment of the same take),opacity?,t2?,dx2?(slide away)}] — needs "matte"
GLOW = []
if CLONES:
    gc = cv2.VideoCapture(GREEN)
    while True:
        ok_, g_ = gc.read()
        if not ok_: break
        GLOW.append(cv2.resize(g_, (540, 960), interpolation=cv2.INTER_AREA))
    gc.release()
gcap = cv2.VideoCapture(GREEN) if GREEN else None; glast = None
for i in range(n):
    ok, f = cap.read()
    if not ok: break
    if gcap is not None:
        gok, gf = gcap.read()
        if gok: glast = cv2.resize(gf, (W, H)) if gf.shape[:2] != (H, W) else gf
        m, f = chroma(glast)
    t = i / FPS
    s, dx, bz, dy = at(t, "s"), at(t, "dx"), at(t, "bz"), at(t, "dy")
    bk = round(bz, 3)
    if bk not in bcache: bcache = {bk: backdrop(bz)}
    canvas = bcache[bk].copy()
    if back is not None:
        raw = back.stdout.read(W * H * 4)
        if len(raw) == W * H * 4:
            b = np.frombuffer(raw, np.uint8).reshape(H, W, 4).astype(np.float32)
            if abs(bz - 1) > 1e-3:                       # back layer zooms with the backdrop (vertigo)
                b = cv2.warpAffine(b, np.float32([[bz, 0, W / 2 * (1 - bz)], [0, bz, H * .42 * (1 - bz)]]), (W, H), flags=cv2.INTER_LINEAR)
            a = b[..., 3:4] / 255; canvas = canvas * (1 - a) + b[..., :3] * a
    if gcap is None: m = finish(smooth_mask(i))
    for c in CLONES:                                # clones of him, drawn behind the main person
        if not (c["start"] <= t <= c["end"]): continue
        j = int(np.clip(i + round(c.get("offset", 0) * FPS), 0, len(GLOW) - 1))
        ca, cg = chroma(cv2.resize(GLOW[j], (W, H), interpolation=cv2.INTER_CUBIC))
        fa = min(1, (t - c["start"]) / .25, (c["end"] - t) / .3)
        cdx = c["dx"]
        if "dx2" in c and t >= c.get("t2", c["end"]):   # slide away (e.g. "customer chala gaya")
            q = np.clip((t - c["t2"]) / max(.01, c["end"] - c["t2"]), 0, 1); cdx = c["dx"] + (c["dx2"] - c["dx"]) * q * q
        cs = c["s"] * (.85 + .15 * min(1, (t - c["start"]) / .25))
        canvas = person(canvas, cg, ca, cs, cdx, c.get("dy", 0), t, fa * c.get("opacity", 1))
    canvas = person(canvas, f, m, s, dx, dy, t, 1.0)
    enc.stdin.write(np.clip(canvas, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print("ok", out, n)
