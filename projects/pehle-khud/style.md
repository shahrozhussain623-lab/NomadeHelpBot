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

## 📊 Data lessons (Analytics diagnosis 2026-12-12) — MUST follow on every new reel
- Frame 0 = the hook text over real moving footage. Never open on an animation (Ghussa: 11% hold).
- Final cut 12–18 s; main point by second 8.
- Show "Comment mein 'Ameen' likhein" at ~60% of the reel.
- 2026-12-15: User: voice too heavy (even pitch 0.92). New disguise = raise formants, keep pitch near natural: `aresample=48000,asetrate=48000*1.09,aresample=48000,atempo=0.9174,rubberband=pitch=0.97:formant=preserved,highpass=f=110,equalizer=f=220:t=q:w=1:g=-4,equalizer=f=2800:t=q:w=1:g=3,equalizer=f=7000:t=q:w=1:g=2,acompressor=threshold=-18dB:ratio=3:attack=5:release=80` (timbre changed, not deep). Replaces the 0.84/0.92 pitch lines.
- 2026-12-15: User picked voice "A" (unrecognisable, not heavy) — USE THIS from now on, it replaces every older voice line: `aresample=48000,asetrate=48000*0.88,aresample=48000,atempo=1.1364,rubberband=pitch=1.28:formant=preserved,highpass=f=100,equalizer=f=250:t=q:w=1:g=-3,equalizer=f=3000:t=q:w=1:g=3,acompressor=threshold=-18dB:ratio=3:attack=5:release=80` (formants −12%, pitch +10%). The 2026-12-15 "raise formants 1.09" setting was still recognisable — never use it. When changing the voice again, send 3 short samples (A/B/C) and let the user pick.
