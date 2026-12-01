---
name: edit-reel
description: One-prompt Instagram/Facebook Reel editor. Use when the user says things like "is folder se video edit kar do", "edit reel from folder X", "folder X ki videos ko reel bana do aur Y mein save karo". Fetches numbered clips (1,2,3...) from a cloud folder, edits them in order (pause removal, zoom in/out, B-roll, Roman Urdu animated captions, SFX, music, 2D/3D animation), shows a preview, and on approval saves the final reel to the folder the user named. Everything runs in the cloud; nothing is installed on the user's laptop.
---

# Edit Reel — one prompt, full edit

The user speaks Hindi/Urdu; reply in simple Roman Urdu. Engine code:
`reel-studio/pipeline/reel.py`, look: `reel-studio/style.json`, full design: `reel-studio/README.md`.

## 0. Read the prompt
Get: **input folder** (Google Drive folder name or link), **output folder** (Drive),
optional topic/hook, music yes/no, engine. Default engine = `ffmpeg` (this repo).
If the user says "Opus se" / wants the managed editor, use the **OpusClip engine** (section 8).
Ask only if the input folder is missing.

## 1. Fetch clips (cloud → this container)
- Google Drive: `search_files` with `title contains '<name>' and mimeType = 'application/vnd.google-apps.folder'`,
  then `parentId = '<folderId>' and mimeType contains 'video/'`.
  Download each with `download_file_content` into `reel-studio/work/<job>/clips/`, keeping the file names.
- Order = the first number in each file name (1, 2, 3 … 10). Tell the user the order you found.

## 2. Assemble (order + pause removal + 9:16)
```bash
python3 reel-studio/pipeline/reel.py assemble reel-studio/work/<job>/clips reel-studio/work/<job>
```
Gives `assembled.mp4`, `audio16k.wav`, `cuts.json` (clip boundaries = where transitions/SFX go).

## 3. Transcribe → Roman Urdu words
First choice that works: `faster-whisper` in this container (installed by the environment setup
script), else Creative Claw `transcribe`, else OpusClip `start_source_transcript`.
Write `words.json` = `[{"word","start","end"}]`, then **transliterate every word into Roman Urdu**
yourself (e.g. "दोस्तों"/"دوستو" → "dosto"), keeping the timings. Mark 1–2 key words per sentence
`"emphasis": true`.

## 4. Plan the edit → `reel-studio/work/<job>/edit.json`
| Key | What to put |
|---|---|
| `titles` | Hook text for the first 1.5–2.5 s (short, caps). |
| `captions` | The Roman Urdu words from step 3. |
| `zooms` | Punch-in (1.10–1.18) on emphasis words / every 3–5 s; never two in a row with the same scale. Zoom-out = end a zoom. |
| `broll` | 2–4 s inserts where a concrete thing is mentioned, never in the first 1.5 s. Files: Creative Claw `generate_image`/`generate_video`/`search_images`, OpusClip `find_broll`, or the user's own `broll/` subfolder. |
| `sfx` | Whoosh on every `cuts.json` boundary and b-roll entry, pop on titles, ding on emphasis. Make once with Creative Claw `generate_sound_effect`, keep in `reel-studio/assets/sfx/`. gain −8 to −12 dB. |
| `music` | Optional bed (Creative Claw `generate_music`), gain −22 dB. Never copyrighted songs. |
| 2D animation | Animated titles/explainers: Creative Claw `generate_html_video` or HyperFrames/Remotion → mp4, then add as a `broll` entry. |
| 3D animation | Meshy (`meshy-3d-generation` skill) or Creative Claw `image_to_3d` → render clip → `broll` entry. |

Timings are on the **assembled** timeline (seconds).

## 5. Render
```bash
python3 reel-studio/pipeline/reel.py render reel-studio/work/<job> reel-studio/work/<job>/edit.json reel-studio/work/<job>/out/<job>.mp4
```

## 6. Preview & changes
Extract 3–4 frames (`ffmpeg -ss T -frames:v 1`), look at them yourself, then send the mp4 with
`SendUserFile` and list what was done (clips order, seconds of pauses removed, b-roll, SFX).
Apply changes by editing `edit.json` / `style.json` and rendering again. Loop until the user says final.

## 7. Final → output folder
Only after the user says final: upload with Google Drive `create_file`
(`title` = `<job>_final.mp4`, `parentId` = output folder id, `contentMimeType` = `video/mp4`,
`disableConversionToGoogleType` = true, `base64Content` = `sha256:<hash>:<absolute path>`).
Create the output folder if it does not exist. Give the user the Drive link.

## 8. OpusClip engine (fully managed alternative)
Use the `aip:aip` skill: `start_project_from_attachment` with a direct-download link per clip
(or `open_upload_card`), `place_source_video` in number order, `build_captions`, `find_broll`,
`place_sound_effects`, motion assets, then `start_export` / `get_export_url`, then step 7.

## Rules
- Never install anything on the user's laptop. All work happens in this cloud container or online services.
- Do not commit videos (`reel-studio/work/` is git-ignored).
- Final file: 1080×1920, 30 fps, H.264 + AAC, −14 LUFS — ready for Instagram & Facebook Reels.
