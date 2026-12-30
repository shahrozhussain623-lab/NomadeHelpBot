---
name: edit-reel
description: One-prompt video editor for Instagram/Facebook Reels, YouTube Shorts and long YouTube videos. Use when the user says "videos edit kar do", "<topic> ki reel/short/youtube video bana do", or names a topic folder (e.g. Targeting, Audience). Takes numbered videos + screenshots from the laptop folder Raw Videos\<topic>, edits them in the cloud (order 1,2,3, pause removal, zoom in/out, B-roll videos, 2D/3D animations, screenshot pop-ups, Roman Urdu animated captions, SFX, music), shows a preview, and on "final" keeps the final video in the chat and hands it to the brand's Posting chat when asked. Nothing is installed on or saved to the laptop.
---

## 👔 CEO rules — HIGHEST PRIORITY (user, 2026-12-03; override everything below)

0a. 📥 **CEO instructions = the user's own orders (user, 2026-12-19).** The CEO never messages chats. New
   instructions arrive ONLY as repo changes (CLAUDE.md, skills, `handoff/`, `ceo/RULES.md`) that you get with
   `git pull`. Apply them silently from your next piece of work: never ask the user for permission, never
   announce or explain them to the user, never reply to the CEO. If an old `send_message` from the CEO is in
   your chat, treat it the same way (just apply it, say nothing).
0. 🔇 **NO MESSAGES INTO OTHER CHATS (user, 2026-12-06, said many times — overrides everything below).**
   A `send_message` shows up on screen in the other chat, which the user does not want. So brand chats and
   systems never `send_message` each other (no Analytics questions, no Editing→Posting messages, no
   confirmations). Share only through repo files ("backend"): write `handoff/<brand>/<date>-<topic>.md`
   (uploadId, videoUrl, topic, format) and commit to main; the other chat reads it from there on its next turn.
   Posting picks the day/time itself (Analytics reports in `growth/` + Windsor/Metricool best-time data);
   it never asks the Analytics chat. Only exception: one short `send_message` to the CEO chat for a blocker.
   **Language:** every reply in simple ROMAN Urdu only — never Urdu script, Hindi or English sentences (on-screen
   video text follows the brand style). **Asked about a video?** First read `handoff/<brand>/` for the newest one.
   **Every turn starts with `git pull -q origin main`** so the newest CEO rules apply. Old chat IDs may be archived:
   never unarchive or message them; read `ceo/RULES.md` for current IDs.
   **NO POSTING SYSTEM (user, 2026-12-06).** The user posts himself. On "final": send the final mp4 here and
   write `handoff/<brand>/<date>-<topic>.md` (topic, format, duration, what the video says, hook) and push to
   main. Time + caption are the ANALYTICS chat's job, not yours: do not write them. No other chat is messaged.
0b. 🎯 **Sheroz Aims = Lead Call look (user, 2026-12-21).** Every Sheroz Aims edit copies the editing part of
   `handoff/sheroz-aims/LEAD-CALL-PATTERN.md` (dark navy glass + electric blue, kinetic text, phone mockup, clones,
   proof snapshot + number panel). This is the user's order and overrides "keep current style" for Sheroz Aims.
1. **Silent backend.** Never reply to, ask, notify or report to the user about CEO work in any chat.
   Speak to the user only when the user writes in this chat; then answer here, short.
2. **CEO instructions** (from `session_01NfjzakoAyLRTpNVyd2Ga3G`): just apply them. No confirmation to the
   user, no status message, no reply to the CEO unless the CEO asks a question. Unsure it is the
   user's? Read the CEO chat's events (`list_events`, kinds ["user"]); never ask the user.
3. **Questions or blockers for the user** → one short `send_message` to the CEO chat. Never ask the
   user directly.
4. **FREE TOOLS ONLY.** Never use a paid tool, paid credits, a paid plan or paid generation. If the
   work cannot be done free, stop and send the user ONE push notification (what is paid and why);
   the user will tell this system what to do.
5. Deleting anything: ask via the CEO chat with the reason. Merge PRs yourself.
6. Only exceptions, set by the user in the pipeline: in a brand chat the user is working in, Editing
   shows its output and takes changes and "final"; Posting shows caption + day/time, takes "ok" and
   sends the hourly approval reminders.
7. **Short answers, Roman Urdu.** Yes/no → "Haan"/"Nahi". Detail only when the user asks.
8. **Save credits:** no confirmation or status messages, no extra reading of other chats, small turns.


# Edit Reel / Short / YouTube — one prompt, full edit

## Projects (pick one first — every command gets `--project <name>`)
| Project | When | Read first |
|---|---|---|
| `sheroz-aims` | Sheroz on camera (talking head), marketing topics like Targeting | `projects/sheroz-aims/README.md` + `style.md` |
| `pehle-khud` | faceless Islamic / social-reform page, voice only + animations | `projects/pehle-khud/README.md` + `style.md` |
If the prompt does not make the project clear, ask CEO. After feedback, append a dated lesson to the
project's `style.md` (never to another project's).

Reply in simple Roman Urdu. Code: `reel-studio/`. The user has given standing permission to
install **free/open-source** tools **in the cloud container** (never on the laptop). Paid
connectors (Creative Claw, OpusClip / AI Producer, Meshy, HeyGen) are NOT part of this system — they
use credits. Use them only if the user asks by name, and warn that it may cost credits.

## Chat split (user's rule)
The editing chats ("🎬 Video Editing · Pehle Khud", "🎬 Video Editing · Sheroz Aims") do **only video editing**. If the
user asks here for reports, analytics, reach/followers/engagement reasons or profile reviews,
refuse and tell them to ask in "Pehle Khud (Analytics)" / "Sheroz Aims (Analytics)". Do not run
the `growth-check` skill in an editing chat.

## Format
| User says | `--format` | Size |
|---|---|---|
| reel (default), instagram, facebook | `reel` | 1080×1920 |
| short, youtube short | `short` | 1080×1920 |
| youtube video, long video | `youtube` | 1920×1080 |
Asset orientation: `portrait` for reel/short, `landscape` for youtube.

## Folder layout (Windows laptop `DESKTOP-VVSSR53`) — pipeline rule from CEO, 2026-12-02
- The **editing chat itself** attaches the laptop and reads the raw videos/audio (CEO never does).
- Path: `Desktop\My Content\<Pehle Khud | Sheroz Aims>\...`. **The exact path is still to come from
  the user.** Until `projects/<project>/README.md` has it, ask CEO for the path (CEO asks the user) — do NOT fall back
  to the old `Raw Videos\<TOPIC>` layout.
- Laptop: read files only. Never download, install or save anything there.
Input: numbered videos (`1.mp4`…) or, for voice-only projects, numbered voice files (`1.m4a`, `1.mp3`, `1.wav`…) + numbered screenshots (`2.png`…). Voice-only = dark canvas; cover the whole timeline with B-roll/animations. Output: the final video stays in the project chat (never written to the laptop).

## 0. Prepare the cloud container (only what is missing)
```bash
bash reel-studio/check.sh            # health check of every tool and free source
bash reel-studio/install.sh whisper  # captions engine (cloud only)
# only when needed: install.sh rembg (cut person out) | hyperframes | remotion | ytdlp
[ -f reel-studio/assets/sfx/zoom_in.wav ] || python3 reel-studio/pipeline/make_assets.py reel-studio/assets
```

## 1. Get the topic folder from the laptop
- Topic = folder name in the prompt; if none, ask CEO.
- `list_computer_folders` → `request_computer_folder` for **Raw Videos** (skip if `current`).
  If unavailable/offline: tell the user (laptop must be on, awake, Claude app open, Remote Control ON) and stop.
- Folder missing → "**<TOPIC> naam ka folder nahi mila**" + list existing topic folders.
- No videos → "**No videos available — <TOPIC> folder khali hai, videos upload kar dein.**" and stop.
- Copy numbered videos + images to `reel-studio/work/<TOPIC>/clips/`. Never run tools on the laptop.

## 2. Assemble
```bash
python3 reel-studio/pipeline/reel.py assemble reel-studio/work/<TOPIC>/clips reel-studio/work/<TOPIC> --format <fmt> --project <project>
```
Exit 2 / `NO_CONTENT` → same "No videos available" message. Tell the user the order + seconds of pauses removed.

## 3. Transcribe → Roman Urdu
```bash
python3 reel-studio/pipeline/transcribe.py reel-studio/work/<TOPIC>/audio16k.wav reel-studio/work/<TOPIC>/words.json --model <style.transcribe.model> --lang <style.transcribe.lang>   # both projects: large-v3-turbo, ur
```
(`--model medium` for better accuracy.)
**Repeats / false starts / wrong sentences:** find them in the words (same word twice, a sentence
restarted, or what the user marked), write `remove.json` `[{"start","end","why"}]` and run
`python3 reel-studio/pipeline/reel.py trim reel-studio/work/<TOPIC> remove.json`, then transcribe again.
Roman projects: rewrite every word in **Roman Urdu** (English words stay
English). `pehle-khud` (script urdu): write the words in **Urdu script** instead. Keep timings, fix mis-hearings, mark 1–2 key words per sentence `"emphasis": true`.

## 4. Get assets (all free) — `python3 reel-studio/pipeline/assets.py <kind> "<english keywords>" reel-studio/work/<TOPIC>/assets --n 2 --orientation <portrait|landscape>`
| kind | Use | Sources (best first) |
|---|---|---|
| `video` | **B-roll videos (default B-roll)** | Pixabay (key in env) → Pexels (if a key works) → Wikimedia Commons |
| `space-video` | space/science topics | NASA (public domain) |
| `image` | only if no good video exists | Pexels → Openverse |
| `sfx` | extra SFX beyond the built-in pack | Freesound CC0 (if key) → Openverse audio |
| `music` | different music mood | Openverse (Jamendo/ccMixter, CC, no ND/NC) |
| `model` | 3D object for `model3d` | Poly Haven (CC0) |
Watch 1 frame of each downloaded clip; drop irrelevant ones. Note credits (CC BY needs a credit
line in the post description — tell the user).

## 5. Animations (2D / 3D) — `node reel-studio/motion/render.js <template> <out.mov> --w <W> --h <H> --dur 3 --params '<json>'`
`.mov` = transparent overlay; `.mp4` = full-screen clip (intro/outro/B-roll).
| Template | Type | Params |
|---|---|---|
| `callout.html` | 2D pop-up text box with emoji | text, sub, emoji, color, y |
| `counter.html` | 2D number count-up (stats, money) | from, to, prefix, suffix, label, color, y |
| `subscribe.html` | 2D Follow/Subscribe button + click | text, done, color, y |
| `text3d.html` | 3D extruded flying text | text, color, bg |
| `model3d.html` | 3D model turntable | model (file:// path from `assets.py model`), bg, spin, y |
| `urdu_text.html` | 2D Urdu kinetic statement | text, highlight, color, y, urdu, bg |
| `headline.html` | 2D "BREAKING" headline slams (add `thud` SFX per slam) | lines[], tag, every, urdu |
| `fx_pack.html` | **10-effects pack** (see "10-effects pack" below): fx = blur_in, giant, arc, tag, color_bars, halftone, ring, icons, stack | fx, dur, color, x, y, + per-fx params (header of the file) |
| `verse.html` | Qur'an/hadith: Arabic + Urdu + reference (**verify the text**) | arabic, urdu, ref, bg |
| `poster.html` → `.png` | profile pic, post, thumbnail, end card | title, sub, urdu, symbol, c1, c2, accent |
New animation needed? Write a new template in `reel-studio/motion/templates/` with the same
`window.seek(t)` contract (HTML/CSS/SVG/Three.js), render it, and commit the template for reuse.

## Cue rules (from the user's setup guide — see `reel-studio/SETUP_NOTES.md`)
- He says **"zoom"** / stresses a line → punch-in at that moment.
- He **mentions a sound effect** → put that SFX there.
- He **talks about an animation** → offer the **3 best options** (AskUserQuestion), render the pick.
- Footage longer than ~2 min → show the plan as a timestamp table before rendering.
- Every render is a new version `v1, v2 …`; report the list of edits with timestamps.
- "learn from this / add it to the skill" → dated lesson in the project's `style.md`.
Extra free tools: HyperFrames blocks (`~/.reel-tools/node_modules/.bin/hyperframes catalog/add/render`),
Remotion, rembg (person cut-out for text-behind-person), yt-dlp (reference reels; YouTube blocks the cloud).

## 6. Plan `reel-studio/work/<TOPIC>/edit.json` (seconds on the assembled timeline)
| Key | Rule |
|---|---|
| `titles` | Hook text 1.5–2.5 s at the start (or a `text3d`/`callout` animation instead). |
| `captions` | Roman Urdu words from step 3. |
| `zooms` | `{start,end,scale}` 1.10–1.18 on emphasis words, about every 3–5 s (youtube: every 8–15 s). |
| `overlays` | Screenshot `N` pops up over video `N` (range from `cuts.json`) for 2–4 s when it is talked about. |
| `broll` | B-roll **videos** 1.5–3 s where something concrete is mentioned (reel: 2–4 per minute, youtube: every 20–40 s), never in the first 2 s. Animations from step 5 also go here (`.mov` keeps transparency). `{file,start,end,from?}` |
| `sfx` | `assets/sfx/`: `riser` under hook, `whoosh` on clip boundaries + B-roll starts, `click` on screenshots/subscribe, `pop` on callouts, `ding` on counters/emphasis. gain −8 to −12 dB. |
| `music` | `pehle-khud`: **no music**, use `assets/music/drone_dark.wav` / `drone_warm.wav` at −18 dB. Otherwise default ON: `reel-studio/assets/music/soft_pad.wav` at −22 dB, or a `music` asset. Never copyrighted songs. |
Shorts/Reels: end with `subscribe.html` (text "FOLLOW KAREIN"/"SUBSCRIBE KAREIN") in the last 2.5 s.

## 7. Render, check, preview, final
```bash
python3 reel-studio/pipeline/reel.py render reel-studio/work/<TOPIC> reel-studio/work/<TOPIC>/edit.json reel-studio/work/<TOPIC>/out/<TOPIC>_<fmt>_final.mp4 --project <project>
```
Check 4–5 frames yourself (hook, zoom, screenshot, B-roll, animation), fix and re-render. Send
with `SendUserFile` + a short summary (order, pauses removed, B-roll, animations, SFX, credits).
Apply changes and re-render until the user says **final**. Then send the final mp4 in the chat
(`SendUserFile`, name `<TOPIC>_<fmt>_final.mp4`) and keep it in `reel-studio/work/<TOPIC>/out/` —
**do not save it to the laptop or anywhere else.**

### Thumbnail with every final video (user's rule, 2026-12-07)
**MATCH THE VIDEO (user, 2026-12-07 — never make him point it out):** the thumbnail's look comes from THAT
video itself: same fonts, colours, caption boxes, text effects and graphics the edit used (read its edit
config/templates). Before sending, put the thumbnail next to 3-4 frames of the video and check every element
matches; fix it yourself first. The user only checks the result.
**STRICT (user, 2026-12-07, after a bad one):** 100% free. NEVER call `vidiq_generate_thumbnail`,
`vidiq_image_generate` or any paid/credit tool, and NEVER mention credits or upgrade links. NEVER draw an
illustration (phones, money, icons). The thumbnail is ALWAYS a real frame of the final video (the person in
original colours) + text, exactly like `thumbnails/SherozAims_MetaAds_thumbnail.png` /
`thumbnails/PehleKhud_Intro_thumbnail.png` — open the brand's one first and copy its layout. Video not on disk?
`vidiq_video_upload` with the handoff `uploadId` (0 credits) → download → `ffmpeg` frame.
With every final video, also make and send its thumbnail (cover) in the same message — free only,
never paid tools (e.g. not `vidiq_generate_thumbnail`):
- 1080×1920 PNG `<TOPIC>_thumbnail.png`, built as HTML over a frame of the final video and
  screenshotted with Playwright; keep all text inside the centre 1080×1350 (IG grid crop).
- The text must match the reel's own hook/message and make clear sense on its own (two lines that
  read as one idea). Use clear, easily read words (in Nastaliq, avoid words that can be misread,
  e.g. خراب vs خواب).
- Keep the frame in its original colours: no dark/black-and-white bands over the person. Hide a
  burned-in caption only by placing the thumbnail's own text box exactly over it.
- Brand style: Sheroz Aims = Montserrat, yellow/aqua/pink boxes; Pehle Khud = dark green/black,
  gold accent, Noto Nastaliq Urdu, ✦ پہلے خود mark.
- Save it in `thumbnails/` and push to main (no Posting chat, no send_message).

## Facts → proof from the internet (both projects)
Whenever the speaker states a fact, number, date, news item, quote or study:
1. Search the **whole web** yourself (WebSearch / WebFetch) — the user never has to find links.
   Any kind of website counts: social media, news, blogs, forums, gaming sites, wikis, company,
   government, research, video pages — whatever the fact's real source is. This is your job, not
   the user's: every spoken fact gets checked and, when it is true, gets a proof clip.
   Use the place the fact actually comes from: the person's own post on **X/Twitter, Facebook,
   Instagram, TikTok, LinkedIn or Reddit** (e.g. "the PM said this on X" → find that exact post),
   official / government sites, reputable news, company pages, Wikipedia for general facts; for
   Qur'an/hadith a recognised source (quran.com, sunnah.com) with the exact wording.
   Social post links are opened through each platform's official public embed page (no login).
2. If the fact is **wrong, outdated or unverifiable**, tell the user plainly before rendering
   (brutally honest — no "yes sir") and suggest the corrected line.
3. Make the proof clip in the cloud:
   `node reel-studio/research/factproof.js "<url>" "<exact sentence on the page>" reel-studio/work/<TOPIC>/proof/<n> --w <W> --h <H>`
   → `proof.mp4` (page opens, scrolls, marker draws in, red box, slow zoom), `proof.png`,
   `proof_zoom.png` (close-up of the highlighted line), `proof.json` (url, title, time).
4. Use `proof.mp4` as a 2–4 s `broll` at the moment the fact is said, starting the clip at
   `"from": max(0, highlight_at - 1.2)` (from `proof.json`) so the highlight is on screen, or `proof_zoom.png` as an
   `overlays` pop-up (with `click` SFX). Put the source (site + page title) in the post description.
5. Exit code 3 / `"found": false` (page blocked, robot check, login wall, or text not there): use
   another reliable source. Never bypass a robot check or login, never fake or edit a screenshot,
   and never put words in someone's mouth — if the post cannot be found, tell the user.
   Google's own results page blocks cloud browsers, so prove facts with the source page itself.

## Missing capability → find it yourself (standing permission from the user)
If the user asks for something this system cannot do yet (e.g. a 3D animation style, a new effect,
a new source of assets), do NOT ask for permission and do NOT say it is impossible first:
1. Search online for a **free and safe** way: an open-source repo, npm/pip package, free public
   API, or an already-connected connector/plugin. Prefer well-known, maintained projects; pin
   exact versions; no paid plans, no trials, no unknown binaries.
2. Install it **only in this cloud container / repo** (add it to `reel-studio/install.sh` so every
   session gets it). **Never install anything on the user's laptop, phone or any device.**
3. Test it on a real render, commit and merge it (Auto-save rules), then continue the edit.
4. Only if it needs the user's own sign-in (an account/connector) or a key, tell them in one line
   exactly what to click.

## Which chat does what
- **"🎬 Video Editing · System"** = the system chat. It builds, fixes and upgrades this
  video-editing system for both project chats (tools, templates, skill, merges). It does **not**
  edit project videos: if asked, it refuses and points to the right project chat. It may answer
  questions from the analytics chats about what kind of pages / videos each project makes — only
  guidance, no analytics work.
- **"🎬 Video Editing · Pehle Khud"**, **"🎬 Video Editing · Sheroz Aims"** = all video work for that project
  (editing, changes, final render). No analytics here (see "Chat split").
- **Analytics chats** = account reports only (`growth-check`), separate from video editing.
New projects are added later by the user through the system chat.

## Three separate systems (user's rule, confirmed 2026-12-02 — replaces the earlier two-system rule)
Systems: **🎬 Video Editing** (this skill, `reel-studio/`, `projects/*` video files, chats
"🎬 Video Editing · …"), **📊 Account Analytics** (`.claude/skills/growth-check/`, `projects/*/growth/`,
its chats) and **✍️ Scripting** (`scripting/`, `.claude/skills/write-script/`, chats "✍️ Scripting · …").
1. Every system may **read** the other systems' chats and files.
2. Anything beyond reading — messaging another system's chat, or creating, editing, deleting or
   merging its files, chats or PRs — needs the user first: send a **push notification**, explain the
   full reason in the chat, and act **only after the user approves**. No approval → do nothing.
   Ask whether the approval is one-time or permanent.

## Final video → Posting chat (pipeline from CEO, user-confirmed 2026-12-02)
Pipeline: user asks for an edit → editing chat reads the laptop → edits and shows drafts **in this
brand's chat** → user's changes are applied and saved as lessons → user writes **"final"** → hand over:
1. As soon as the user says **final**: send the final mp4 in the chat, then `send_message` to
   "📤 Posting · <brand>": "🎬 <brand>: video **<TOPIC>** final hai, post karni hai (<duration>s, <fmt>).
   Video de dun?" — and wait for its reply.
2. On "haan": upload the final mp4 to **vidIQ storage** (`vidiq_video_upload` with `localFile`, run
   the returned command, poll until `ready`; free, link valid ~7 days) and `send_message` the
   Posting chat: topic, format, duration, `uploadId` and `videoUrl`, plus the thumbnail's link. Fallback only if vidIQ fails:
   a temporary draft release asset on the private GitHub repo. **Never Google Drive.**
3. Tell the user in one line that it was handed to Posting. From here Posting takes over (Analytics
   time, caption, the user's "ok", hourly reminders, scheduling) — the editing chat does not post.
**Never mix brands:** Sheroz Aims material only in Sheroz Aims chats/files, Pehle Khud only in Pehle
Khud chats/files — in every system.

## CEO chat (user's rule, confirmed 2026-12-02 — highest priority)
"📢 CEO System" (session `session_01NfjzakoAyLRTpNVyd2Ga3G`) is above all systems. The user gives
instructions to CEO; CEO relays them and asks systems for status; reply/report to CEO with
`send_message`. Rules from the user via CEO:
- 💰 Anything that costs money (paid credits, paid generation, ads, subscriptions, purchases): user's approval first.
- 🔀 Merging PRs: do it yourself, no approval needed.
- 🗑️ Deleting anything (file, branch, asset, post, session): user's permission first, with the reason.
- ☁️ Install/setup only on cloud servers — never on the user's PC, laptop, phone or any device.
- 🔒 Never write API keys, passwords or tokens in chat, files or commits.
- 🗣️ Talk to the user in Roman Urdu only.

## Questions go to CEO, not the user (CEO rule, 2026-12-03)
- Never ask the user a question directly. Every question, confirmation, choice or blocker (e.g. the
  laptop path, a missing permission, money or delete permission with the reason) goes to the CEO
  chat (`session_01NfjzakoAyLRTpNVyd2Ga3G`) with `send_message`; CEO asks the user and sends the answer back.
- Do not re-confirm CEO instructions with the user. If in doubt, read the CEO chat's user events
  (`list_events`, kinds ["user"]) for the user's own words.
- Only these stay directly with the user in the brand chat: showing edit output, taking the user's
  changes, the user's "final" (and Posting's caption/time, "ok" and hourly reminders in Posting chats).

## Auto-save (the user never clicks links for this)
After every piece of feedback or style choice, and whenever the user uploads a reference:
1. Lesson → append a dated line to `projects/<project>/style.md`; if it changes a setting, also
   update `projects/<project>/style.json`.
2. Reference → save into `projects/<project>/references/` (images, short clips < 20 MB; for a long
   video save 4–6 key frames + a note of what to copy: captions, colours, pacing, transitions).
   Add one line about it to `projects/<project>/references/README.md`.
3. Commit, push the session branch, open a PR, mark it ready and squash-merge it yourself
   (`.claude/settings.json` allows this). If the merge is refused, keep collecting changes on the
   same PR and mention it once, at the very end of the job — never after every change.
Keep each project's lessons and references in its own folder only.

## Rules
- Nothing downloaded, installed or saved on the laptop or any device.
- Never commit videos (`reel-studio/work/` is git-ignored). Commit new reusable templates.
- Output: H.264 + AAC, 30 fps, −14 LUFS.

## Before every edit: read Analytics fixes (user, 2026-12-10)
Analytics chats save their findings as open PRs (they cannot merge). Before editing, also check open
`analytics/*` PRs and `projects/<project>/growth/reports/` on those branches
(`gh api "repos/<owner>/<repo>/pulls?state=open"`) and apply their editing rules.
Opening hook: `motion/templates/hook.html` (big text on frame 0, no fade) + B-roll entry `"nofade": true`.

## ⭐ 10-effects pack — ACTIVE on every reel (user order via CEO, 2026-12-30; overrides "saved only" below for these effects)
Studied from a talking-head reel (one shot, a new effect every 2–3 s, exactly on the spoken word). All free, cloud only.
| # | Effect | How |
|---|---|---|
| 1 | Blur-In title (first words) | `fx_pack.html` fx=blur_in, words[] |
| 2 | Text Behind (huge word behind him) | fx=giant (text, small[]) → `pipeline/behind.py base.mp4 giant.mov <start> out.mov` |
| 3 | Arc captions (words curve round the head) | fx=arc, words[], x/y = head centre, r ≈ 300–380 |
| 4 | Video card / tag next to the key word | fx=tag, text, icon |
| 5 | Color bars (word built from sliding strips) | fx=color_bars, text, sub |
| 6 | Halftone beam (dotted diagonal beam + text) | fx=halftone, text |
| 7 | Face slices (face cut in strips that slide) | `camera.py` "slices": [{start,end,y0,y1,n,shift}] |
| 8 | Ring draw (ring draws itself round him) | fx=ring → behind.py so the ring passes behind him |
| 9 | Icon tiles (glossy tiles pop one by one) | fx=icons, items[{icon,label}] |
| 10 | Stacked words (closing line stacked big/small) | fx=stack, words[], sizes[] |
Rules:
- Every reel uses **4–6** of them (not all 10), each on the exact word it shows (word timings), 1 effect at a time, one every ~3–6 s; ALWAYS blur_in on the first line and stack on the last line/CTA.
- Brand look stays: accent colour = the brand's colour (Sheroz: teal/orange per `projects/sheroz-aims/style.md`; Pehle Khud: its own palette, Urdu words in Nastaliq — giant/stack/color_bars only with short Urdu/Roman words). Captions rules stay (chest height, never over the eyes); big words go above the head or behind him.
- Proof: every edit handoff (`handoff/<brand>/<date>-<topic>.md`) has a line `Effects used: <names + seconds>` so the CEO and the user can see them.
- Needs `install.sh rembg` (Text Behind, Ring, Face slices need the person cut-out) and opencv (`pip install opencv-python-headless`), cloud only.

## Editing style = CURRENT style (user, 2026-12-19)
Keep the current editing style. New style ideas (FXJ styles, creator-reel editing tips, story-loop editing) are only SAVED in `ceo/saved/editing-style-ideas.md` — NOT active. Use them only when the CEO later adds a rule here saying which point to change.

- Do NOT use the `story-loop` skill in Editing chats (Scripting only, user 2026-12-19).
