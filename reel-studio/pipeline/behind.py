#!/usr/bin/env python3
"""Make an overlay look like it sits BEHIND the person: cut the person's silhouette out of its alpha.
usage: behind.py base.mp4 overlay.mov start out.mov [skip_a-skip_b ...]   (skip = b-roll windows, no cut)"""
import sys, subprocess, numpy as np
from PIL import Image
from rembg import new_session, remove
base, ov, start, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
skips = [tuple(map(float, s.split('-'))) for s in sys.argv[5:]]
W, H, FPS = 1080, 1920, 30
dur = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",ov]))
n = int(round(dur * FPS))
rd = lambda cmd, sz: subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=sz*4)
pb = rd(["ffmpeg","-v","error","-ss",f"{start:.3f}","-i",base,"-frames:v",str(n),"-f","rawvideo","-pix_fmt","rgb24","-"], W*H*3)
po = rd(["ffmpeg","-v","error","-i",ov,"-frames:v",str(n),"-f","rawvideo","-pix_fmt","rgba","-"], W*H*4)
enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
                        "-c:v","qtrle",out], stdin=subprocess.PIPE)
sess = new_session("u2net_human_seg")
for i in range(n):
    b = pb.stdout.read(W*H*3); o = pb and po.stdout.read(W*H*4)
    if len(b) < W*H*3 or len(o) < W*H*4: break
    o = np.frombuffer(o, np.uint8).reshape(H, W, 4).copy()
    t = start + i / FPS
    if o[..., 3].any() and not any(a <= t < bb for a, bb in skips):
        small = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3)).resize((360, 640))
        m = remove(small, session=sess, only_mask=True).resize((W, H), Image.BILINEAR)
        m = np.asarray(m, np.float32) / 255.0
        o[..., 3] = (o[..., 3] * (1 - m)).astype(np.uint8)
    enc.stdin.write(o.tobytes())
enc.stdin.close(); enc.wait(); print("ok", out, n)
