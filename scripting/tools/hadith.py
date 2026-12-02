#!/usr/bin/env python3
"""Fetch a hadith by book + number with Urdu text, English text and authenticity grades.

Free open-source dataset (no key): https://github.com/fawazahmed0/hadith-api (served by jsDelivr CDN).
Nothing is installed on the user's devices.

Books: bukhari, muslim, abudawud, tirmidhi, nasai, ibnmajah, malik
Usage:
  python3 scripting/tools/hadith.py bukhari 1
  python3 scripting/tools/hadith.py tirmidhi 2516
Rule: use a hadith in a script only if it is in Bukhari/Muslim or graded Sahih/Hasan here.
If a grade says Da'if (weak) or Mawdu' (fabricated), do NOT use it — tell the user.
"""
import json
import sys
import urllib.request

BASE = "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/{lang}-{book}/{n}.json"
BOOKS = {"bukhari", "muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah", "malik"}


def get(lang, book, n):
    try:
        with urllib.request.urlopen(BASE.format(lang=lang, book=book, n=n), timeout=30) as r:
            return json.load(r)
    except OSError as e:
        return {"error": str(e)}


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in BOOKS:
        sys.exit(__doc__)
    book, n = sys.argv[1], sys.argv[2]
    urd, eng = get("urd", book, n), get("eng", book, n)
    if "error" in eng and "error" in urd:
        sys.exit(f"Hadith {book} {n} nahi mili: {eng['error']}")
    meta = (eng.get("metadata") or urd.get("metadata") or {}).get("name", book)
    print(f"=== {meta} #{n} ===")
    for label, d in (("URDU", urd), ("ENGLISH", eng)):
        for h in d.get("hadiths", []):
            print(f"[{label}] {h.get('text', '').strip()}")
    grades = [g for h in eng.get("hadiths", []) for g in h.get("grades", [])]
    if book in {"bukhari", "muslim"}:
        print("GRADE: Sahih (Bukhari/Muslim)")
    elif grades:
        print("GRADES: " + "; ".join(f"{g['name']}: {g['grade']}" for g in grades))
        weak = any(w in g["grade"].lower() for g in grades for w in ("da'if", "daif", "da’if", "mawdu", "munkar"))
        if weak:
            print("WARNING: kam az kam ek muhaddis ne isay za'eef/mawdu kaha hai. Script mein mat daalo; user ko batao.")
    else:
        print("GRADE: nahi mila — user ko batao, bina grade ke script mein mat daalo.")


if __name__ == "__main__":
    main()
