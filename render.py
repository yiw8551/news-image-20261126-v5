#!/usr/bin/env python3
"""Render the 26 Nov 2026 world-news-in-one-image entry (v5, from scratch).

Draws a 1024x1024 PNG with PIL: masthead, six-big-numbers strip, a lead
story with a hand-drawn port scene, a 40-tile grid (41 stories total),
and a bottom band with a DATE CHECK box, a HOW SURE legend and a thin
numbered map-pins strip. Run: python3 render.py  ->  entry.png
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (251, 247, 239)
INK = (20, 28, 44)
NAVY = (20, 33, 61)
NAVY2 = (30, 48, 88)
GREY = (90, 96, 108)
LIGHT = (255, 255, 255)
TILE = (255, 255, 255)
LINE = (214, 208, 196)
GOLD = (176, 124, 22)
GREEN = (21, 128, 61)
RED = (178, 34, 34)
AMBER = (146, 90, 8)

REGIONS = {
    "N AMERICA": (30, 64, 175),
    "S AMERICA": (21, 128, 61),
    "EUROPE": (124, 58, 237),
    "MID EAST": (180, 83, 9),
    "AFRICA": (220, 38, 38),
    "S ASIA": (14, 116, 144),
    "E ASIA": (190, 18, 60),
    "SE ASIA": (101, 163, 13),
    "PACIFIC": (2, 132, 199),
    "SPACE": (71, 85, 105),
}

BADGES = {
    "C": ("CONFIRMED", GREEN),
    "O": ("OFFICIAL", NAVY2),
    "L": ("CLAIM", AMBER),
}

FONT = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FONTB = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"


def font(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)


def trunc(draw, text, fnt, max_w):
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    while text and draw.textlength(text + "…", font=fnt) > max_w:
        text = text[:-1]
    return text + "…"


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def pill(draw, x, y, text, fnt, fg, bg=None, outline=None):
    tw = draw.textlength(text, font=fnt)
    pad = 5
    w = int(tw + pad * 2)
    h = fnt.size + 6
    if bg is not None:
        draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg)
    if outline is not None:
        draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2,
                               outline=outline, width=1)
    draw.text((x + pad, y + 3), text, font=fnt, fill=fg)
    return w


# (number, region, headline, detail, badge)
STORIES = [
    (2, "N AMERICA", "Thanksgiving storms cut power to 800,000+",
     "Macy's 100th parade postponed to Saturday", "C"),
    (3, "N AMERICA", "Nasdaq nears bear market in AI sell-off",
     "Nvidia on S&P watch; chips lead the slide", "C"),
    (4, "N AMERICA", "Huawei guilty of stealing US trade secrets",
     "Brooklyn jury: guilty on 10 of 12 counts", "O"),
    (5, "N AMERICA", "Judge blocks Trump birthright citizenship limits",
     "A second judge blocked it too", "O"),
    (6, "N AMERICA", "FCC clears SpaceX's 1m-satellite plan",
     "Starmind constellation approved", "O"),
    (7, "N AMERICA", "Musk pledges SpaceX shares to every US child",
     "Gift put at about $18bn; two shares each", "L"),
    (8, "N AMERICA", "Pig-kidney patient a year off dialysis",
     "Genetically modified organ still working", "C"),
    (9, "S AMERICA", "Brazil pulls ambassador from Argentina",
     "Lula also picks Trabuco as economy chief", "O"),
    (10, "S AMERICA", "Venezuela to repeal ban on opponents",
     "Gonzalez to return after 2 years in exile", "O"),
    (11, "S AMERICA", "Colombia police free 76 supermarket hostages",
     "Siege in Cartagena ends; gunman dead", "C"),
    (12, "EUROPE", "EU leaders clash over 2028-34 budget",
     "No deal in Brussels; talks resume 17 Dec", "C"),
    (13, "EUROPE", "Spain's Hernandez de Cos picked to lead ECB",
     "First Spaniard to run the eurozone bank", "O"),
    (14, "EUROPE", "Poundland collapses; 11,000 jobs at risk",
     "Discount chain enters administration", "C"),
    (15, "EUROPE", "UK net migration falls to 77,000",
     "Lowest since 1997 outside the pandemic", "O"),
    (16, "EUROPE", "Depardieu ordered to stand trial for rape",
     "Paris court rules on 2018 allegation", "O"),
    (17, "EUROPE", "Norse Atlantic suspends all flights",
     "Airline warns it may file for bankruptcy", "O"),
    (18, "EUROPE", "Diesel tanker capsizes off Ibiza; 1 dead",
     "17 rescued; spill risk being assessed", "C"),
    (19, "MID EAST", "Houthis hit Saudi Jazan refinery; 1 killed",
     "Riyadh strike also claimed", "L"),
    (20, "MID EAST", "Kuwait drone attack kills 2 Italians",
     "Tehran denies any role", "L"),
    (21, "MID EAST", "Tankers 'hit mines' near Strait of Hormuz",
     "Iran's Guards claim two tankers burning", "L"),
    (22, "MID EAST", "Israeli strikes in Gaza kill 9",
     "Hamas education official among the dead", "C"),
    (23, "MID EAST", "Judges: drop Netanyahu bribery charge",
     "Drop Case 4000, judges urge", "O"),
    (24, "MID EAST", "Iraq takes control of Kurdistan oil",
     "Top court backs Baghdad; borders closed", "O"),
    (25, "MID EAST", "ISIL suicide attack kills 2 in NE Syria",
     "Bomber hits Hasakah checkpoint", "L"),
    (26, "AFRICA", "Cairo tanker fire kills 31",
     "Ring Road blaze injures 21; driver held", "C"),
    (27, "AFRICA", "Ebola cases pass 12,000 in DR Congo",
     "12,021 cases, 5,904 deaths, officials say", "O"),
    (28, "AFRICA", "Cheaper HIV jab reaches Africa",
     "Twice-yearly jab nearly 100% effective", "C"),
    (29, "AFRICA", "Guinea-Bissau delays elections to 2028",
     "Military rulers cite resources and logistics", "O"),
    (30, "AFRICA", "S. Africa court scraps Ramaphosa report",
     "Phala Phala impeachment push dissolved", "O"),
    (31, "AFRICA", "Sudan drone strikes kill 15; food warning",
     "WFP warns of severe food shortages", "C"),
    (32, "S ASIA", "First Pakistani astronaut reaches Tiangong",
     "Zeeshan Ali boards China's space station", "O"),
    (33, "S ASIA", "Bangladesh garment workers protest wage",
     "140 factories shut; highways blocked", "C"),
    (34, "S ASIA", "Nepal declares missing flood victims dead",
     "Wait cut from 12 years to about six weeks", "O"),
    (35, "E ASIA", "KOSPI plunges 6.16%",
     "Samsung -9.9%, SK Hynix -11.1%", "C"),
    (36, "E ASIA", "Bank of Korea raises rate to 3.25%",
     "Highest in two years; growth outlook lifted", "O"),
    (37, "E ASIA", "Kim Jong Un vows more nuclear weapons",
     "Wider tactical arms urged on facility tour", "O"),
    (38, "E ASIA", "China probes Shanghai party chief",
     "Chen Jining investigated, authorities say", "C"),
    (39, "SE ASIA", "Indonesia gold-mine flood kills 13",
     "13 more missing after river bursts banks", "C"),
    (40, "PACIFIC", "Australia-Solomons sign security treaty",
     "Canberra named primary security partner", "O"),
    (41, "SPACE", "Hera images show crater from DART impact",
     "Stadium-sized scar on asteroid Dimorphos", "O"),
]

NUMBERS = [
    ("14", "tariff partners hit\nby new US duties"),
    ("31", "killed in Cairo\ntanker fire"),
    ("12,021", "Ebola cases in\nDR Congo"),
    ("1,000,000", "satellites in\nSpaceX's plan"),
    ("-6.16%", "KOSPI plunge\nin Seoul"),
    ("800,000+", "without power on\nThanksgiving"),
]

# (story number, place label, longitude, row 0/1)
PINS = [
    (1, "Washington", -77, 0),
    (19, "Jazan", 42, 1),
    (22, "Gaza", 34, 0),
    (26, "Cairo", 31, 1),
    (27, "Ituri", 30, 0),
    (35, "Seoul", 127, 0),
    (39, "W. Java", 107, 1),
    (40, "Honiara", 160, 0),
]

REGION_OF = {}
for n, r, _h, _d, _b in STORIES:
    REGION_OF[n] = r
REGION_OF[1] = "N AMERICA"


def draw_lead_scene(d, x0, y0, w, h):
    """Hand-drawn container port with tariff arrows."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(214, 228, 240))
    # sky sun
    d.ellipse([x0 + w - 52, y0 + 8, x0 + w - 20, y0 + 40], fill=(245, 197, 66))
    # sea
    d.rectangle([x0, y0 + h - 26, x0 + w, y0 + h], fill=(38, 84, 124))
    for i in range(5):
        d.line([x0 + 8 + i * 34, y0 + h - 14, x0 + 26 + i * 34, y0 + h - 14],
               fill=(120, 170, 205), width=2)
    # ship hull
    d.polygon([(x0 + 12, y0 + h - 52), (x0 + w - 60, y0 + h - 52),
               (x0 + w - 78, y0 + h - 26), (x0 + 26, y0 + h - 26)],
              fill=(142, 28, 28))
    d.rectangle([x0 + 20, y0 + h - 78, x0 + 52, y0 + h - 52], fill=(240, 240, 235))
    # containers
    cols = [(196, 84, 32), (30, 90, 140), (32, 120, 70), (176, 130, 30)]
    cw, ch = 34, 16
    for r in range(2):
        for c in range(4):
            cx = x0 + 66 + c * (cw + 3)
            cy = y0 + h - 52 - (r + 1) * (ch + 2)
            d.rectangle([cx, cy, cx + cw, cy + ch], fill=cols[(r + c) % 4],
                        outline=(255, 255, 255), width=1)
    # crane
    d.line([x0 + w - 52, y0 + 10, x0 + w - 52, y0 + h - 52], fill=(40, 44, 52), width=4)
    d.line([x0 + w - 52, y0 + 14, x0 + w - 8, y0 + 30], fill=(40, 44, 52), width=3)
    d.line([x0 + w - 30, y0 + 23, x0 + w - 30, y0 + 44], fill=(40, 44, 52), width=2)
    d.rectangle([x0 + w - 38, y0 + 44, x0 + w - 22, y0 + 56], fill=(196, 84, 32))
    # tariff arrows
    d.line([x0 + 8, y0 + 30, x0 + 34, y0 + 10], fill=(178, 34, 34), width=3)
    d.polygon([(x0 + 34, y0 + 10), (x0 + 26, y0 + 10), (x0 + 34, y0 + 18)],
              fill=(178, 34, 34))
    d.text((x0 + 38, y0 + 6), "%", font=font(20, True), fill=(178, 34, 34))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 76], fill=NAVY)
    d.rectangle([0, 76, W, 80], fill=GOLD)
    d.text((16, 10), "THE WORLD IN ONE IMAGE", font=font(34, True), fill=(255, 255, 255))
    d.text((16, 50), "41 stories  ·  10 regions  ·  every story checked against the day's reporting",
           font=font(13), fill=(190, 200, 220))
    d.text((W - 16 - d.textlength("THURSDAY 26 NOVEMBER 2026", font=font(20, True)),
            12), "THURSDAY 26 NOVEMBER 2026", font=font(20, True), fill=(245, 197, 66))
    d.text((W - 16 - d.textlength("News day: 26 Nov 2026 (UTC)", font=font(12)),
            44), "News day: 26 Nov 2026 (UTC)", font=font(12), fill=(190, 200, 220))

    # ---- six big numbers ----
    y0, y1 = 88, 140
    cell_w = (W - 32 - 5 * 6) // 6
    for i, (num, label) in enumerate(NUMBERS):
        x = 16 + i * (cell_w + 6)
        d.rounded_rectangle([x, y0, x + cell_w, y1], radius=6, fill=LIGHT,
                            outline=LINE, width=1)
        d.text((x + 8, y0 + 4), num, font=font(20, True), fill=NAVY)
        for j, ln in enumerate(label.split("\n")):
            d.text((x + 8, y0 + 28 + j * 12), ln, font=font(10), fill=GREY)

    # ---- lead story ----
    ly0, ly1 = 148, 288
    d.rounded_rectangle([16, ly0, W - 16, ly1], radius=8, fill=LIGHT,
                        outline=LINE, width=1)
    d.rectangle([16, ly0, W - 16, ly0 + 4], fill=RED)
    sx, sy, sw, sh = 28, ly0 + 14, 300, ly1 - ly0 - 28
    draw_lead_scene(d, sx, sy, sw, sh)
    tx = sx + sw + 18
    pill(d, tx, ly0 + 14, "LEAD  ·  1", font(11, True), (255, 255, 255), bg=RED)
    pill(d, tx + 92, ly0 + 14, "OFFICIAL", font(11, True), NAVY2, outline=NAVY2)
    d.text((tx, ly0 + 42), "US proposes new tariffs on 14",
           font=font(26, True), fill=INK)
    d.text((tx, ly0 + 74), "trading partners", font=font(26, True), fill=INK)
    d.text((tx, ly0 + 108),
           "China faces 20% on top of existing duties; the EU, Japan and",
           font=font(12), fill=GREY)
    d.text((tx, ly0 + 124),
           "South Korea 15%. USTR cites excess factory capacity; hearing 25 Jan.",
           font=font(12), fill=GREY)

    # ---- grid ----
    gx, gy = 16, 296
    tw, th, gap = 194, 68, 6
    f_head = font(11, True)
    f_det = font(9)
    f_reg = font(8, True)
    f_badge = font(8, True)
    for idx, (num, region, head, det, badge) in enumerate(STORIES):
        col, row = idx % 5, idx // 5
        x = gx + col * (tw + gap)
        y = gy + row * (th + 5)
        rcol = REGIONS[region]
        d.rounded_rectangle([x, y, x + tw, y + th], radius=5, fill=TILE,
                            outline=LINE, width=1)
        d.rectangle([x + 4, y, x + tw - 4, y + 4], fill=rcol)
        # number circle
        d.ellipse([x + 6, y + 10, x + 24, y + 28], fill=rcol)
        num_s = str(num)
        d.text((x + 15 - d.textlength(num_s, font=f_badge) / 2, y + 12),
               num_s, font=f_badge, fill=(255, 255, 255))
        d.text((x + 28, y + 12), region, font=f_reg, fill=rcol)
        bname, bcol = BADGES[badge]
        pill(d, x + tw - 8 - int(d.textlength(bname, font=f_badge)) - 10,
             y + 10, bname, f_badge, bcol, outline=bcol)
        lines = wrap(d, head, f_head, tw - 14)
        for j, ln in enumerate(lines[:2]):
            d.text((x + 7, y + 32 + j * 13), ln, font=f_head, fill=INK)
        d.text((x + 7, y + th - 13), trunc(d, det, f_det, tw - 14), font=f_det, fill=GREY)

    # ---- bottom band ----
    by0, by1 = 880, 1006
    d.rounded_rectangle([16, by0, W - 16, by1], radius=8, fill=NAVY,
                        outline=NAVY)
    # DATE CHECK (left)
    bx = 32
    d.text((bx, by0 + 10), "DATE CHECK", font=font(13, True), fill=(245, 197, 66))
    dc = [
        "All 41 stories were reported on Thu 26 Nov 2026.",
        "Exceptions, disclosed: #35 KOSPI's 6.16% plunge",
        "happened Wed 25 Nov in Seoul and was reported",
        "on 26 Nov. #32's crew launched 25 Nov and",
        "boarded Tiangong on 26 Nov. Nothing older.",
    ]
    for j, ln in enumerate(dc):
        d.text((bx, by0 + 32 + j * 14), ln, font=font(11), fill=(225, 230, 240))
    # HOW SURE (middle)
    mx = 372
    d.line([mx - 14, by0 + 12, mx - 14, by1 - 12], fill=(70, 84, 110), width=1)
    d.text((mx, by0 + 10), "HOW SURE ARE WE?", font=font(13, True), fill=(245, 197, 66))
    legend = [
        ("CONFIRMED", GREEN, "reported by several outlets / official figures"),
        ("OFFICIAL", (120, 150, 210), "announced by a government, court or agency"),
        ("CLAIM", (240, 190, 90), "one side's claim, not independently verified"),
    ]
    for j, (name, col, desc) in enumerate(legend):
        yy = by0 + 34 + j * 26
        d.ellipse([mx, yy + 2, mx + 10, yy + 12], fill=col)
        d.text((mx + 16, yy), name, font=font(11, True), fill=(255, 255, 255))
        d.text((mx + 16, yy + 13), desc, font=font(9), fill=(190, 200, 220))
    # MAP PINS (right)
    px = 700
    d.line([px - 14, by0 + 12, px - 14, by1 - 12], fill=(70, 84, 110), width=1)
    d.text((px, by0 + 10), "WHERE IT HAPPENED  ·  pins = story numbers",
           font=font(13, True), fill=(245, 197, 66))
    strip_x0, strip_x1 = px, W - 32
    strip_y = by0 + 52
    d.line([strip_x0, strip_y + 26, strip_x1, strip_y + 26], fill=(120, 130, 150), width=2)
    # schematic pins, evenly spaced west -> east (not to scale)
    n_pins = len(PINS)
    for i, (num, place, _lon, _row) in enumerate(PINS):
        fx = strip_x0 + (i + 0.5) / n_pins * (strip_x1 - strip_x0)
        py = strip_y + 15
        col = REGIONS[REGION_OF[num]]
        d.ellipse([fx - 11, py, fx + 11, py + 22], fill=col)
        ns = str(num)
        d.text((fx - d.textlength(ns, font=font(10, True)) / 2, py + 4),
               ns, font=font(10, True), fill=(255, 255, 255))
        d.polygon([(fx - 4, py + 20), (fx + 4, py + 20), (fx, py + 27)], fill=col)
        lw = d.textlength(place, font=font(9))
        lx = min(max(fx - lw / 2, strip_x0), strip_x1 - lw)
        # alternate labels above / below the line to avoid collisions
        ly = py - 14 if i % 2 == 0 else py + 30
        d.text((lx, ly), place, font=font(9), fill=(225, 230, 240))

    # ---- footer ----
    d.text((16, 1012),
           "Sources: Reuters · BBC · AP · Al Jazeera · Euronews · UPI · SCMP · Yonhap · France 24 — compiled 27 Nov 2026",
           font=font(9), fill=GREY)

    img.save(OUT, optimize=True)
    print("saved", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
