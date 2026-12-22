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



def swoosh(path, dur, rising):
    """Zoom SFX: noise through a 2-pole lowpass whose cutoff sweeps up (zoom in) or down (zoom out)."""
    import numpy as np, wave
    n = int(SR * dur); t = np.linspace(0, 1, n)
    noise = np.random.default_rng(7).standard_normal(n)
    fc = 300 + 5200 * (t ** 1.5 if rising else (1 - t) ** 1.5)
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.zeros(n); y1 = y2 = 0.0
    for i in range(n):
        y1 = (1 - a[i]) * noise[i] + a[i] * y1
        y2 = (1 - a[i]) * y1 + a[i] * y2
        y[i] = y2
    y = y - np.convolve(y, np.ones(64) / 64, mode="same")
    y *= (np.sin(np.pi * t) ** 2) * (t if rising else (1 - t)) ** 0.4
    y = 0.9 * y / np.abs(y).max()
    st = np.stack([y, np.roll(y, 90)], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())


def make_whoosh(path, dur, f_lo, f_hi, peak_at=0.5):
    """Swept band-pass noise (STFT shaping), normalised to -3 dB peak. The loudest point is at peak_at*dur."""
    import wave
    import numpy as np
    rng, n, win, hop = np.random.default_rng(3), int(dur * SR), 1024, 256
    noise, w = rng.standard_normal(n + 2 * win), np.hanning(win)
    out, f = np.zeros(n + 2 * win), np.fft.rfftfreq(win, 1 / SR)
    for i in range(0, n + win, hop):
        t = min(1.0, max(0.0, (i - win / 2) / n))
        up = t / peak_at if t < peak_at else (1 - t) / (1 - peak_at)          # 0 -> 1 -> 0
        fc = f_lo * (f_hi / f_lo) ** up
        band = np.exp(-(np.log2(np.maximum(f, 1) / fc) ** 2) / (2 * 0.75 ** 2))
        out[i:i + win] += np.fft.irfft(np.fft.rfft(noise[i:i + win] * w) * band) * w * (up ** 1.6)
    y = out[win // 2:win // 2 + n]
    fade = int(0.02 * SR); y[:fade] *= np.linspace(0, 1, fade); y[-fade:] *= np.linspace(1, 0, fade)
    y = y / np.abs(y).max() * 10 ** (-3 / 20)
    with wave.open(path, "wb") as o:
        o.setnchannels(1); o.setsampwidth(2); o.setframerate(int(SR)); o.writeframes((y * 32767).astype("<i2").tobytes())


def main(root):
    sfx, music = os.path.join(root, "sfx"), os.path.join(root, "music")
    os.makedirs(sfx, exist_ok=True)
    os.makedirs(music, exist_ok=True)
    # whoosh: airy noise whose pitch sweeps up then down (peak -3 dB, so a -10..-15 dB mix gain is clearly heard)
    make_whoosh(f"{sfx}/whoosh.wav", 0.55, 350, 3800)
    make_whoosh(f"{sfx}/swipe.wav", 0.32, 900, 6000)   # short, light one for small text/card changes
    # pop: short pitched blip
    ff(f"{sfx}/pop.wav", f"sine=f=880:r={SR}:d=0.09",
       "volume='exp(-t*45)*1.5':eval=frame,vibrato=f=30:d=0.4,volume=13dB")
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
    # thud: low impact for headline slams
    ff(f"{sfx}/thud.wav", f"aevalsrc='0.9*sin(2*PI*(60+40*exp(-30*t))*t)*exp(-7*t)':s={SR}:d=0.7",
       "lowpass=f=400")
    # glass: crack / shatter (bright noise bursts)
    ff(f"{sfx}/glass.wav", f"anoisesrc=c=white:r={SR}:d=0.8",
       "highpass=f=3000,volume='(exp(-t*9)+0.5*exp(-abs(t-0.12)*60)+0.4*exp(-abs(t-0.25)*70))*1.4'"
       ":eval=frame,aecho=0.5:0.4:30|55:0.3|0.2")
    # drones (music-free beds): dark tension and warm hope, 10 s loops
    ff(f"{music}/drone_dark.wav",
       f"aevalsrc='0.18*(sin(2*PI*55*t)+0.6*sin(2*PI*82.4*t+sin(0.3*t))+0.3*sin(2*PI*110.3*t))':s={SR}:d=10",
       "lowpass=f=600,aecho=0.8:0.6:200|400:0.4|0.25,afade=t=in:d=1,afade=t=out:st=9:d=1")
    ff(f"{music}/drone_warm.wav",
       f"aevalsrc='0.14*(sin(2*PI*130.8*t)+0.7*sin(2*PI*196*t)+0.5*sin(2*PI*261.6*t)*(1+0.2*sin(0.5*t)))':s={SR}:d=10",
       "lowpass=f=1500,aecho=0.8:0.7:150|300:0.4|0.3,afade=t=in:d=1,afade=t=out:st=9:d=1")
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
    swoosh(f"{sfx}/zoom_in.wav", 0.55, True)    # rising swoosh before a punch-in
    swoosh(f"{sfx}/zoom_out.wav", 0.50, False)  # falling swoosh as the zoom eases out
    print("assets ready in", root)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "reel-studio/assets")
