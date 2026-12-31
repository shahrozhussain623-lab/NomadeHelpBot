# Real photo background behind Sheroz (made for the 5 Jan reel)
Free, cloud only. Run in `work/<TOPIC>/bg/` with these 3 files, the photos and the model:
- Model: https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_resnet50_fp32.onnx (video matting: hair and hands stay clean, no flicker)
- First `pipeline/wall_masks.py N` in `work/<TOPIC>/` (second mask), then `full.py N` writes `bg_<photo>_N.mp4`; `full.py N 10 40` = test stills of those frames.
- Set per shoot: BG crops in comp.py, NECK (y where the hair ends), `c>2` = clips shot in warm sunlight.
- Photos (Pixabay license, free, no credit needed): B = 906722 by jarmoluk (clothes store), D = 97261 by 12019 (boutique with blue chair).
