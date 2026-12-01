# Reel Studio — cloud mein one-prompt video editing

Aap sirf ek prompt dete hain, jaise:

> "Drive ke folder **Shoot-12** se videos utha ke reel edit kar do, final **Reels-Final** folder mein save karna."

Aur system khud:

1. Folder se clips uthata hai aur **1, 2, 3…** ke number ke hisaab se lagata hai
2. **Pauses / khamoshi** kaat deta hai
3. Video ko **9:16 (1080×1920)** reel bana deta hai
4. **Roman Urdu animated captions** (word-by-word highlight) lagata hai
5. **Zoom in / zoom out** punch-ins, **B-roll**, **SFX** (whoosh, pop, ding), music lagata hai
6. Zaroorat ho to **2D / 3D animation** clips bana ke daalta hai
7. Aapko preview dikhata hai → aap changes bolte hain → "final" kehne par
   aapke bataye **output folder** mein upload kar deta hai

## Laptop par kuch install nahi hota

```
Aapka phone / laptop (sirf browser ya Claude app, login)
        │  prompt
        ▼
Claude Code cloud session  ──►  yeh GitHub repo (code + skill + style)
   │  ffmpeg pipeline (cloud container mein chalta hai)
   │
   ├── Google Drive connector  → input clips le aata hai, final reel wapis rakhta hai
   ├── Creative Claw           → SFX, music, b-roll image/video, 2D motion graphics, 3D, transcribe
   ├── OpusClip AI Producer    → poora managed editor (captions, b-roll, SFX, export) — alternative engine
   ├── HyperFrames (HeyGen) / Remotion → animated titles, 2D animation
   ├── Meshy 3D                → 3D models / animation
   └── Adobe / Canva           → thumbnails, design, quick-cut, speech enhance
```

Sab kuch cloud mein hai: code GitHub par, videos Google Drive par, editing Claude ke cloud
container mein. Kisi bhi device se claude.ai/code par login karke same system chala sakte hain.

## Files

| File | Kaam |
|---|---|
| `.claude/skills/edit-reel/SKILL.md` | One-prompt workflow — Claude yahi follow karta hai |
| `reel-studio/pipeline/reel.py` | `assemble` (order + pause cut + 9:16) aur `render` (zoom, b-roll, captions, SFX, music) |
| `reel-studio/pipeline/captions.py` | Roman Urdu animated captions (ASS) |
| `reel-studio/style.json` | Look badlo: font, caption colour/size, pause threshold, zoom |
| `reel-studio/work/` | Temporary kaam (git mein nahi jaata) |

## Style badalna
`style.json` mein seedha badal dein, ya Claude ko bolein ("captions peele kar do", "pause 0.3 sec se zyada wale kaato").

## Folder naming
Clips ke naam mein number hona chahiye: `1.mp4, 2.mp4 …` ya `clip_01.mov, clip_02.mov`.
Optional: usi folder mein `broll/` sub-folder rakhein to apni B-roll bhi use ho jaayegi.

## Manual commands (agar khud chalana ho)
```bash
python3 reel-studio/pipeline/reel.py assemble <clips_dir> <work_dir>
python3 reel-studio/pipeline/reel.py render <work_dir> <edit.json> <out.mp4>
```
`edit.json` ka format `.claude/skills/edit-reel/SKILL.md` (step 4) mein hai.
