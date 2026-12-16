#!/usr/bin/env python3
"""Track hands in a 1080x1920 video (MediaPipe Hand Landmarker, free). Writes per-frame palm centres
so text can follow his hand.  usage: handtrack.py video.mp4 out.json [start end]
out: {"fps":30,"frames":[{"t":..,"hands":[{"x":px,"y":px,"side":"Left|Right","score":..}]}]}"""
import sys, json, os, cv2, mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
src, out = sys.argv[1], sys.argv[2]
a = float(sys.argv[3]) if len(sys.argv) > 3 else 0; b = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
model = os.path.expanduser("~/.reel-models/hand_landmarker.task")
det = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
    base_options=mpt.BaseOptions(model_asset_path=model), running_mode=vision.RunningMode.VIDEO, num_hands=2,
    min_hand_detection_confidence=0.4, min_tracking_confidence=0.4))
cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS) or 30; i = 0; res = []
while True:
    ok, f = cap.read()
    if not ok: break
    t = i / fps; i += 1
    if t < a or t > b: continue
    H, W = f.shape[:2]
    r = det.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(f, cv2.COLOR_BGR2RGB)), int(t * 1000))
    hs = []
    for lm, hd in zip(r.hand_landmarks, r.handedness):
        pts = [lm[k] for k in (0, 5, 9, 13, 17)]   # wrist + knuckles = palm
        hs.append({"x": round(sum(p.x for p in pts) / 5 * W, 1), "y": round(sum(p.y for p in pts) / 5 * H, 1),
                   "side": hd[0].category_name, "score": round(hd[0].score, 2)})
    res.append({"t": round(t, 3), "hands": hs})
json.dump({"fps": fps, "frames": res}, open(out, "w")); print("ok", len(res))
