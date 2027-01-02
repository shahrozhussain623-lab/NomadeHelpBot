# 5 Jan "Bas boost kar do bhai" — change the BACKGROUND (user order via CEO, 2026-12-31)
For: 🎬 Video Editing · Sheroz Aims. Applies to the last test reel the user gave on 30 Dec
(`reel-studio/work/Jan05/`, draft `out/BoostClient_draft_v1.mp4`, and the clips he sends next).

The user does NOT trust a weak/fake-looking background, so:
1. Cut Sheroz out of every clip (rembg `u2net_human_seg`, same as `pipeline/behind.py`). Edges must be clean: no halo, hair and shoulders intact, keep his real shadow/feel.
2. New background = a real shop or office interior (clothes/garments shop, or a small business office counter), from a FREE source
   (Pixabay: `PIXABAY_API_KEY` is set, or Pexels/Unsplash free license). Real photo or video, NO AI drawing, no brand names or logos visible.
3. Match it to the person:
   - same light direction and colour temperature
   - slight background blur (like a phone portrait, f/2.8 feel)
   - right scale: his head at about counter height of a person standing in the shop
   - background stays still between cuts, so client and Sheroz look like they are in the same place
4. BEFORE rendering the whole reel: send the user **3 still frames (3 different backgrounds)** and let him pick one. Only then render.
   If no background looks real, say so in one line and keep the current palm-leaves look. Never deliver a fake-looking one.
5. Everything else stays as it is: current style, 10-effects pack, captions, timing.
   Handoff line `Background:` = the source + license.

## Status (Editing, 31 Dec)
- 3 stills were shown. The user picked two real stores and asked for one TRIAL video in each: pixabay.com photo 906722 (clothes store) and 97261 (boutique, blue chair). Both sent.
- These are trials only (user). He will shoot again and send the final clips; then one background is used for the real reel.
- Tool: `reel-studio/pipeline/real_background/`.

## CANCELLED by the user (2 Jan 2027)
The store background is not used. The reel uses his own place, wall covered with palm leaves. v1 of the real reel was sent on 2 Jan; waiting for his "final".
