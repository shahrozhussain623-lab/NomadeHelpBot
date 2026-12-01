#!/usr/bin/env python3
"""Generate a free, copyright-free SFX pack + soft background music with ffmpeg only.

  python make_assets.py <assets_dir>

Creates sfx/whoosh.wav, sfx/pop.wav, sfx/ding.wav, sfx/riser.wav, sfx/click.wav
and music/soft_pad.wav (a gentle 4-chord loop). No downloads, no licences needed.
"""
import os
import subprocess
import sys

SR = 48000


def ff(out, src, af="", dur=None):
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", src]
    if af:
        cmd += ["-af", af]
    if dur:
        cmd += ["-t", str(dur)]
    cmd += ["-ar", str(SR), "-ac", "2", out]
    subprocess.run(cmd, check=True)


def main(root):
    sfx, music = os.path.join(root, "sfx"), os.path.join(root, "music")
    os.makedirs(sfx, exist_ok=True)
    os.makedirs(music, exist_ok=True)
    # whoosh: band-passed noise sweeping up then down
    ff(f"{sfx}/whoosh.wav", f"anoisesrc=c=pink:r={SR}:d=0.45",
       "bandpass=f=1200:w=900,volume='sin(PI*t/0.45)^2*3':eval=frame,"
       "afade=t=out:st=0.35:d=0.1")
    # pop: short pitched blip
    ff(f"{sfx}/pop.wav", f"sine=f=880:r={SR}:d=0.09",
       "volume='exp(-t*45)*1.5':eval=frame,vibrato=f=30:d=0.4")
    # ding: bell-like with harmonics
    ff(f"{sfx}/ding.wav",
       f"aevalsrc='0.6*sin(2*PI*1320*t)*exp(-4*t)+0.3*sin(2*PI*2640*t)*exp(-6*t)"
       f"+0.15*sin(2*PI*3960*t)*exp(-9*t)':s={SR}:d=0.9")
    # riser: rising tone + noise for hooks / reveals
    ff(f"{sfx}/riser.wav",
       f"aevalsrc='0.25*sin(2*PI*(200+900*t*t)*t)*(t/1.2)':s={SR}:d=1.2",
       "aecho=0.6:0.5:60:0.3")
    # click: UI tap for screenshots
    ff(f"{sfx}/click.wav", f"anoisesrc=c=white:r={SR}:d=0.04",
       "highpass=f=2500,volume='exp(-t*120)*2':eval=frame")
    # soft pad: Am - F - C - G, 2 s each, 8 s loop
    chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63),
              (196.0, 261.63, 329.63), (196.0, 246.94, 293.66)]
    parts = []
    for i, (a, b, c) in enumerate(chords):
        env = f"if(lt(t-{2*i},0),0,if(gt(t-{2*i},2),0,sin(PI*(t-{2*i})/2)))"
        parts.append(f"{env}*(sin(2*PI*{a}*t)+0.8*sin(2*PI*{b}*t)+0.7*sin(2*PI*{c}*t)"
                     f"+0.3*sin(2*PI*{a/2}*t))")
    expr = "0.12*(" + "+".join(parts) + ")"
    ff(f"{music}/soft_pad.wav", f"aevalsrc='{expr}':s={SR}:d=8",
       "lowpass=f=1800,aecho=0.8:0.7:120|240:0.35|0.2")
    print("assets ready in", root)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "reel-studio/assets")
