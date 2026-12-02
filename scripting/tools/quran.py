#!/usr/bin/env python3
"""Fetch a Qur'an ayah (or range) with Arabic + Urdu translations, to verify before it goes in a script.

Free public API (no key): https://alquran.cloud  — nothing is installed on the user's devices.

Usage:
  python3 scripting/tools/quran.py 68:36          # one ayah
  python3 scripting/tools/quran.py 68:36-39       # range
  python3 scripting/tools/quran.py 2:286 --ed ur.maududi
Default translations: ur.jalandhry (Fateh Muhammad Jalandhry) and ur.maududi (Tafheem-ul-Quran).
"""
import argparse
import json
import sys
import urllib.request

API = "https://api.alquran.cloud/v1/ayah/{s}:{a}/editions/{eds}"


def fetch(surah: int, ayah: int, eds: str):
    url = API.format(s=surah, a=ayah, eds=eds)
    with urllib.request.urlopen(url, timeout=30) as r:
        data = json.load(r)
    if data.get("code") != 200:
        raise SystemExit(f"Ayah {surah}:{ayah} nahi mili: {data.get('data')}")
    return data["data"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("ref", help="surah:ayah or surah:start-end, e.g. 68:36-39")
    p.add_argument("--ed", default="ur.jalandhry,ur.maududi", help="comma separated Urdu editions")
    a = p.parse_args()
    surah, ayahs = a.ref.split(":")
    start, _, end = ayahs.partition("-")
    start, end = int(start), int(end or start)
    eds = "quran-uthmani," + a.ed
    for n in range(start, end + 1):
        items = fetch(int(surah), n, eds)
        s = items[0]["surah"]
        print(f"=== {s['englishName']} ({s['name']}) {surah}:{n} ===")
        for it in items:
            print(f"[{it['edition']['identifier']}] {it['text']}")
        print()
    print("Reference format for the script: ({name}، آیت {a})".format(name=s["name"], a=ayahs))


if __name__ == "__main__":
    try:
        main()
    except OSError as e:
        sys.exit(f"API tak nahi pohnch saka: {e}")
