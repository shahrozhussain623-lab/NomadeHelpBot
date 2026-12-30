#!/usr/bin/env python3
"""Camera moves + clones on the REAL footage (background untouched): zoom in/out, slide the person
to the left/right side (zoom-pan, no empty borders), and "clones" (2 extra cut-out copies of the
person via rembg, standing left/right on the same real background).
usage: camera.py in.mp4 out.mp4 camera.json
camera.json: {"keys":[{"t":0,"s":1.0,"dx":0}, ...],          # s = zoom, dx = px shift (+ = person to the right)
              "anchor_y":0.3,                                   # zoom anchor (face height, 0-1)
              "clones":[{"start":11.9,"end":14.0,"scale":0.74,"dx":330,"offsets":[-0.6,0.6]}],
              "outlines":[{"start":22.3,"end":25,"color":[255,255,255],"width":9}],   # "doodle boil" outline around him
              "slices":[{"start":17.0,"end":18.2,"y0":0.18,"y1":0.42,"n":6,"shift":70}]}  # FACE SLICES: band y0-y1 (0-1) cut into
                                                                # n strips that slide apart left/right and snap back"""
import sys, json, subprocess, numpy as np, cv2
W, H, FPS = 1080, 1920, 30
src, out, cfg = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
keys = sorted(cfg["keys"], key=lambda k: k["t"]); ay = cfg.get("anchor_y", 0.3)
dur = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src]))
n = int(dur * FPS)
ss = lambda x: x * x * (3 - 2 * x)
def cam(t):
    if t <= keys[0]["t"]: k = keys[0]; return k["s"], k["dx"]
    for a, b in zip(keys, keys[1:]):
        if a["t"] <= t <= b["t"]:
            p = ss((t - a["t"]) / max(1e-6, b["t"] - a["t"])); return a["s"] + (b["s"] - a["s"]) * p, a["dx"] + (b["dx"] - a["dx"]) * p
    k = keys[-1]; return k["s"], k["dx"]
def xform(img, s, dx):
    s = max(1.0, s); lim = (s - 1) * W / 2; dx = max(-lim, min(lim, dx))
    M = np.float32([[s, 0, W / 2 * (1 - s) + dx], [0, s, H * ay * (1 - s)]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
clones = cfg.get("clones", []); outlines = cfg.get("outlines", []); sess = None
frames = None
if clones or outlines:
    from rembg import new_session, remove
    from PIL import Image
    sess = new_session("u2net_human_seg")
    def mask(img):
        sm = Image.fromarray(cv2.cvtColor(cv2.resize(img, (360, 640)), cv2.COLOR_BGR2RGB))
        m = np.asarray(remove(sm, session=sess, only_mask=True), np.float32) / 255
        return cv2.GaussianBlur(cv2.resize(m, (W, H)), (5, 5), 0)
if clones:
    cap0 = cv2.VideoCapture(src); frames = []          # keep frames near clone windows for time-offset copies
    need = set()
    for c in clones:
        for o in [0] + c.get("offsets", [0, 0]):
            a, b = int((c["start"] + o - .1) * FPS), int((c["end"] + o + .1) * FPS)
            need.update(range(max(0, a), min(n, b)))
    store = {}
    for i in range(n):
        ok, f = cap0.read()
        if not ok: break
        if i in need: store[i] = f
    cap0.release()
enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
                        "-c:v","libx264","-crf","16","-preset","medium","-pix_fmt","yuv420p",out], stdin=subprocess.PIPE)
cap = cv2.VideoCapture(src)
for i in range(n):
    ok, f = cap.read()
    if not ok: break
    t = i / FPS
    for c in clones:
        if c["start"] <= t <= c["end"]:
            p = min(1, (t - c["start"]) / .3, (c["end"] - t) / .25); p = ss(max(0, p))
            base = f.copy(); mo = mask(f)
            for side, o in zip((-1, 1), c.get("offsets", [0, 0])):
                j = min(max(int((t + o) * FPS), 0), n - 1); g = store.get(j, f)
                mg = mask(g); sc = c.get("scale", .74) * (0.85 + .15 * p)
                M = np.float32([[sc, 0, W / 2 * (1 - sc) + side * c.get("dx", 330)], [0, sc, H * (1 - sc)]])
                gw = cv2.warpAffine(g, M, (W, H)); mw = cv2.warpAffine(mg, M, (W, H))[..., None] * p
                gw = (gw * c.get("dim", .9)).astype(np.uint8)
                base = (base * (1 - mw) + gw * mw).astype(np.uint8)
            m3 = mo[..., None]; f = (base * (1 - m3) + f * m3).astype(np.uint8)   # original person stays in front
    for o in outlines:
        if o["start"] <= t <= o["end"]:
            m = (mask(f) > .5).astype(np.uint8); w = o.get("width", 9); j = int(t * 8) % 3   # boil: re-drawn 8x/s
            k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * (w + j) + 1, 2 * (w + j) + 1))
            ring = (cv2.dilate(m, k) - m).astype(bool)
            p = min(1, (t - o["start"]) / .2, (o["end"] - t) / .2)
            col = np.array(o.get("color", [255, 255, 255])[::-1], np.float32)
            f = f.copy(); f[ring] = (f[ring] * (1 - p) + col * p).astype(np.uint8)
    for sl in cfg.get("slices", []):
        if sl["start"] <= t <= sl["end"]:
            d = sl["end"] - sl["start"]; u = (t - sl["start"]) / d
            p = ss(min(1, u / .3)) * ss(min(1, (1 - u) / .3))       # open, hold, close
            y0, y1, ns = int(sl.get("y0", .18) * H), int(sl.get("y1", .42) * H), sl.get("n", 6)
            g = f.copy(); hh = (y1 - y0) / ns
            for k in range(ns):
                a, b = int(y0 + k * hh), int(y0 + (k + 1) * hh)
                g[a:b] = np.roll(f[a:b], int((1 if k % 2 else -1) * sl.get("shift", 70) * p), axis=1)
            f = g
    s, dx = cam(t)
    enc.stdin.write(xform(f, s, dx).tobytes())
enc.stdin.close(); enc.wait(); print("ok", out, n)
