#!/usr/bin/env python3
"""Free asset finder: B-roll VIDEOS, images, SFX, music, 3D models.

  python assets.py video  "city traffic night" <out_dir> [--n 2] [--orientation portrait|landscape]
  python assets.py image  "laptop desk"        <out_dir>
  python assets.py sfx    "whoosh"             <out_dir>
  python assets.py music  "calm piano"         <out_dir>
  python assets.py model  "chair"              <out_dir>     # 3D glTF for motion/3d-model.html

Sources, best first (every one is free):
  video : Pexels Videos (needs free key*) -> Pixabay Videos (free key, env PIXABAY_API_KEY)
          -> Wikimedia Commons (no key).   `space-video` = NASA (public domain)
  image : Pexels* -> Openverse (no key, CC)
  sfx   : Freesound* (CC0 filter) -> Openverse audio (no key, CC)
  music : Openverse audio, category music (Jamendo / ccMixter / Freesound, CC)
  model : Poly Haven (CC0, no key)
  * Pexels / Freesound keys are attached by the cloud network proxy (or env PEXELS_API_KEY /
    FREESOUND_API_KEY). Without them the no-key sources are used automatically.
Prints JSON: [{"file", "source", "credit", "license"}]. Keep credits for the video description.
"""
import argparse
import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request

UA = "reel-studio/1.0 (free asset finder)"


def http_json(url, headers=None, tries=3):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == tries - 1:
                raise
            time.sleep(3 * (i + 1))


def download(url, path, tries=4):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=180) as r, open(path, "wb") as f:
                while chunk := r.read(1 << 20):
                    f.write(chunk)
            return path
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == tries - 1:
                raise
            time.sleep(5 * (i + 1))


def to_sdr(path):
    """HDR stock clips look washed out on phones: tone-map them to normal SDR (BT.709)."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=color_transfer", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    if r.stdout.strip() not in ("smpte2084", "arib-std-b67"):
        return path
    tmp = path + ".sdr.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-vf",
                    "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,"
                    "tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p",
                    "-c:v", "libx264", "-crf", "18", "-an", tmp], check=True)
    os.replace(tmp, path)
    return path


def qs(**kw):
    return urllib.parse.urlencode({k: v for k, v in kw.items() if v is not None})


# ---------------------------------------------------------------- video
def pexels_auth():
    key = os.environ.get("PEXELS_API_KEY")
    # Without an env key the proxy may inject the saved credential.
    return {"Authorization": key or "proxy-injected"}


def v_pexels(q, n, orient):
    d = http_json("https://api.pexels.com/videos/search?" +
                  qs(query=q, per_page=n * 2, orientation=orient, size="medium"), pexels_auth())
    target = 1920 if orient == "portrait" else 1080
    out = []
    for v in d.get("videos", []):
        files = [f for f in v["video_files"] if f.get("height") and f.get("file_type") == "video/mp4"]
        if not files:
            continue
        f = min(files, key=lambda f: abs(f["height"] - target))
        out.append((f["link"], "mp4", "Pexels", v["user"]["name"], "Pexels License (free)"))
    return out[:n]


def v_pixabay(q, n, orient):
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        return []
    d = http_json("https://pixabay.com/api/videos/?" + qs(key=key, q=q, per_page=max(3, n * 2),
                                                            safesearch="true"))
    out = []
    for h in d.get("hits", []):
        v = h["videos"].get("large") or h["videos"].get("medium")
        if v and v.get("url"):
            out.append((v["url"], "mp4", "Pixabay", h.get("user", ""), "Pixabay License (free)"))
    return out[:n]


def v_wikimedia(q, n, orient):
    d = http_json("https://commons.wikimedia.org/w/api.php?" + qs(
        action="query", generator="search", gsrsearch=f"{q} filetype:video", gsrnamespace=6,
        gsrlimit=n * 4, prop="imageinfo", iiprop="url|extmetadata|size", format="json"))
    out = []
    for page in (d.get("query", {}).get("pages", {}) or {}).values():
        info = (page.get("imageinfo") or [{}])[0]
        url, meta = info.get("url"), info.get("extmetadata", {})
        if not url or info.get("duration", 99) < 2:
            continue
        lic = meta.get("LicenseShortName", {}).get("value", "CC")
        if "NC" in lic or "ND" in lic:
            continue
        artist = re.sub("<[^>]+>", "", meta.get("Artist", {}).get("value", ""))[:60]
        out.append((url, url.split("?")[0].rsplit(".", 1)[-1].lower(), "Wikimedia Commons", artist, lic))
    return out[:n]


def v_nasa(q, n, orient):
    d = http_json("https://images-api.nasa.gov/search?" + qs(q=q, media_type="video"))
    out = []
    for item in d.get("collection", {}).get("items", [])[: n * 2]:
        try:
            files = http_json(item["href"])
        except Exception:  # noqa: BLE001
            continue
        mp4 = [u for u in files if u.endswith("~medium.mp4")] or \
              [u for u in files if u.endswith(".mp4")]
        if mp4:
            out.append((mp4[0].replace("http://", "https://"), "mp4", "NASA",
                        "NASA", "Public domain"))
        if len(out) == n:
            break
    return out


# ---------------------------------------------------------------- image
def i_pexels(q, n, orient):
    d = http_json("https://api.pexels.com/v1/search?" +
                  qs(query=q, per_page=n, orientation=orient), pexels_auth())
    key = "portrait" if orient == "portrait" else "landscape"
    return [(p["src"][key], "jpg", "Pexels", p["photographer"], "Pexels License (free)")
            for p in d.get("photos", [])[:n]]


def i_openverse(q, n, orient):
    d = http_json("https://api.openverse.org/v1/images/?" +
                  qs(q=q, page_size=n * 3, license_type="commercial,modification", mature="false"))
    out = []
    for r in d.get("results", []):
        ext = (r.get("filetype") or "jpg").lower()
        if ext in ("jpg", "jpeg", "png", "webp"):
            out.append((r["url"], ext, "Openverse", r.get("creator") or "",
                        f"CC {r.get('license', '').upper()}"))
    return out[:n]


# ---------------------------------------------------------------- audio
def a_freesound(q, n, orient):
    key = os.environ.get("FREESOUND_API_KEY")
    hdr = {"Authorization": f"Token {key or 'proxy-injected'}"}
    d = http_json("https://freesound.org/apiv2/search/text/?" + qs(
        query=q, filter='license:"Creative Commons 0" duration:[0 TO 8]',
        fields="name,username,license,previews", page_size=n, sort="rating_desc"), hdr)
    return [(r["previews"]["preview-hq-mp3"], "mp3", "Freesound", r["username"], "CC0")
            for r in d.get("results", [])[:n]]


def a_openverse(q, n, orient, category=None):
    d = http_json("https://api.openverse.org/v1/audio/?" + qs(
        q=q, page_size=n * 3, license_type="commercial,modification", category=category))
    out = []
    for r in d.get("results", []):
        if r.get("url"):
            ext = (r.get("filetype") or "mp3").lower()
            out.append((r["url"], ext, f"Openverse/{r.get('source', '')}",
                        r.get("creator") or "", f"CC {r.get('license', '').upper()}"))
    return out[:n]


# ---------------------------------------------------------------- 3D
def m_polyhaven(q, n, orient):
    assets = http_json("https://api.polyhaven.com/assets?t=models")
    words = q.lower().split()
    scored = sorted(((sum(w in (k + " " + " ".join(v.get("tags", []) + v.get("categories", [])))
                          for w in words), k) for k, v in assets.items()), reverse=True)
    out = []
    for score, key in scored[:n]:
        if not score:
            break
        files = http_json(f"https://api.polyhaven.com/files/{key}")
        g = files.get("gltf", {}).get("1k", {}).get("gltf")
        if g:
            out.append((g["url"], "gltf", "Poly Haven", key, "CC0",
                        {p: i["url"] for p, i in g.get("include", {}).items()}))
    return out


CHAINS = {
    "video": [v_pexels, v_pixabay, v_wikimedia],
    "space-video": [v_nasa],
    "image": [i_pexels, i_openverse],
    "sfx": [a_freesound, lambda q, n, o: a_openverse(q, n, o, "sound_effect"),
            lambda q, n, o: a_openverse(q, n, o)],
    "music": [lambda q, n, o: a_openverse(q, n, o, "music")],
    "model": [m_polyhaven],
}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("kind", choices=list(CHAINS))
    p.add_argument("query")
    p.add_argument("out_dir")
    p.add_argument("--n", type=int, default=1)
    p.add_argument("--orientation", default="portrait", choices=["portrait", "landscape"])
    a = p.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "_", a.query.lower()).strip("_")[:40]
    results, tried = [], []
    for fn in CHAINS[a.kind]:
        if len(results) >= a.n:
            break
        try:
            hits = fn(a.query, a.n - len(results), a.orientation)
        except Exception as e:  # noqa: BLE001 - try the next free source
            tried.append(f"{getattr(fn, '__name__', 'source')}: {e}")
            continue
        for h in hits:
            url, ext, src, credit, lic = h[:5]
            ext = re.sub(r"[^a-z0-9]", "", ext.lower())
            ext = {"mp32": "mp3", "jpeg": "jpg"}.get(ext, ext)
            base = os.path.join(a.out_dir, f"{a.kind}_{slug}_{len(results) + 1}")
            try:
                if a.kind == "model":
                    os.makedirs(base, exist_ok=True)
                    path = download(url, os.path.join(base, "model.gltf"))
                    for rel, u in h[5].items():
                        os.makedirs(os.path.dirname(os.path.join(base, rel)), exist_ok=True)
                        download(u, os.path.join(base, rel))
                else:
                    path = download(url, f"{base}.{ext}")
                    if a.kind in ("video", "space-video"):
                        to_sdr(path)
                results.append({"file": path, "source": src, "credit": credit, "license": lic})
            except Exception as e:  # noqa: BLE001
                tried.append(f"{src} download: {e}")
    print(json.dumps({"results": results, "skipped": tried}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
