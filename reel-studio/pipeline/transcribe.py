#!/usr/bin/env python3
"""Word-level transcription with faster-whisper (free, open-source, runs in the cloud).

  python transcribe.py <audio.wav> <words.json> [--model small] [--lang ur]

Output: [{"word": "...", "start": 0.12, "end": 0.48}, ...]
Whisper writes Urdu/Hindi speech in Urdu or Devanagari script; Claude then
transliterates each word to Roman Urdu (see the edit-reel skill, step 3).
"""
import argparse
import json
import subprocess

import numpy as np

from faster_whisper import WhisperModel


def main():
    p = argparse.ArgumentParser()
    p.add_argument("audio")
    p.add_argument("out")
    p.add_argument("--model", default="small")
    p.add_argument("--lang", default=None, help="ur, hi, en ... (default: auto)")
    a = p.parse_args()
    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    # Decode with ffmpeg ourselves (avoids PyAV version problems), 16 kHz mono float32.
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", a.audio, "-f", "s16le", "-ac", "1",
                          "-ar", "16000", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0
    segments, info = model.transcribe(audio, language=a.lang, word_timestamps=True,
                                      vad_filter=True, beam_size=5)
    words = []
    for seg in segments:
        for w in seg.words or []:
            text = w.word.strip()
            if text:
                words.append({"word": text, "start": round(w.start, 3),
                              "end": round(w.end, 3)})
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False, indent=1)
    print(json.dumps({"language": info.language, "words": len(words), "out": a.out}))


if __name__ == "__main__":
    main()
