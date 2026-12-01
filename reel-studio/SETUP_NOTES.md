# Setup notes — "Coding Simplified Space setup (Video Editing)" (saved 2026-12-01)

The user set up a video-editing system on the Windows laptop from the guide
`CodingSimplifiedSpace_Claude_Video_Editing_Setup.pdf`. This file keeps everything important from
that chat, and maps each piece to its **cloud** equivalent here. Nothing is installed on any of the
user's devices from this repo.

## 1. Editing workflow (from the guide)
1. **Intake**: copy raw clips into a job folder, probe them (duration, fps, resolution, audio). Never touch originals.
2. **Transcribe** with word timestamps.
3. **Plan the edit (EDL)**: keep-ranges (cut dead air > ~0.4 s, ums, false starts, repeated takes — keep the last good take) + events: zoom, sfx, music, animation, broll, caption.
4. **Cut**, 5. **Animate**, 6. **Sound** (music ducked under voice, SFX at cues, −14 LUFS / TP −1.5), 7. **B-roll** (royalty-free only, note the source).
8. **Render** `vN.mp4`, report path, duration and the list of edits with timestamps.
9. **Review loop**: user sends timestamped notes ("0:12 reduce that whoosh") → `v(N+1)`.
10. **Learn**: when the user says "learn from this / add it to the skill", append short, dated, generalised lessons to the project's `style.md`; remove lessons he later contradicts; never repeat a recorded mistake.

### Cue rules (spoken by the user in the video)
- He says **"zoom"** or stresses a key line → punch-in 1.0 → 1.15 over ~0.25 s at that moment.
- He **mentions a sound effect** → add a matching SFX there.
- He **talks about an animation** → offer the **3 best options** from the animation library, render the chosen one (first one if he doesn't choose).
- Clip longer than ~2 min → show the edit plan as a short table with timestamps before rendering.

### Animation library (pick the best 3 when animations are mentioned)
1. Kinetic title pop (scale 0.8 → 1 + fade, 0.3 s) — ASS titles / `urdu_text.html`
2. Lower-third slide-in with accent bar — write as a template when first needed
3. Highlight-box / underline callout on a keyword — `callout.html`
4. Number / stat counter — `counter.html`
5. Emoji / icon pop with bounce — `callout.html` (emoji)
Plus here: `headline.html`, `verse.html`, `text3d.html`, `model3d.html`, `subscribe.html`, HyperFrames blocks.

## 2. Tools: laptop setup → cloud here
| Job | On the laptop (already installed there, ~7.2 GB) | In the cloud (this repo) |
|---|---|---|
| Cut / finish | FFmpeg 9.1 | ffmpeg (pre-installed) |
| Transcribe | Parakeet (English only, timing) + Whisper / faster-whisper | faster-whisper (`install.sh whisper`) |
| Motion graphics | HyperFrames 0.10.1 (~450 registry blocks) + Remotion | own `motion/render.js` templates, **HyperFrames 0.10.1** and **Remotion CLI 4.0.548** (`install.sh hyperframes` / `remotion`, in `~/.reel-tools`) |
| Cut person out of background | rembg | **rembg** (`install.sh rembg`; first run downloads a ~1 GB model into the cloud) |
| Reference reels | yt-dlp | **yt-dlp** (`install.sh ytdlp`). YouTube blocks cloud servers ("confirm you're not a bot"); for YouTube references ask the user to send the file or link from another site |
| B-roll | browser (Pexels/Pixabay) | `assets.py` (Pixabay key, Wikimedia, NASA, Openverse, Poly Haven) |
| Music / SFX | YouTube Audio Library / Pixabay folders | `make_assets.py` (self-made, copyright-free) + Openverse/Freesound |
| Screen recording | OBS Studio (user records himself) | — (send the recording) |

## 3. Connectors and plugins (account level, nothing on the PC)
- Connected and working (credit/free-plan limits): **vidIQ**, **Creative Claw** (100 credits), **AI Producer by OpusClip** (free for a limited time), **Adobe** (free plan / guest limits). Paid usage only when the user asks.
- Suggested free connectors, not connected yet: **Cloudinary** (free plan), **Riverside** (free plan, watermark).
- Plugins offered: **YouTube Transcriber** (free), **TubeAlfred YouTube** (limits unclear), **claude-code-setup** (official Anthropic), **Task Observer** (corrections → lasting rules). Closest matches only for "Grill Me" (`grill`) and "Claude Mem" (`claude-memory`).
- **OmniRoute** was deliberately NOT installed: it reroutes all Claude traffic through a local program — a security/settings risk.
- Left out as paid / trial-only: Cardboard, Eddie AI, Scriptivox, transcribe.so, Tella, Epidemic Sound.

## 4. App / device notes
- Mobile access to a laptop chat needs **Remote Control ON** for that chat, the laptop **on and awake** with the Claude desktop app open. Cloud sessions (like this repo's) work from any device without the laptop.
- Permissions: the user switches new sessions to **Auto** himself (Claude may not change its own permission settings).
- Laptop workspace: `C:\Users\Sheroz\VideoEditing\` (`raw/ music/ sfx/ broll/ jobs/<date>_<name>/`); laptop skill: `C:\Users\Sheroz\.claude\skills\youtube-video-editing\` with `style.md`.
