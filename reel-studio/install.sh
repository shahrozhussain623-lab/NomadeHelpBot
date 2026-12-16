#!/usr/bin/env bash
# Installs the extra free tools from the "Coding Simplified Space" setup — in the CLOUD container
# only (never on the laptop). Safe to run again; skips what is already there.
#   bash reel-studio/install.sh            # everything
#   bash reel-studio/install.sh rembg      # one tool: whisper | ytdlp | rembg | hyperframes | remotion
set -u
want(){ [ $# -eq 0 ] || [ -z "${ONLY:-}" ] || [ "$ONLY" = "$1" ]; }
ONLY="${1:-}"
TOOLS="$HOME/.reel-tools"; mkdir -p "$TOOLS"
if want whisper && ! python3 -c "import faster_whisper" 2>/dev/null; then pip install -q faster-whisper; fi
if want ytdlp && ! command -v yt-dlp >/dev/null; then pip install -q "yt-dlp==2026.11.23"; fi
if want rembg && ! python3 -c "import rembg" 2>/dev/null; then pip install -q "rembg[cpu]==2.0.88" "rembg[cli]==2.0.88"; fi
if want hyperframes && [ ! -x "$TOOLS/node_modules/.bin/hyperframes" ]; then (cd "$TOOLS" && npm i -s --no-fund --no-audit hyperframes@0.10.1); fi
if want remotion && [ ! -x "$TOOLS/node_modules/.bin/remotion" ]; then (cd "$TOOLS" && npm i -s --no-fund --no-audit @remotion/cli@4.0.548); fi
echo "tools ready (CLIs in $TOOLS/node_modules/.bin)"

# hand tracking (text that follows his hand) — free MediaPipe Hand Landmarker, cloud only
if [ "${1:-}" = "hands" ]; then
  pip install -q mediapipe opencv-python-headless && (apt-get install -y -qq libegl1 libgles2 >/dev/null 2>&1 || true)
  mkdir -p ~/.reel-models && [ -f ~/.reel-models/hand_landmarker.task ] || curl -sfL -o ~/.reel-models/hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task
fi
