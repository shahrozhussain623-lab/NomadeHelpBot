#!/usr/bin/env bash
# Reel Studio health check: bash reel-studio/check.sh   (run from the repo root)
cd "$(dirname "$0")/.." || exit 1
ok(){ echo "OK    $1"; }; bad(){ echo "MISS  $1"; FAIL=1; }
command -v ffmpeg >/dev/null && ok "ffmpeg (editing)" || bad "ffmpeg"
python3 -c "import faster_whisper" 2>/dev/null && ok "faster-whisper (captions)" || bad "faster-whisper -> pip install faster-whisper"
node -e "require('playwright')" 2>/dev/null && ok "Chromium/Playwright (2D/3D animation)" || bad "playwright"
fc-list : family | grep -q "Noto Nastaliq Urdu" || { mkdir -p ~/.fonts && cp reel-studio/fonts/*.ttf ~/.fonts/ && fc-cache -f >/dev/null; }
fc-list : family | grep -q "Noto Nastaliq Urdu" && ok "Fonts (Urdu Nastaliq, Arabic, Montserrat, Bangers)" || bad "fonts"
[ -f reel-studio/assets/music/drone_dark.wav ] || python3 reel-studio/pipeline/make_assets.py reel-studio/assets >/dev/null
[ -f reel-studio/assets/sfx/whoosh.wav ] && ok "SFX pack + music" || bad "SFX pack"
code(){ curl -s -o /dev/null -m 20 -w "%{http_code}" "$@"; }
[ "$(code "https://api.openverse.org/v1/audio/?q=whoosh&page_size=1")" = 200 ] && ok "Openverse (SFX, music, images)" || bad "Openverse"
[ "$(code "https://api.polyhaven.com/assets?t=models")" = 200 ] && ok "Poly Haven (3D models)" || bad "Poly Haven"
[ "$(code "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js")" = 200 ] && ok "Three.js (3D)" || bad "Three.js CDN"
if [ -n "$PIXABAY_API_KEY" ]; then
  [ "$(code "https://pixabay.com/api/videos/?key=$PIXABAY_API_KEY&q=city&per_page=3")" = 200 ] && ok "Pixabay (B-roll videos)" || bad "Pixabay key rejected"
else bad "PIXABAY_API_KEY not loaded (open a new session)"; fi
[ -z "$FAIL" ] && echo "ALL OK" || echo "SOMETHING MISSING"
