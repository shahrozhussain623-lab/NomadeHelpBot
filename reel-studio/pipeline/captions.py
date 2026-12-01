"""Word-timed captions -> animated ASS subtitles (Roman Urdu friendly).

captions: [{"word": "Assalam", "start": 0.12, "end": 0.48}, ...]
          Optional per word: "emphasis": true  -> accent colour + bigger pop.
titles:   [{"text": "3 GALTIYAN", "start": 0, "end": 2.2}]  (big hook text on top)
"""


def _ts(t):
    t = max(0.0, t)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def _esc(text):
    return text.replace("\\", "").replace("{", "(").replace("}", ")")


def _chunks(words, max_words, max_gap):
    group = []
    for w in words:
        if group and (len(group) >= max_words or w["start"] - group[-1]["end"] > max_gap):
            yield group
            group = []
        group.append(w)
    if group:
        yield group


def build_ass(words, titles, cfg, path):
    font, size = cfg["font"], cfg["size"]
    base, hi, outline = cfg["color"], cfg["highlight_color"], cfg["outline_color"]
    lines = [
        "[Script Info]", "ScriptType: v4.00+",
        f"PlayResX: {cfg.get('play_w', 1080)}", f"PlayResY: {cfg.get('play_h', 1920)}",
        "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
        "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
        "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Cap,{font},{size},{base},{base},{outline},&H80000000,-1,0,0,0,100,100,0,0,"
        f"1,{cfg['outline']},2,2,80,80,{cfg['margin_v']},1",
        f"Style: Title,{font},{cfg['title_size']},{base},{base},{outline},&H80000000,-1,0,0,0,"
        f"100,100,0,0,1,{cfg['outline'] + 2},3,8,60,60,{cfg['title_margin_v']},1",
        "", "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    pop = "{\\fscx80\\fscy80\\t(0,90,\\fscx100\\fscy100)}"
    upper = cfg.get("uppercase", True)
    for group in _chunks(words, cfg["max_words"], cfg["max_gap"]):
        for i, w in enumerate(group):
            start = w["start"] if i else w["start"]
            end = group[i + 1]["start"] if i + 1 < len(group) else w["end"] + 0.15
            parts = []
            for j, x in enumerate(group):
                txt = _esc(x["word"].upper() if upper else x["word"])
                if j == i:
                    scale = 118 if x.get("emphasis") else 108
                    colour = cfg["emphasis_color"] if x.get("emphasis") else hi
                    parts.append(f"{{\\c{colour}\\fscx{scale}\\fscy{scale}}}{txt}"
                                 f"{{\\c{base}\\fscx100\\fscy100}}")
                else:
                    parts.append(txt)
            anim = pop if i == 0 else ""
            lines.append(f"Dialogue: 1,{_ts(start)},{_ts(end)},Cap,,0,0,0,,"
                         f"{anim}{' '.join(parts)}")
    for t in titles:
        lines.append(f"Dialogue: 2,{_ts(t['start'])},{_ts(t['end'])},Title,,0,0,0,,"
                     f"{{\\fad(120,120)\\fscx70\\fscy70\\t(0,180,\\fscx100\\fscy100)}}"
                     f"{_esc(t['text'])}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
