#!/usr/bin/env python3
"""Script checker: catches the exact mistakes found in the 2026-12-02 audit before a script reaches the user.

Usage:  python3 scripting/tools/check_script.py <script.md> [--brand sheroz-aims|pehle-khud]

Script format (see scripting/TEMPLATE.md): sections `## HOOK`, `## MIDDLE`, `## CTA`; spoken lines start
with `say:`, on-screen text with `text:`, visuals with `visual:`, sources with `source:`.
Checks: spoken length per section, hook length/filler/bare-question, on-screen hook text, repeated
sentences, payoff position, CTA strength, Qur'an/hadith references, total duration vs brand target.
Exit code 1 if any FAIL.
"""
import argparse
import re
import sys
from difflib import SequenceMatcher

WPS = 2.8  # spoken Urdu/Roman Urdu words per second (talking-head pace); rough average
HOOK_WARN, HOOK_FAIL = 10, 14  # hook word limits (~3.5 s / ~5 s)
STOP = {"ke","se","par","ka","ki","ko","hai","hain","mein","aur","ye","yeh","woh","to","ho","nahi","a","the","is","کے","سے","پر","کا","کی","کو","ہے","میں","اور"}
TARGET = {"sheroz-aims": (20, 40), "pehle-khud": (15, 35), None: (15, 45)}
FILLERS = ("assalam", "salam", "hello", "hi ", "hey", "dosto", "doston", "aaj hum", "aaj main", "toh ",
           "so ", "to dekho", "السلام", "دوستو", "آج ہم", "تو ")
WEAK_CTA = ("follow for more", "follow karein", "follow karo", "like karo", "فالو کریں")
STRONG_CTA = ("save", "share", "comment", "send", "bhejo", "bhejein", "tag", "محفوظ", "شیئر", "کمنٹ", "بھیج")
RELIGIOUS = ("allah ne farmaya", "quran", "qur'an", "ayat", "hadith", "hadees", "nabi", "rasool", "قرآن",
             "آیت", "حدیث", "فرمایا", "رسول", "نبی")


def parse(path):
    sections, cur = {}, None
    for raw in open(path, encoding="utf-8"):
        line = raw.strip()
        m = re.match(r"^##\s+(HOOK|MIDDLE|CTA)\b", line, re.I)
        if m:
            cur = m.group(1).upper()
            sections[cur] = {"say": [], "text": [], "visual": [], "source": []}
            continue
        if cur:
            m = re.match(r"^[-*]?\s*(say|text|visual|source)\s*:\s*(.+)$", line, re.I)
            if m:
                sections[cur][m.group(1).lower()].append(m.group(2).strip())
    return sections


def shared_phrase(a, b):
    """Longest run of consecutive words two lines share (ignoring runs made only of filler words)."""
    wa, wb = re.findall(r"\w+", a), re.findall(r"\w+", b)
    best = 0
    for i in range(len(wa)):
        for j in range(len(wb)):
            k = 0
            while i + k < len(wa) and j + k < len(wb) and wa[i + k] == wb[j + k]:
                k += 1
            if k > best and any(w not in STOP for w in wa[i:i + k]):
                best = k
    return best


def words(lines):
    return sum(len(l.split()) for l in lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--brand", choices=["sheroz-aims", "pehle-khud"])
    a = ap.parse_args()
    s = parse(a.script)
    res = []  # (level, msg)

    for sec in ("HOOK", "MIDDLE", "CTA"):
        if sec not in s or not s[sec]["say"]:
            res.append(("FAIL", f"{sec} section ya us ki `say:` lines missing hain."))
    if any(l == "FAIL" for l, _ in res):
        report(res, 0)

    hook = s["HOOK"]["say"]
    hw = words(hook)
    hsec = hw / WPS
    first = " ".join(hook).lower()
    if hw > HOOK_FAIL:
        res.append(("FAIL", f"Hook ~{hsec:.1f}s ka hai ({hw} words). {HOOK_WARN} words se kam rakho — pehli line hi punch ho."))
    elif hw > HOOK_WARN:
        res.append(("WARN", f"Hook {hw} words ka hai; {HOOK_WARN} ya kam behtar hai."))
    if first.startswith(FILLERS):
        res.append(("FAIL", "Hook filler se shuru ho raha hai (salam/dosto/aaj hum/toh). Pehla lafz hi point ho."))
    if hook[0].rstrip().endswith("?") and not re.search(r"\d|٪|%", hook[0]):
        res.append(("WARN", "Hook ek khaali sawal hai (number/nuqsaan/dawa nahi). Audit: aise hooks par 74% skip hua."))
    if not s["HOOK"]["text"]:
        res.append(("FAIL", "Hook ka on-screen `text:` nahi hai. Mute dekhne walon ke liye pehle second mein text zaroori."))

    # repeated sentences across the whole script
    all_say = [l for sec in ("HOOK", "MIDDLE", "CTA") for l in s[sec]["say"]]
    for i in range(len(all_say)):
        for j in range(i + 1, len(all_say)):
            a_, b_ = all_say[i].lower(), all_say[j].lower()
            if SequenceMatcher(None, a_, b_).ratio() > 0.72 or shared_phrase(a_, b_) >= 4:
                res.append(("FAIL", f"Ye baat dohrai gayi hai: \"{all_say[j][:60]}\" (audit: 0:14 par hook repeat = 5s waste)."))

    # payoff: middle should start delivering within ~8s of total
    mid = s["MIDDLE"]["say"]
    if mid and (hw + len(mid[0].split())) / WPS > 10:
        res.append(("WARN", "Pehli asli baat 10 second ke baad aa rahi hai. Middle ki pehli line hi point #1 ho."))

    cta = " ".join(s["CTA"]["say"]).lower()
    if any(w in cta for w in WEAK_CTA) and not any(w in cta for w in STRONG_CTA):
        res.append(("FAIL", "CTA sirf 'follow' hai. Save/share/comment ki wajah do (audit: har reel par yahi kamzori)."))
    elif not any(w in cta for w in STRONG_CTA):
        res.append(("WARN", "CTA mein save/share/comment ka seedha action nahi hai."))

    body = " ".join(all_say + [t for sec in s.values() for t in sec["text"]]).lower()
    if any(w in body for w in RELIGIOUS) and not any(sec["source"] for sec in s.values()):
        res.append(("FAIL", "Qur'an/hadith ka zikr hai magar `source:` reference nahi. quran.py / hadith.py se verify karo."))

    total = words(all_say) / WPS
    lo, hi = TARGET[a.brand]
    if total > hi:
        res.append(("WARN", f"Total ~{total:.0f}s hai; target {lo}-{hi}s. Kaato."))
    elif total < lo:
        res.append(("WARN", f"Total ~{total:.0f}s hai; target {lo}-{hi}s. Thora value add karo."))
    report(res, total)


def report(res, total):
    if total:
        print(f"Andaza-e-waqt: ~{total:.0f}s")
    if not res:
        print("PASS: koi masla nahi mila.")
    for lvl, msg in res:
        print(f"{lvl}: {msg}")
    sys.exit(1 if any(l == "FAIL" for l, _ in res) else 0)


if __name__ == "__main__":
    main()
