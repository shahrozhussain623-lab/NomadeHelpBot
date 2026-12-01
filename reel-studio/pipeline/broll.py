#!/usr/bin/env python3
"""Free B-roll finder.

  python broll.py "<search words>" <out_dir> [--n 1] [--video]

Sources (all free):
  * Pexels photos/videos  — used when PEXELS_API_KEY is set (free key from pexels.com/api)
  * Openverse (openverse.org) — free CC-licensed images, no key needed (fallback)
Prints JSON with downloaded file paths and their licence / credit.
"""
import argparse
import json
import os
import re
import urllib.parse
import urllib.request

UA = {"User-Agent": "reel-studio/1.0"}


def get_json(url, headers=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def download(url, path):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
        f.write(r.read())
    return path


def pexels(q, n, video, key):
    h = {"Authorization": key}
    qs = urllib.parse.urlencode({"query": q, "per_page": n, "orientation": "portrait"})
    if video:
        data = get_json(f"https://api.pexels.com/videos/search?{qs}", h)
        out = []
        for v in data.get("videos", [])[:n]:
            files = sorted((f for f in v["video_files"] if f.get("height")),
                           key=lambda f: abs(f["height"] - 1920))
            out.append((files[0]["link"], "mp4", f"Pexels / {v['user']['name']}"))
        return out
    data = get_json(f"https://api.pexels.com/v1/search?{qs}", h)
    return [(p["src"]["portrait"], "jpg", f"Pexels / {p['photographer']}")
            for p in data.get("photos", [])[:n]]


def openverse(q, n):
    qs = urllib.parse.urlencode({"q": q, "page_size": n * 3, "license_type": "commercial",
                                 "mature": "false"})
    data = get_json(f"https://api.openverse.org/v1/images/?{qs}")
    out = []
    for r in data.get("results", []):
        ext = (r.get("filetype") or "jpg").lower()
        if ext not in ("jpg", "jpeg", "png", "webp"):
            continue
        out.append((r["url"], ext, f"{r.get('creator') or 'unknown'} / "
                    f"CC {r.get('license', '').upper()} via Openverse"))
        if len(out) == n:
            break
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("query")
    p.add_argument("out_dir")
    p.add_argument("--n", type=int, default=1)
    p.add_argument("--video", action="store_true")
    a = p.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    key = os.environ.get("PEXELS_API_KEY")
    hits = pexels(a.query, a.n, a.video, key) if key else []
    if not hits:
        hits = openverse(a.query, a.n)
    slug = re.sub(r"[^a-z0-9]+", "_", a.query.lower()).strip("_")[:40]
    results = []
    for i, (url, ext, credit) in enumerate(hits):
        path = os.path.join(a.out_dir, f"{slug}_{i + 1}.{ext}")
        try:
            download(url, path)
            results.append({"file": path, "credit": credit})
        except Exception as e:  # noqa: BLE001 - skip broken links
            results.append({"error": str(e), "url": url})
    print(json.dumps(results, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
