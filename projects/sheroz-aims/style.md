# Learned style — sheroz-aims

Add short, dated lessons from the user's feedback here (newest last). Read before every edit.

- 2026-11-30: Remove repeated words (e.g. 0:08) and wrong sentences he points out (e.g. 0:41).
- 2026-11-30: Screenshots slightly lower, just under his hand; later "thora sa uper" — tiny moves only.
- 2026-11-30: Pop-ups above the head are good. Last CTA ("aisi mazeed updates ke liye") at the bottom under the hand.
- 2026-11-30: Captions were too small/plain → bigger, formal + funky mix, Box style.
- 2026-12-01: No colour grade/filter — original camera colours.
- Drafts stay in chat; save to PC only after "final".

## Imported from the laptop editing skill (style.md, Nov 30 – Dec 1, 2026) — exact values
- Transcribe Urdu/Hinglish with Whisper `large-v3-turbo`, language `ur`; captions in Roman Urdu.
- Screenshots / proof images in the lower part of the frame, below the hands: bottom edge ~160 px above the frame bottom, never over the face/head (`overlay_bottom: 160`, `overlay_max_h: 600`).
- Check every cut for repeated words / false starts (also across cuts); a sentence said wrong → cut the whole sentence.
- 1080×1920. Callout pop-ups in the sky/top strip above the head. End "follow" CTA card at the bottom under the hands. Captions at chest height (~y 1060). Emoji pops beside the head, not on it.
- SFX: pops on callouts, whoosh on screenshot entrances, soft ding on reveal lines.
- Captions = "Box" (v4, chosen): white Montserrat 800 ~70 px, 8 px black outline, sentence case, unspoken words ~72% opacity; keywords CAPS Montserrat 900 ~82 px, dark text in rounded colour boxes cycling yellow / aqua / pink, slight tilt, bounce-in (`look: kbox`). v3 Poppins 56/72 px was too small; plain all-caps stroked captions were "not up to the mark".
- No colour filter by default (v5). If a look is asked for, show 3 stills first and keep it subtle.
- B-roll cutaways on lines that describe an action / person / tool: portrait, ~1.7–2.4 s, 0.12 s fades + whoosh.
- Drafts only in chat; save to the PC only when he says final. When he is unsure about a look, show 3 style stills side by side before rendering.
- 2026-12-03 (Meta Ads reel): cut the start where he sets the mic; cut doubled words at clip joins (e.g. a second "pehle"); no noise blobs at the start of a clip (makes a weird cut).
- 2026-12-03: a repeated phrase like "interesting right?" said twice → keep only one.
- 2026-12-03: NO click/odd sound on screenshot pop-ups — at most a very soft whoosh (−17 dB).
- 2026-12-03 (updated): zoom in/out MAX 2–3 times per video, only on the most important points — always the hook, then the 1–2 key moments (e.g. the main claim and the result reveal). Never random zooms. Music hits on them: riser before a suspense zoom.
- 2026-12-03: always add real B-roll videos (Pixabay) on lines about an action/person/tool — callouts alone are not enough.
- 2026-12-03: every zoom gets a sound — `zoom_in.wav` (rising swoosh) just before the punch-in, `zoom_out.wav` (falling swoosh) as it eases out.
- 2026-12-03: speed the talking footage up a little (≈1.12×, video + audio together, pitch kept with atempo).
- 2026-12-07: speed 1.12× was too fast → use ≈1.05×.
- 2026-12-07: pop-ups/labels lower than the very top edge (≈17–24 % from the top, not 6 %).
- 2026-12-07: never cut the last word — keep the full ending plus ~0.6 s tail.
- 2026-12-07: NEW default look = the "Recent work" reference style (see references/recent-work-style): `captions_glow.html` captions (white, small, glow; key word = red italic chip), `list_cards.html` for numbered steps / stats, `glow_label.html` for hooks and questions, `tint_flash.html` red flash + ⚠ on suspense. Red accent #E21B1B / #FF2A2A.
- 2026-12-07: info widgets (stat cards, numbered steps) go to the SIDE of his head (left or right, wherever there is room), never over the face; small (size ≈48, max width ≈200–220 px). Make them look like they are behind him with `reel-studio/pipeline/behind.py` (person cut-out via rembg), but the text itself must stay visible.
- 2026-12-07: B-roll only where it really fits — no "likes" heart B-roll, no random girl/phone or shopping-cartoon clips.
- 2026-12-07: important short lines ("lekin orders nahi aaye", "lekin kyun?") should not rush past — play them a touch slower (≈0.95×) than the rest.
- 2026-12-08 (Lead call video): NEW look on request = "tech" style mixed from 3 reference reels (Instagram DghsG8Th6Bo after-part, DgXSJ5ZTQyM, DgUaFJozpe7): kinetic type above the head (small italic serif lead words in dark navy with white glow + big bold Inter key word, blur-in; key in electric-blue chip, red chip only for loss), dark-glass UI cards, phone mockup with changing screens, full-screen dark tech panel for a stat (counter), CTA pill. Colours: dark navy glass + electric blue #2F7BFF / cyan #3DE0FF (tech more than friendly); red #FF4D5E only for warning/loss. Template `motion/templates/tech_timeline.html`.
- 2026-12-08: background is NEVER changed. Side moves = zoom-pan of the real frame (`pipeline/camera.py`, s≈1.45, dx ±240); clones = rembg cut-out copies of him on the same real background (user approved). Copy only the style of references, never 100%.
- 2026-12-08: facts on screen use the verified source number (HBR 2011: within 1 hour ≈7x) even if he says it loosely; voice stays as recorded.
- 2026-12-08 (v2 feedback): joins looked like "2 separate clips" + stray frames at take ends. Fix = assemble by hand from silencedetect (-32 dB, 0.25 s): keep only speech, cut only real pauses (>0.6 s), pad 0.1 s start / 0.15–0.45 s end, 20–30 ms audio fades; at EVERY cut switch framing (e.g. 1.0 ↔ 1.12/1.28 or a side shift) so a jump reads as an intentional cut; never the same framing on both sides of a cut; let a full-screen panel cover a cut when possible.
- 2026-12-08: never dark/black caption text on the outdoor background — lead words = white with dark navy outline (7 px) + shadow.
- 2026-12-08 (v3, STRICT, user): trim ONLY the start of the first clip if asked, the end of the last clip, and the useless bits at merge points (between clips). NEVER cut pauses or anything inside a clip — he keeps them deliberately (e.g. the opening shot, the pause before "customer gaya"). He will say himself if a long pause must go. Speed back to normal 1.0× ("too fast" at 1.05×).
- 2026-12-08: research proof = real web snapshot (factproof.js) shown full-screen just BEFORE the stat animation (snapshot first, then the animation in its own place, unchanged). hbr.org blocks cloud browsers → used BYU ScholarsArchive record of the same HBR article.

## 📊 Data lessons (Analytics diagnosis 2026-12-12) — MUST follow on every new reel
- First frame = the loss/result line on screen + spoken at once. No intro, no logo/animation opening.
- Final cut 15–25 s; cut anything outside the one point.
- One CTA end card: "Jis dost ke ads chal rahe hain, usko bhejo".
- 2026-12-15 (STRICT, user): text/chip colours follow the TOPIC. Platform-specific video → that platform's brand colours: Google = #4285F4 blue / #EA4335 red / #FBBC05 yellow (dark text) / #34A853 green; Meta = #0866FF/#0081FB blue; TikTok = #25F4EE cyan / #FE2C55 pink-red on black; Snapchat = #FFFC00 yellow (dark text). General marketing → the brand tech look (dark navy + electric blue, red only for loss). Always solid chips / outlined text so colours stay visible on the outdoor background; panels stay dark. Pass them as `theme` in tech_timeline params.
- 2026-12-16 (style study, user's 3 reels: DfyeGBQzjfm "5 easy edits", DgSso8CThGm / Def_oOUzJeS "17 Claude video effects"): copy the EFFECTS they recommend, not their own look. Toolbox now: serif+bold font pairing moved around the frame; blank colour screen between clips for a key line; SFX on transitions/text/key movements; zoom-ins + text animation; orbit cards around him (front/back via rembg); phone mockup; checklist; chart grow; headline/UI cards; cover-story giant text BEHIND his head (behind.py); doodle-boil white outline + jittery doodles (camera.py "outlines"); vertigo/digital zoom punch. Mix 4–6 per reel, never all.
- 2026-12-16 (user): when his hand moves from one side to the other on a point (e.g. "pehle problem… phir product"), the text FOLLOWS HIS HAND — `pipeline/handtrack.py` (MediaPipe, `install.sh hands`) → `follow` event in tech_timeline.
- 2026-12-16 (v2, STRICT): captions NEVER above his head — eyes stay on his face, nobody reads text up there. Kinetic captions sit at chest height (y≈1300–1330, under the face, inside the IG crop); move cards so they don't clash. Giant "cover" words go fully above the head (only hair may overlap), not hidden behind the face.
- 2026-12-16: a CTA he points at ("follow karo" with finger down) sits just UNDER his finger, tracked with handtrack.py (camera zoom applied to the track).
- 2026-12-17 (user): raw footage looked "off" → light grade wanted. Tested 5 looks; chosen default = subtle teal-orange: `eq=contrast=1.08:saturation=1.05,colorbalance=rs=-0.04:bs=0.06:rh=0.05:bh=-0.04,unsharp=5:5:0.6` on the footage only (never on graphics). (Replaces the old "no filter" rule.)
- 2026-12-17: music was too quiet → use a real upbeat instrumental (Openverse/Jamendo, check no vocals with Whisper) at about −11 dB with sidechain ducking under the voice; credit the track in the post description (CC BY).
- 2026-12-17 (STRICT): proofs must be RECENT — current year, latest months if possible. Never show an old year (e.g. 2021). If only an old source exists, use the newest that supports the point; never edit the date text in a screenshot — crop/zoom past it instead. Remove cookie banners before the snapshot.
- 2026-12-17 (v4, user: "miyana-ravi"): the v3 grade was too saturated and the music too loud. Defaults now: grade `eq=contrast=1.05:saturation=0.94,colorbalance=rs=-0.02:bs=0.03:rh=0.025:bh=-0.02,unsharp=5:5:0.5` (close to raw, just cleaner). Music bed ≈ −39 LUFS (≈23 dB under the voice; user lowered it twice on 2026-12-17): measure the track with ebur128 and set volume = −39 − track_LUFS (e.g. a −8 LUFS track → −31 dB), light ducking (ratio 2.5). Never near-silent, never competing with the voice.
- 2026-12-17: giant cover word sits JUST above his head (bottom edge a few px above the hair), not high in the sky.
- 2026-12-19 (CEO/FXJ, views fell): Sheroz = "Bold Captions": word-by-word captions at chest (captions_kbox, Montserrat Black, white + ONE accent #FFD400 on dark #0D0D0D, max 3 words), hook as big text on frame 0, steps on screen, pattern interrupt every 5–8 s, keyword CTA box at the end (e.g. DM karo "GUIDE"). 2 fonts locked (Montserrat captions + Inter titles), 3 colours locked (dark, white, yellow) — this replaces the per-platform colour rule for Sheroz. Still: never cut inside clips (user's own strict rule) — cover long pauses with a graphic beat instead.
- 2026-12-19 (user in this chat, overrides "saved/not active"): apply the saved FXJ + story-loop editing ideas on his videos: punch-in zoom (+8%) with zoom SFX on key words, soft pop on every highlighted caption word, a 0.5 s full-screen accent "snap" card (e.g. "HAL 👇") on the turn to the solution, biggest payoff = the CTA box, bigger. A long pause he points out may be shortened (keep ~0.8 s) and turned into suspense: slow push-in + riser, then a hit (thud) on the reveal.

## 2026-12-20 — studio background (user WARNING) + smooth cut-out
- User asked: white / aesthetic studio background + REALLY use the reference-reel fonts, effects and animations (ISerif italic lead + Inter 900 key with yellow chip, poster wall behind him, cover word behind head, vertigo, colour snap screen, side moves, doodle outline). Tool: `pipeline/studio.py`.
- Cut-out must be SMOOTH: no flicker, no person half-vanishing, no faint old background. studio.py now uses a temporal median (5 frames, never across clip joins → pass `cuts`), fills holes inside the body, firm edges, and `drop_hue` to cut leaves the model glues to him. Always check frame strips around fast hand moves and every clip join before sending.
- 2026-12-20: the AI cut-out (rembg) was still not clear in parts. Best path: the user gives the SAME clips with the background removed on green (#00FF00, e.g. Canva) → `studio.py` with `"matte":"green_assembled.mp4"` (green clips cut exactly like the edit) = chroma key + edge despill, solid and smooth. Prefer this whenever he does a studio background.
- 2026-12-20: "aesthetic studio" must be OBVIOUS on a phone — a real-looking set (wood slats, warm LED, glow ring behind the head, shelves, lamps, plant, slight blur = depth), not a faint beige wall/arch (user: "its just a plain background"). Template: `motion/templates/studio_set_creator.html` → `bg_image`. On a dark set: side text white, back-layer giant words white.
- 2026-12-20 (user picked the PLAIN + OUTLINE look): always add a VISUAL hook on frame 0, not just text (e.g. face close-up snapping out + money rain behind him). Clones of him are wanted (studio.py "clones": people arriving, a customer clone sliding away on "chala gaya", clones on both sides for "confusion"). Suspense beat: on the word before the reveal ("to") punch-zoom to a close-up + suspense boom + heartbeat (assets/sfx) + music dips.

## 2026-12-20 — STANDING ORDER from the user: apply to EVERY video (STRICT)
Reference reels (downloads in the editor's scratch; re-download if gone). Copy their style, keep HIS colours (dark #0D0D0D / white / yellow #FFD400 unless he decides otherwise):
1. **Bottom 4** — DghsG8Th6Bo (after part) ×2, DgXSJ5ZTQyM, DgUaFJozpe7: copy TEXT style, FONT style, CAPTION style, ANIMATION and EDITING style:
   - Text block at the TOP third (just above his head; he is placed a bit smaller, ~s .68, lower in frame): small italic serif line (ISerif, word-by-word blur reveal) + BIG bold sans key word (Inter 900, dark charcoal, letters blur in left→right), optional small serif sub-line under it. No word-by-word bottom captions.
   - Side pop-ups next to him: dark rounded UI cards (lists, toggles, stats, counters), phone pop-up, MAPS with pins, clones of him at the sides, labels joined by a line that runs behind him, gauge/arc behind the head, giant condensed word behind his head with blur-in letters, dark full-screen panels, bottom CTA bar (icon square + "DM karo …" + serif sub-line).
2. **Middle 2** — DgSso8CThGm, Def_oOUzJeS: copy the EFFECTS: couch wall (clones), orbit, UI world, frame break, digital zoom, phone mockup, checklist, headline wall, zoom-through cut, chart grow, pull-back reveal, paper cut, doodle boil, vertigo, cover story, glass type. Use only the ones the topic needs (≈5–8 per reel), never all.
3. **Top 1** — DfyeGBQzjfm (girl, "5 easy edits"): take TEXT POSITIONING + MOVING text around the frame, FONT PAIRING (2 different fonts in one phrase — keep our font style, only the pairing idea), blank colour screen beat, BACKGROUND MUSIC and SFX rules:
   - Music: a DIFFERENT track for every video that matches its mood, VERY low (just engaging, never competing): ≈ −41 LUFS bed (volume = −41 − track LUFS), ducked under the voice.
   - Transition SFX yes, but NOT too many (whooshes on scene changes, soft pops on key words, one hit on the reveal).
