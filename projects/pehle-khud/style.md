# Learned style — pehle-khud

Add short, dated lessons from the user's feedback here (newest last). Read before every edit.

- 2026-12-01: Name chosen: Pehle Khud (پہلے خود); profile pic #3 (star) chosen.
- 2026-12-01: No music — drones + SFX only. Urdu Nastaliq text. Pakistani B-roll; drop Indian newspaper/branding.
- 2026-12-01: HDR stock clips look washed out → always convert to SDR.
- 2026-12-01: Intro reel draft 1 (53 s) waits for his voice recording; re-time every scene to the voice.
- 2026-12-06: Profile pic / cover must use real images (e.g. Badshahi Mosque) with green tint + ✦ + Urdu text — plain text on a flat background was rejected.
- 2026-12-06: Keep credit use low: fewest steps and checks, one combined preview instead of many.
- 2026-12-06: Outro = only the ✦ پہلے خود logo, NO "Follow karein" text. End with a hard angry hit (thud + glass).
- 2026-12-06: SFX must be clearly audible (built-in whoosh/riser/pop files are very quiet — boost +10…+30 dB) and every key line gets a Urdu kinetic text animation.
- 2026-12-06: Free stock rarely has Pakistani clips (got Budapest parliament) — tell the user and ask for own clips.
- 2026-12-06: Voice must be disguised (unrecognisable) and brighter: ffmpeg `rubberband=pitch=0.84:formant=shifted`, EQ −3 dB@250 Hz, +5 dB@3.2 kHz, +4 dB@8 kHz, compressor — apply to assembled audio before render.
- 2026-12-06: B-roll must match the spoken line; if stock has nothing fitting, make an animation instead (e.g. 🤝→💔 for broken promise, tilting ⚖️ for short weight, podium silhouette for rulers). No identifiable real politicians.
- 2026-12-06: Keep SFX sparse — no SFX in the "theek hai, maan liya" beat or right before "inqilab".
- 2026-12-07: No captions while a Qur'an verse card is on screen. Start every B-roll/animation exactly on the word it shows (use word timings), never early/late.
- 2026-12-07: When stock has no Pakistani people, use the dhaba silhouette animation (`reel-studio/work/gheebat/dhaba.html` style: men in kurta at a table, one leaves / one raises a hand).
- 2026-12-08: Full-animation reel felt too flat — mix in real Pakistani B-roll (Lahore aerial, Islamabad homes, Faisal Masjid) only where it matches the line; Pixabay 'lahore'/'islamabad' work, 'badshahi mosque' returns Abu Dhabi (drop), 'karachi street' returns India (drop).
- 2026-12-09 (Analytics: skip rate 52→72→89%, viewers leave at 2–4 s) — FIRST 3 SECONDS, mandatory:
  1. Frame 0 = big Urdu hook text already on screen (no fade-in, no logo, no black) over REAL Pakistani footage (people/hands/street), never a silhouette animation in the first 3 s.
  2. Voice starts at 0.0 s (trim any lead silence). Thud/impact SFX on the first word + 1.08–1.15 punch-in zoom.
  3. A visual change every 1.5–2 s for the first 6 s. Animations only after 3 s, mixed with real B-roll.
  4. Voice disguise lighter: `rubberband=pitch=0.92:formant=shifted` (0.84 sounds unnatural); voice clearly above the drone (drone −24 dB).
  5. Brighter grade in the opening (no near-black frames). Cover/thumbnail = the hook text.
  6. Total 15–25 s; outro logo ≤ 1 s. Show the CTA text on screen at ~70% of the video.
