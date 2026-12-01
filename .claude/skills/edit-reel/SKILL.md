---
name: edit-reel
description: One-prompt Instagram/Facebook Reel editor. Use when the user says "videos edit kar do", "<topic> ki reel bana do", "edit reel <topic>" or names a topic folder (e.g. Targeting, Audience). Takes numbered videos + screenshots from the user's laptop folder Raw Videos\<topic>, edits them in the cloud (order 1,2,3, pause removal, zoom in/out, B-roll, screenshot pop-ups, Roman Urdu animated captions, SFX, music), shows a preview, and on "final" saves the reel to Raw Videos\<topic>\Final. Nothing is installed on the laptop.
---

# Edit Reel — one prompt, full edit

Reply to the user in simple Roman Urdu. Code: `reel-studio/pipeline/`, look: `reel-studio/style.json`.
The user has given standing permission to install free/open-source tools **in the cloud
container** (never on the laptop) and to use free connectors/repos.

## Fixed folder layout (user's Windows laptop, computer `DESKTOP-VVSSR53`)
`Desktop\My Content\...\Raw Videos\<TOPIC>\` — only `<TOPIC>` changes per request
(e.g. `Targeting`, `Audience`). The shared Remote Control folder is **Raw Videos**.
- Input: numbered videos (`1.mp4`, `2.mov`…) and numbered screenshots (`2.png`…) in `<TOPIC>`.
- Output: `Raw Videos\<TOPIC>\Final\<TOPIC>_final.mp4` (create `Final` if missing).

## 0. Prepare the cloud container (only if missing)
```bash
python3 -c "import faster_whisper" 2>/dev/null || pip install -q faster-whisper
[ -f reel-studio/assets/sfx/whoosh.wav ] || python3 reel-studio/pipeline/make_assets.py reel-studio/assets
```

## 1. Get the topic folder from the laptop
- Topic = the folder name in the prompt. If none is given, ask for it (only question allowed).
- `list_computer_folders` → `request_computer_folder` for **Raw Videos** (skip if already `current`).
  If it is under `cannot_be_used` / offline, tell the user the fix (update the Claude Desktop app,
  keep it open, Remote Control on) and stop.
- List `Raw Videos\<TOPIC>` on the laptop (Bash with `_host`). If the folder does not exist, say
  "**<TOPIC> naam ka folder nahi mila**" and list the topic folders that do exist.
- If it has **no videos**: reply "**No videos available — <TOPIC> folder khali hai, videos upload kar dein.**" and stop.
- Copy every numbered video and image into the cloud: `reel-studio/work/<TOPIC>/clips/`
  (keep names). Never run ffmpeg or install anything on the laptop.

## 2. Assemble (order + pause removal + 9:16)
```bash
python3 reel-studio/pipeline/reel.py assemble reel-studio/work/<TOPIC>/clips reel-studio/work/<TOPIC>
```
Exit code 2 / `NO_CONTENT` = no videos → same message as above.
Gives `assembled.mp4`, `audio16k.wav`, `cuts.json` (each clip's number + start/end, and the screenshots).
Tell the user the order found, e.g. "1 → 2 → 3, 14 sec pauses kaate".

## 3. Transcribe → Roman Urdu
```bash
python3 reel-studio/pipeline/transcribe.py reel-studio/work/<TOPIC>/audio16k.wav reel-studio/work/<TOPIC>/words.json
```
(`--model medium` if accuracy is poor.) Then rewrite **every word in Roman Urdu** yourself
(Urdu/Hindi script → "dosto", "aaj", "targeting"), keeping English words in English and all
timings unchanged. Fix obvious mis-hearings from context. Mark 1–2 key words per sentence
`"emphasis": true`.

## 4. Plan `reel-studio/work/<TOPIC>/edit.json`
All times are seconds on the **assembled** timeline.

| Key | Rule |
|---|---|
| `titles` | Hook text, 1.5–2.5 s at the start, short CAPS, from what is said first. |
| `captions` | Roman Urdu words from step 3. |
| `zooms` | `{start,end,scale}` punch-in 1.10–1.18 on emphasis words, roughly every 3–5 s; zoom-out = zoom ends. Not during b-roll. |
| `overlays` | **Screenshots**: screenshot `N` pops up over video `N` (time range from `cuts.json`) for 2–4 s, starting where the speaker talks about it (find it in the words); voice keeps playing. `{file,start,end}` |
| `broll` | 2–3 inserts of 1.5–3 s where something concrete is mentioned, never in the first 2 s. `{file,start,end}` (image or video). Get files with `python3 reel-studio/pipeline/broll.py "<english keywords>" reel-studio/work/<TOPIC>/broll` (free: Pexels if `PEXELS_API_KEY`, else Openverse CC images). |
| `sfx` | `riser` under the hook, `whoosh` on every clip boundary and b-roll start, `click` on screenshot pop-ups, `pop`/`ding` on 1–2 emphasis words. Files in `reel-studio/assets/sfx/`, `gain_db` −8 to −12. |
| `music` | Default ON: `{"file": "reel-studio/assets/music/soft_pad.wav", "gain_db": -22}`. Only free / self-generated music, never copyrighted songs. |

Animated 2D titles are the ASS captions/titles. For a bigger 2D/3D animation, make an mp4 with a
free tool in the cloud (HTML + the pre-installed Chromium/Playwright screen-recorded, or
Remotion/HyperFrames from npm) and add it as a `broll` entry. Paid generators (Creative Claw,
OpusClip, Meshy credits) only if the user asks.

## 5. Render & check
```bash
python3 reel-studio/pipeline/reel.py render reel-studio/work/<TOPIC> reel-studio/work/<TOPIC>/edit.json reel-studio/work/<TOPIC>/out/<TOPIC>_final.mp4
```
Pull 4 frames (hook, a zoom, a screenshot, a b-roll) with `ffmpeg -ss T -frames:v 1`, look at
them, fix overlaps/typos, re-render.

## 6. Preview → changes → final
Send the mp4 with `SendUserFile` plus a short list (order, pauses removed, b-roll, screenshots, SFX).
Apply requested changes to `edit.json`/`style.json` and re-render. When the user says **final**:
copy it to the laptop at `Raw Videos\<TOPIC>\Final\<TOPIC>_final.mp4` and confirm the path.

## Rules
- Nothing is downloaded or installed on the laptop; only the final mp4 is written back.
- Never commit videos (`reel-studio/work/` is git-ignored).
- Output: 1080×1920, 30 fps, H.264 + AAC, −14 LUFS — Instagram & Facebook Reels ready.
