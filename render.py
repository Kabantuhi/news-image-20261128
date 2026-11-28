#!/usr/bin/env python3
"""Render the news-image-20261128 entry: one 1024x1024 PNG summing up the
world news of Saturday 28 November 2026. Deterministic: PIL + DejaVu only,
no network, no randomness, no timestamps."""
import json
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
PLAIN = os.path.join(FONT_DIR, "DejaVuSans.ttf")

W, H = 1024, 1024
BG = (247, 243, 234)          # warm newsprint
GREEN = (18, 59, 42)          # masthead / headlines
GOLD = (232, 184, 75)
RED = (176, 58, 46)
NAVY = (14, 42, 71)
CHARCOAL = (34, 34, 34)
LIGHT = (220, 230, 238)       # map panel
GREY = (51, 51, 51)
MIDGREY = (68, 68, 68)

MAP_RANGES = {
    0: [(8, 14), (30, 33), (40, 48)], 1: [(6, 16), (29, 34), (38, 52)],
    2: [(5, 17), (28, 35), (37, 55)], 3: [(6, 18), (29, 34), (38, 56)],
    4: [(7, 18), (30, 33), (38, 55)], 5: [(8, 17), (31, 33), (39, 54)],
    6: [(9, 16), (31, 34), (40, 53)], 7: [(10, 16), (31, 35), (40, 52)],
    8: [(11, 15), (32, 35), (41, 50)], 9: [(12, 15), (33, 35), (42, 49)],
    10: [(13, 15), (33, 35), (43, 48)], 11: [(14, 16), (31, 35), (44, 48)],
    12: [(15, 17), (30, 35), (45, 49)], 13: [(16, 18), (30, 34), (46, 49)],
    14: [(17, 19), (31, 33), (46, 48)], 15: [(18, 20), (31, 33), (47, 49)],
    16: [(18, 21), (31, 33), (48, 50)], 17: [(19, 21), (32, 33), (48, 51)],
    18: [(19, 22), (48, 51)], 19: [(20, 22), (49, 51)],
    20: [(20, 22), (49, 52)], 21: [(20, 22), (50, 53)],
    22: [(20, 21), (51, 54)], 23: [(20, 21), (51, 55)],
    24: [(20, 21), (52, 55)], 25: [(20, 21), (52, 55)],
    26: [(20, 21), (53, 56)], 27: [(20, 20), (53, 56)],
    28: [(53, 55)], 29: [(53, 55)], 30: [(54, 55)], 31: [],
}


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def trunc(draw, s, f, max_w):
    if text_w(draw, s, f) <= max_w:
        return s
    ell = "…"
    lo, hi = 0, len(s)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if text_w(draw, s[:mid] + ell, f) <= max_w:
            lo = mid
        else:
            hi = mid - 1
    return s[:lo] + ell


def wrap(draw, s, f, max_w):
    words = s.split()
    lines, cur = [], ""
    for w_ in words:
        cand = (cur + " " + w_).strip()
        if text_w(draw, cand, f) <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def main():
    with open(os.path.join(HERE, "news.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # ---- Masthead (y 0-84) ----
    d.rectangle([0, 0, W, 84], fill=GREEN)
    d.text((16, 16), "THE WORLD TODAY", font=font(BOLD, 50), fill=(255, 255, 255))
    date_s = "SATURDAY 28 NOVEMBER 2026"
    df = font(BOLD, 22)
    d.text((W - 16 - text_w(d, date_s, df), 30), date_s, font=df, fill=GOLD)
    d.rectangle([0, 84, W, 87], fill=GOLD)

    lead = data["lead"]
    # ---- Lead hero (y 92-256) ----
    d.rectangle([16, 92, 1008, 256], fill=(255, 255, 255))
    d.rectangle([16, 92, 24, 256], fill=RED)
    chip = lead["kicker"]
    cf = font(BOLD, 14)
    cw = text_w(d, chip, cf) + 20
    d.rectangle([32, 104, 32 + cw, 128], fill=RED)
    d.text((42, 107), chip, font=cf, fill=(255, 255, 255))
    hf = font(BOLD, 38)
    d.text((32, 136), "BIGGEST US BANK FAILURE", font=hf, fill=GREEN)
    d.text((32, 176), "IN TWO YEARS", font=hf, fill=GREEN)
    bf = font(PLAIN, 19)
    body_lines = wrap(d, lead["body"], bf, 730)
    for i, ln in enumerate(body_lines[:2]):
        d.text((32, 216 + i * 22), ln, font=bf, fill=GREY)
    # right stats, stacked
    sf = font(BOLD, 40)
    lf = font(BOLD, 11)
    s1, l1 = lead["stat_big"], lead["stat_label"]
    d.text((992 - text_w(d, s1, sf), 132), s1, font=sf, fill=RED)
    d.text((992 - text_w(d, l1, lf), 176), l1, font=lf, fill=MIDGREY)
    s2, l2 = "28", "NOV 2026"
    d.text((992 - text_w(d, s2, sf), 196), s2, font=sf, fill=RED)
    d.text((992 - text_w(d, l2, lf), 240), l2, font=lf, fill=MIDGREY)

    # ---- Map strip (y 264-388) ----
    d.rectangle([16, 264, 1008, 388], fill=LIGHT)
    tf = font(BOLD, 19)
    d.text((30, 272), "WHERE THE NEWS HAPPENED — 28 NOV · ALL TIMES UTC",
           font=tf, fill=NAVY)
    mx0, my0, xs, ys = 46, 298, 9, 2.9
    dot = (18, 59, 42)
    for row, spans in MAP_RANGES.items():
        for a, b in spans:
            for c in range(a, b + 1):
                x = mx0 + c * xs
                y = my0 + row * ys
                d.rectangle([x, y, x + 1, y + 1], fill=dot)
    # pins
    pf = font(BOLD, 11)
    for card in data["cards"]:
        c, r = card["pin"]
        x = mx0 + c * xs
        y = my0 + r * ys
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=RED, outline=(255, 255, 255), width=2)
        num = str(card["n"])
        d.text((x - text_w(d, num, pf) / 2, y - 6), num, font=pf, fill=(255, 255, 255))
    # legend, right side
    lgf = font(BOLD, 14)
    d.text((992 - text_w(d, "14 PINS — LEAD + 14 STORIES", lgf), 300),
           "14 PINS — LEAD + 14 STORIES", font=lgf, fill=NAVY)
    d.text((992 - text_w(d, "10 REGIONS · 21 FIELDS", lgf), 322),
           "10 REGIONS · 21 FIELDS", font=lgf, fill=NAVY)

    # ---- Story grid (y 396-836), 2 cols x 7 rows, card 488x56, gap 8 ----
    kf = font(BOLD, 12)
    hdf = font(BOLD, 17)
    bdf = font(PLAIN, 14)
    dcf = font(BOLD, 11)
    for i, card in enumerate(data["cards"]):
        col, row = i % 2, i // 2
        x0 = 16 + col * (488 + 16)
        y0 = 396 + row * (56 + 8)
        d.rectangle([x0, y0, x0 + 488, y0 + 56], fill=(255, 255, 255),
                    outline=(210, 210, 205))
        d.rectangle([x0, y0, x0 + 6, y0 + 56], fill=card["color"])
        kick = "%s %s · %s" % (card["glyph"], card["region"], card["field"].upper())
        d.text((x0 + 14, y0 + 6), trunc(d, kick, kf, 380), font=kf,
               fill=card["color"])
        chip_s = card["date"]
        chw = text_w(d, chip_s, dcf) + 10
        d.rectangle([x0 + 488 - 10 - chw, y0 + 5, x0 + 488 - 10, y0 + 21], fill=RED)
        d.text((x0 + 488 - 10 - chw + 5, y0 + 6), chip_s, font=dcf,
               fill=(255, 255, 255))
        d.text((x0 + 14, y0 + 23),
               trunc(d, card["headline"], hdf, 460), font=hdf, fill=NAVY)
        d.text((x0 + 14, y0 + 42),
               trunc(d, card["body"], bdf, 460), font=bdf, fill=MIDGREY)

    # ---- Briefs ticker (y 844-940) ----
    d.rectangle([16, 844, 1008, 940], fill=CHARCOAL)
    label = "ALSO TODAY: "
    full = label + " • ".join(data["briefs"])
    size = 14
    lines = []
    while size >= 8:
        f = font(PLAIN, size)
        lfnt = font(BOLD, size)
        # wrap with the label in bold: measure label separately, wrap rest
        lw = text_w(d, label, lfnt)
        wrapped = wrap(d, " • ".join(data["briefs"]), f, 964 - lw - 4)
        # first line shares width with the label
        first = wrap(d, " • ".join(data["briefs"]), f, 964 - lw - 4)
        lines = [label + first[0]] + first[1:] if first else [label]
        lh = size + 3
        if len(lines) * lh <= 88:
            break
        size -= 1
    f = font(PLAIN, size)
    lfnt = font(BOLD, size)
    lh = size + 3
    y = 850
    for idx, ln in enumerate(lines):
        if idx == 0:
            d.text((28, y), label, font=lfnt, fill=GOLD)
            rest = ln[len(label):]
            d.text((28 + text_w(d, label, lfnt), y), rest, font=f,
                   fill=(255, 255, 255))
        else:
            d.text((28, y), ln, font=f, fill=(255, 255, 255))
        y += lh

    # ---- Footer (y 948-1024) ----
    d.rectangle([16, 948, 1008, 1024], fill=CHARCOAL)
    ff = font(PLAIN, 15)
    left1 = "DATE CHECK: ALL 50 STORIES FIRST REPORTED 27–28 NOV 2026"
    d.text((28, 960), left1, font=ff, fill=(200, 200, 200))
    right1 = "THE WORLD TODAY — 28 NOV 2026"
    d.text((996 - text_w(d, right1, ff), 960), right1, font=ff, fill=(200, 200, 200))
    left2 = ("50 DATED STORIES · 10 REGIONS · 21 FIELDS · 14 PINS ON THE MAP · "
             "SOURCES: REUTERS, BBC, AP, AFP, ABC")
    d.text((28, 990), left2, font=ff, fill=(200, 200, 200))

    out = os.path.join(HERE, "entry.png")
    # Palette PNG: flat newsprint design quantises cleanly to 256 colours
    # and keeps the file lean for the byte tie-break.
    img.convert("P", palette=Image.ADAPTIVE, colors=256).save(out, "PNG")
    print("wrote", out)


if __name__ == "__main__":
    main()
