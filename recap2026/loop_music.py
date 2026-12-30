"""Extend a short clip of music by looping it at the best matching beats.
Usage: python3 loop_music.py <in.mp3> <seconds> <out.wav> <beats.json>"""
import sys, json, numpy as np, librosa, soundfile as sf
src, need, out, bj = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4]
y, sr = librosa.load(src, sr=44100, mono=False)
if y.ndim == 1: y = np.stack([y, y])
m = librosa.to_mono(y)
_, b = librosa.beat.beat_track(y=m, sr=sr)
beats = librosa.frames_to_time(b, sr=sr)
F = np.vstack([librosa.util.normalize(librosa.feature.chroma_cqt(y=m, sr=sr), axis=0),
               librosa.util.normalize(librosa.feature.mfcc(y=m, sr=sr, n_mfcc=13), axis=1)])
E = librosa.power_to_db(librosa.feature.rms(y=m)[0] ** 2)
fr = sr / 512; w = int(0.45 * fr)
best = None
for e in beats[beats > beats[-1] - 2.6]:
    for s in beats[beats < 4.5]:
        a, c = int(e * fr), int(s * fr)
        n = min(w, F.shape[1] - a - 1)
        if n < w // 2 or e - s < 6: continue
        cost = np.abs(F[:, a:a+n] - F[:, c:c+n]).mean() + 0.02 * np.abs(E[a:a+n] - E[c:c+n]).mean()
        if best is None or cost < best[0]: best = (cost, s, e)
_, s, e = best
xf = int(0.12 * sr); half = xf // 2
S, En = int(s * sr), int(e * sr)
S = max(S, half)
res = y[:, :En + half].copy(); times = [t for t in beats if t < e - 0.05]; pos = e
fi = np.sin(np.linspace(0, np.pi / 2, xf)); fo = fi[::-1]
while res.shape[1] / sr < need + 1:
    seg = y[:, S - half:En + half].copy()
    res[:, -xf:] = res[:, -xf:] * fo + seg[:, :xf] * fi
    res = np.concatenate([res, seg[:, xf:]], 1)
    times += [pos + (t - s) for t in beats if s - 0.01 <= t < e - 0.05]; pos += e - s
sf.write(out, res.T, sr)
json.dump([round(float(t), 3) for t in times], open(bj, "w"))
print("loop", round(s, 2), "->", round(e, 2), "len", round(res.shape[1] / sr, 1), "gaps", np.round(np.diff(times), 2).tolist())
