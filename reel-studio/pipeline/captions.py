"""Word-timed captions -> animated ASS subtitles.

captions: [{"word": "Assalam", "start": 0.12, "end": 0.48, "emphasis": true?}, ...]
titles:   [{"text": "3 GALTIYAN", "start": 0, "end": 2.2, "style": "Title"|"Urdu"|"Arabic"}]

cfg keys (style.json "captions", overridable per project / format):
  look          "outline" (white text, black outline) | "box" (text on a rounded-looking box)
  script        "roman" (Latin letters, optional CAPS) | "urdu" (Nastaliq, right-to-left)
  font          main font (formal), e.g. "Montserrat Black"
  emphasis_font funky font for emphasis words, e.g. "Bangers" ("" = same as font)
  box_color     ASS colour of the box (look=box), e.g. "&H33000000" (alpha first)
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
    urdu = cfg.get("script", "roman") == "urdu"
    font = cfg.get("urdu_font", "Noto Nastaliq Urdu") if urdu else cfg["font"]
    efont = "" if urdu else cfg.get("emphasis_font", "")
    size = cfg["size"]
    base, hi, outline = cfg["color"], cfg["highlight_color"], cfg["outline_color"]
    box = cfg.get("look", "outline") == "box"
    # BorderStyle 3 = opaque box behind the text (OutlineColour is the box colour)
    border_style, out_col, out_w, shadow = (
        (3, cfg.get("box_color", "&H33000000"), cfg.get("box_padding", 14), 0) if box
        else (1, outline, cfg["outline"], 2))
    pw, ph = cfg.get("play_w", 1080), cfg.get("play_h", 1920)
    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {pw}", f"PlayResY: {ph}",
        "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
        "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
        "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Cap,{font},{size},{base},{base},{out_col},&H80000000,-1,0,0,0,100,100,0,0,"
        f"{border_style},{out_w},{shadow},2,80,80,{cfg['margin_v']},1",
        f"Style: Title,{cfg['font']},{cfg['title_size']},{base},{base},{outline},&H80000000,"
        f"-1,0,0,0,100,100,0,0,1,{cfg['outline'] + 2},3,8,60,60,{cfg['title_margin_v']},1",
        f"Style: Urdu,{cfg.get('urdu_font', 'Noto Nastaliq Urdu')},{int(cfg['title_size'] * 1.35)},"
        f"{base},{base},{outline},&H80000000,-1,0,0,0,100,100,0,0,1,{cfg['outline'] + 1},3,8,"
        f"60,60,{cfg['title_margin_v']},1",
        f"Style: Arabic,{cfg.get('arabic_font', 'Amiri')},{int(cfg['title_size'] * 0.95)},"
        f"&H0080D8F5,&H0080D8F5,{outline},&H80000000,-1,0,0,0,100,100,0,0,1,"
        f"{cfg['outline']},3,5,60,60,0,1",
        "", "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    pop = "{\\fscx80\\fscy80\\t(0,90,\\fscx100\\fscy100)}"
    upper = cfg.get("uppercase", True) and not urdu
    for group in _chunks(words, cfg["max_words"], cfg["max_gap"]):
        for i, w in enumerate(group):
            end = group[i + 1]["start"] if i + 1 < len(group) else w["end"] + 0.15
            parts = []
            for j, x in enumerate(group):
                txt = _esc(x["word"].upper() if upper else x["word"])
                emph = x.get("emphasis")
                fn = f"\\fn{efont}" if (emph and efont) else ""
                back = f"\\fn{font}" if fn else ""
                if j == i:
                    scale = (130 if efont else 118) if emph else 108
                    colour = cfg["emphasis_color"] if emph else hi
                    parts.append(f"{{{fn}\\c{colour}\\fscx{scale}\\fscy{scale}}}{txt}"
                                 f"{{{back}\\c{base}\\fscx100\\fscy100}}")
                elif fn or urdu:
                    parts.append(f"{{{fn}\\c{base}}}{txt}{{{back}}}")
                else:
                    parts.append(txt)
            if urdu:
                # libass lays tag-separated runs left-to-right; with one run per word,
                # reversing the words makes the line read correctly right-to-left.
                parts.reverse()
            anim = pop if i == 0 else ""
            lines.append(f"Dialogue: 1,{_ts(w['start'])},{_ts(end)},Cap,,0,0,0,,"
                         f"{anim}{' '.join(parts)}")
    for t in titles:
        st = t.get("style", "Title")
        lines.append(f"Dialogue: 2,{_ts(t['start'])},{_ts(t['end'])},{st},,0,0,0,,"
                     f"{{\\fad(150,150)\\fscx70\\fscy70\\t(0,180,\\fscx100\\fscy100)}}"
                     f"{_esc(t['text'])}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
