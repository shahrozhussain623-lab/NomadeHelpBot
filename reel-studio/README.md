# Reel Studio — cloud mein one-prompt video editing

Aap sirf ek prompt dete hain, jaise:

> "**Targeting** ki videos edit kar do." — ya "Targeting ki **short** bana do" / "Targeting ki **YouTube video** bana do"

Aur system khud:

1. Aapke laptop ke `Raw Videos\Targeting` folder se videos aur screenshots uthata hai
   (folder khali ho to bata deta hai: *No videos available*)
2. Videos ko **1, 2, 3…** number ke hisaab se lagata hai, **pauses** kaat deta hai, **9:16** banata hai
3. **Roman Urdu animated captions**, hook title, **zoom in/out**, **B-roll**,
   **screenshot pop-ups** (screenshot 2 → video 2 ke upar), **SFX** aur halki music lagata hai
4. Preview bhejta hai → aap changes bolte hain → "final" par
   `Raw Videos\Targeting\Final\Targeting_final.mp4` mein save kar deta hai

## Laptop par kuch install nahi hota

```
Laptop (sirf Claude Desktop app, Remote Control ON, folder: Raw Videos)
        │  raw videos ──►            ◄── final reel
        ▼
Claude Code cloud session (yeh GitHub repo: code + skill + style)
   ├── ffmpeg                → cutting, zoom, captions, mixing (free)
   ├── faster-whisper        → awaaz se text, word timing (free, open-source)
   ├── make_assets.py        → apna SFX pack + music (free, copyright-free)
   ├── assets.py             → B-roll VIDEOS (Pexels, Pixabay, Wikimedia, NASA), SFX (Freesound/Openverse),
   │                           music (Openverse/Jamendo), 3D models (Poly Haven) — sab free
   └── motion/render.js      → 2D/3D animations (HTML + Three.js, cloud Chromium) → video
```

Editing poori cloud mein hoti hai; laptop sirf files deta aur final reel leta hai.

## Projects
| Project | Kya hai |
|---|---|
| `projects/sheroz-aims/` | Aap camera par, marketing topics (Targeting waghera) — Box captions, no filter, screenshots haath ke neeche |
| `projects/pehle-khud/` | Faceless Islamic page — sirf awaaz + animation, Urdu Nastaliq text, no music (drones + SFX) |
Har project ki `README.md` (requirements) aur `style.md` (feedback se seekhi baatein) alag hain.

## Laptop wala setup (Coding Simplified Space)
Us chat ki saari zaroori baatein `reel-studio/SETUP_NOTES.md` mein hamesha ke liye save hain. Wahan
ke tools ke cloud versions `reel-studio/install.sh` se lagte hain (HyperFrames, Remotion, rembg,
yt-dlp, Whisper), sirf cloud mein.

## Files

| File | Kaam |
|---|---|
| `.claude/skills/edit-reel/SKILL.md` | One-prompt workflow — Claude yahi follow karta hai |
| `reel-studio/pipeline/reel.py` | `assemble` (order + pause cut + 9:16) aur `render` (zoom, b-roll, captions, SFX, music) |
| `reel-studio/pipeline/captions.py` | Roman Urdu animated captions (ASS) |
| `reel-studio/pipeline/transcribe.py` | faster-whisper word timings |
| `reel-studio/pipeline/make_assets.py` | Free SFX pack + soft music |
| `reel-studio/pipeline/assets.py` | Free B-roll videos, images, SFX, music, 3D models |
| `reel-studio/motion/render.js` | Animation template → video (transparent .mov ya .mp4) |
| `reel-studio/motion/templates/` | 2D: callout, counter, subscribe · 3D: text3d, model3d |
| `reel-studio/style.json` | Look badlo: font, caption colour/size, pause threshold, zoom |
| `reel-studio/work/` | Temporary kaam (git mein nahi jaata) |

## Style badalna
`style.json` mein seedha badal dein, ya Claude ko bolein ("captions peele kar do", "pause 0.3 sec se zyada wale kaato").

## Folder naming
`Raw Videos\<Topic>\1.mp4, 2.mp4, 3.mp4 …` aur screenshots `2.png` (jis video ke number par dikhana ho).

## Manual commands (agar khud chalana ho)
```bash
python3 reel-studio/pipeline/reel.py assemble <clips_dir> <work_dir>
python3 reel-studio/pipeline/reel.py render <work_dir> <edit.json> <out.mp4>
```
`edit.json` ka format `.claude/skills/edit-reel/SKILL.md` (step 4) mein hai.
