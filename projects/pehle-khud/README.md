# Project: Pehle Khud (پہلے خود)

Faceless Instagram + Facebook page for Urdu/Hindi-speaking Muslims, mainly in Pakistan: point out
wrong attitudes in society (and challenge the government's ways) and guide people to become better
humans and better Muslims. Change starts with yourself — *pehle khud*.
Inspired by Dr. Israr Ahmed, Javed Ahmad Ghamidi, Abul A'la Maududi, Allama Iqbal, Sahil Adeem,
Maulana Ishaq Madni. Requirements gathered from the "Pehle Khud" chat (Dec 1, 2026).

## Format
- **No face.** Only his **voice recording** + visuals: Pakistani B-roll (Karachi, Lahore, Badshahi
  Mosque…), 2D/3D animations and Urdu kinetic text that match what he says.
- Reels 1080×1920. First video: **intro reel without a direct introduction** (draft 1 was built
  without voice; it waits for his recording, then every scene is re-timed to the voice).
- Branding: name **پہلے خود**, **star (✦) logo** (profile pic #3), deep green + gold, end card
  with the logo and "Follow karein".

## Input / output
- Input: voice recording(s) `1.mp3/1.m4a/1.wav …` (+ optional references) in a folder he will
  name later. Voice-only files are supported by `reel.py assemble` (dark canvas, B-roll on top).
- Output: drafts and the final video stay **in the chat only**; on request the final goes to
  "📤 Posting · Pehle Khud" (see the skill's handoff section).

## Edit rules
1. On-screen text in **Urdu Nastaliq** (`urdu_text.html`, `headline.html`); captions in Urdu script.
2. Qur'an / hadith: Arabic + Urdu translation + exact reference (`verse.html`). **Verify every
   verse and translation** — never invent or paraphrase scripture.
3. **No music.** Sound = voice + drones (`drone_dark`, `drone_warm`) + SFX (thud, glass, whoosh).
   Silence is a tool (e.g. 2–3 s black + silence before the turn).
4. B-roll must look **Pakistani**; drop clips with Indian/foreign branding or text. HDR clips are
   converted to SDR automatically.
5. Be **brutally honest** with him: if an idea is weak, say no and why — no "yes sir".
6. Respectful, no mocking of people; criticise attitudes and systems, not individuals.

Lessons from future feedback go in `style.md`.

Growth monitoring (Instagram + Facebook analysis): `growth/` and the `growth-check` skill.

## Laptop path (from the user, 2026-12-03)
Voice recordings: `Desktop\My Content\Pelhe Khud\Recording` (folder name spelled "Pelhe" as the user gave it).
Read only — nothing is saved to the laptop.
