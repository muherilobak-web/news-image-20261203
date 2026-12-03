#!/usr/bin/env python3
"""Draw the 3 December 2026 world-news front page as a 1024x1024 PNG.

Broadsheet "THE WORLD": Warren Buffett's death at 96 is the hero story,
with the Mauritania migrant-boat disaster and Kim Jong Un's state visit
to China as the next stories, plus Kyiv, Spain and China's space-weapon
test in the lower row and a briefs strip at the foot.

Pure PIL, no network, no randomness, no system time: two runs produce
byte-identical files. Usage: python3 draw.py [output_path]
(default: entry.png beside this script).
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

W = H = 1024

# --- Palette (brief section 8) -------------------------------------------
PAPER = (247, 242, 231)      # warm newsprint
INK = (17, 17, 17)           # near-black ink
RED = (166, 25, 46)          # newspaper red
BONE = (255, 253, 245)       # lower-row panel paper
STRIP_BG = (239, 232, 214)   # slightly darker cream
GREY_LINE = (150, 140, 120)  # thin panel separators
NAVY = (31, 56, 100)         # hero: elegant dark blue
GOLD = (201, 162, 39)        # hero: gold accent
SEA = (20, 50, 74)           # Mauritania: dark sea blue
ORANGE = (224, 120, 64)      # Mauritania: soft orange accent
CRIMSON = (122, 31, 31)      # Kim-Xi: warm dark red
FLAG_GOLD = (241, 191, 0)    # Kim-Xi: gold accent
WHITE = (255, 255, 255)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF = lambda s: font("DejaVuSerif.ttf", s)
F_SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_SANS = lambda s: font("DejaVuSans.ttf", s)
F_SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)


def wrap(text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit in width."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_h(fnt, leading):
    """Line height for a font at the given leading."""
    return leading


def draw_lines(dr, x, y, lines, fnt, fill, leading):
    """Draw left-anchored wrapped lines; return y below the last line."""
    for line in lines:
        dr.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def hline(dr, x0, x1, y, fill=INK, width=1):
    dr.line([(x0, y), (x1, y)], fill=fill, width=width)


# --- Geometric illustrations (brief section 9) ---------------------------

def paste_ill(img, fn, x0, y0, x1, y1):
    """Draw an illustration onto a layer and paste it, clipping any part
    that would spill past the illustration box."""
    w, h = x1 - x0, y1 - y0
    layer = Image.new("RGB", (w, h), PAPER)
    ldr = ImageDraw.Draw(layer)
    fn(ldr, 0, 0, w, h)
    img.paste(layer, (x0, y0))


def ill_hero(dr, x0, y0, x1, y1):
    """Navy obituary panel: skyline, rising stock line, big gold 96."""
    h = y1 - y0
    dr.rectangle([x0, y0, x1, y1], fill=NAVY)
    dr.rectangle([x0, y0, x1, y0 + 5], fill=GOLD)
    # Rising stock line across the upper area.
    fx = lambda f: x0 + int(f * (x1 - x0))
    fy = lambda f: y0 + int(f * h)
    pts = [(fx(0.03), fy(0.62)), (fx(0.18), fy(0.55)),
           (fx(0.33), fy(0.58)), (fx(0.48), fy(0.44)),
           (fx(0.63), fy(0.48)), (fx(0.80), fy(0.34)),
           (fx(0.97), fy(0.28))]
    dr.line(pts, fill=GOLD, width=3)
    for px, py in pts:
        dr.ellipse([px - 3, py - 3, px + 3, py + 3], fill=GOLD)
    # Skyline with lit windows along the bottom.
    base = y1
    bx = x0 + 12
    heights = [0.36, 0.50, 0.30, 0.55, 0.40, 0.48, 0.33, 0.52, 0.38, 0.45]
    i = 0
    while bx < x1 - 12:
        bw = 46 if i % 3 else 58
        bh = int(heights[i % len(heights)] * h)
        if bx + bw > x1 - 8:
            bw = x1 - 8 - bx
        dr.rectangle([bx, base - bh, bx + bw, base], fill=(18, 38, 70))
        for wy in range(base - bh + 8, base - 6, 12):
            for wx in range(bx + 6, bx + bw - 6, 12):
                if ((wx // 12) + (wy // 12)) % 2 == 0:
                    dr.rectangle([wx, wy, wx + 4, wy + 6], fill=GOLD)
        bx += bw + 6
        i += 1
    # Gold-outlined plaque carrying the big 96 and its label, so the
    # stock line and skyline never strike through the text.
    fs = max(40, min(56, h - 82))
    cx = (x0 + x1) // 2
    plaque_top = y0 + 6
    plaque_bot = plaque_top + fs + 34
    dr.rectangle([cx - 108, plaque_top, cx + 108, plaque_bot],
                 fill=(36, 64, 110), outline=GOLD, width=1)
    f96 = F_SERIF_B(fs)
    dr.text((cx, plaque_top + 2), "96", font=f96, fill=GOLD,
            anchor="ma", stroke_width=2, stroke_fill=(36, 64, 110))
    flab = F_SANS_B(13)
    dr.text((cx, plaque_top + fs + 12), "THE ORACLE OF OMAHA",
            font=flab, fill=GOLD, anchor="ma")


def ill_mauritania(dr, x0, y0, x1, y1):
    """Dusk sky, crescent moon, waves, small wooden boat."""
    h = y1 - y0
    mid = y0 + int(0.52 * h)
    dr.rectangle([x0, y0, x1, mid], fill=(30, 66, 88))
    dr.rectangle([x0, mid, x1, y1], fill=SEA)
    # Crescent moon, upper right.
    mr = max(6, int(0.28 * h))
    mx, my = x1 - 14 - 2 * mr, y0 + 3
    dr.ellipse([mx, my, mx + 2 * mr, my + 2 * mr], fill=(240, 225, 170))
    dr.ellipse([mx + mr // 2, my - 2, mx + 2 * mr + mr // 2, my + 2 * mr - 2],
               fill=(30, 66, 88))
    # Wave lines.
    for k, f in enumerate((0.14, 0.42, 0.70)):
        wy = mid + int(f * (h - (mid - y0)))
        step = 26 - k * 4
        for wx in range(x0 + 4, x1 - 4, step):
            dr.arc([wx, wy, wx + step, wy + 8], 180, 360,
                   fill=(62, 107, 138), width=2)
    # Wooden boat, centre.
    cx = (x0 + x1) // 2
    cy = mid + int(0.18 * h)
    hw = max(14, int(0.06 * (x1 - x0)))
    hh = max(5, int(0.22 * h))
    dr.polygon([(cx - hw, cy), (cx + hw, cy), (cx + hw - 6, cy + hh),
                (cx - hw + 6, cy + hh)], fill=(138, 90, 43))
    mast = max(8, int(0.32 * h))
    dr.line([(cx, cy), (cx, cy - mast)], fill=(90, 58, 26), width=2)
    dr.polygon([(cx + 2, cy - mast), (cx + 2, cy - 2), (cx + 16, cy - 2)],
               fill=(245, 240, 225))
    dr.rectangle([cx - hw, cy, cx + hw, cy + 2], fill=ORANGE)


def ill_kimxi(dr, x0, y0, x1, y1):
    """Warm red ceremony: two flags flanking a domed hall, city behind."""
    h = y1 - y0
    dr.rectangle([x0, y0, x1, y1], fill=CRIMSON)
    # City horizon.
    base = y1
    bx = x0 + 6
    hs = [0.28, 0.40, 0.22, 0.34, 0.26, 0.44]
    i = 0
    while bx < x1 - 6:
        bw = 30
        bh = int(hs[i % len(hs)] * h)
        dr.rectangle([bx, base - bh, bx + bw, base], fill=(90, 21, 21))
        bx += bw + 4
        i += 1
    # Ceremonial hall, centre.
    cx = (x0 + x1) // 2
    hall_h = int(0.55 * h)
    hall_top = y1 - hall_h
    hw = min(52, (x1 - x0) // 6)
    dr.rectangle([cx - hw, hall_top, cx + hw, y1], fill=(168, 60, 48))
    dr.pieslice([cx - hw // 2, hall_top - hall_h // 2,
                 cx + hw // 2, hall_top + hall_h // 4],
                180, 360, fill=FLAG_GOLD)
    for col in (-hw + 14, -hw // 3, hw // 3, hw - 14):
        dr.rectangle([cx + col - 3, hall_top + 4, cx + col + 3, y1 - 2],
                     fill=(240, 210, 140))
    # Two flags on gold poles.
    for fx, stars in ((x0 + 40, 1), (x1 - 74, 5)):
        dr.line([(fx, y0 + 3), (fx, y1 - 3)], fill=FLAG_GOLD, width=2)
        fw, fh = 34, max(12, int(0.34 * h))
        dr.rectangle([fx, y0 + 4, fx + fw, y0 + 4 + fh],
                     fill=(178, 34, 34), outline=FLAG_GOLD, width=1)
        if stars == 1:
            _star(dr, fx + fw // 2, y0 + 4 + fh // 2, max(4, fh // 3),
                  FLAG_GOLD)
        else:
            _star(dr, fx + 10, y0 + 7, 4, FLAG_GOLD)
            for sx, sy in ((fx + 22, y0 + 6), (fx + 26, y0 + 11),
                           (fx + 22, y0 + 16), (fx + 15, y0 + 15)):
                _star(dr, sx, sy, 2, FLAG_GOLD)


def _star(dr, cx, cy, r, fill):
    """Five-point star from fixed geometry (no trig drift)."""
    pts = []
    import math
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    dr.polygon(pts, fill=fill)


def ill_kyiv(dr, x0, y0, x1, y1):
    """Grey-blue morning: embassy with columns, small drone, thin smoke."""
    h = y1 - y0
    dr.rectangle([x0, y0, x1, y1], fill=(154, 168, 181))
    # Thin smoke rising at the back.
    for sx in (x0 + 24, x0 + 38):
        dr.arc([sx, y0 + 2, sx + 16, y0 + int(0.4 * h)], 200, 340,
               fill=(220, 224, 228), width=2)
    # Embassy building.
    bx0, bx1 = x0 + 40, x1 - 90
    btop = y0 + int(0.38 * h)
    dr.rectangle([bx0, btop, bx1, y1], fill=(107, 124, 140))
    dr.rectangle([bx0 - 6, btop - 4, bx1 + 6, btop], fill=(90, 106, 122))
    for col in (bx0 + 12, (bx0 + bx1) // 2, bx1 - 12):
        dr.rectangle([col - 3, btop + 4, col + 3, y1 - 3],
                     fill=(225, 230, 234))
    for wx in range(bx0 + 22, bx1 - 14, 26):
        dr.rectangle([wx, btop + 8, wx + 10, btop + 16],
                     fill=(70, 84, 98))
    # Small flag on the roof.
    dr.line([(bx1 - 8, btop - 4), (bx1 - 8, btop - 12)], fill=INK, width=1)
    dr.rectangle([bx1 - 8, btop - 12, bx1 + 6, btop - 8], fill=(0, 0, 0))
    dr.rectangle([bx1 - 8, btop - 8, bx1 + 6, btop - 4], fill=(221, 0, 0))
    # Drone: cross with four rotors, upper right.
    dx, dy = x1 - 42, y0 + int(0.28 * h)
    dr.line([(dx - 12, dy), (dx + 12, dy)], fill=(40, 40, 44), width=2)
    dr.line([(dx, dy - 8), (dx, dy + 8)], fill=(40, 40, 44), width=2)
    for rx, ry in ((dx - 12, dy), (dx + 12, dy), (dx, dy - 8), (dx, dy + 8)):
        dr.ellipse([rx - 4, ry - 4, rx + 4, ry + 4],
                   outline=(40, 40, 44), width=1)


def ill_spain(dr, x0, y0, x1, y1):
    """Warm red-yellow: parliament dome behind, ballot box in front."""
    h = y1 - y0
    dr.rectangle([x0, y0, x1, y1], fill=(233, 185, 73))
    dr.rectangle([x0, y0, x1, y0 + 5], fill=(178, 34, 34))
    # Parliament silhouette.
    cx = (x0 + x1) // 2
    dr.rectangle([cx - 88, y1 - int(0.34 * h), cx + 88, y1],
                 fill=(138, 46, 46))
    dr.pieslice([cx - 24, y1 - int(0.72 * h), cx + 24, y1 - int(0.14 * h)],
                180, 360, fill=(138, 46, 46))
    # Ballot box.
    bx0, bx1 = cx - 42, cx + 42
    btop = y1 - int(0.72 * h)
    dr.rectangle([bx0, btop, bx1, y1 - 2], fill=(122, 31, 31))
    dr.rectangle([bx0 - 6, btop - 4, bx1 + 6, btop], fill=(90, 21, 21))
    dr.line([(cx - 14, btop - 2), (cx + 14, btop - 2)], fill=INK, width=2)
    # Ballot slipping in.
    btop2 = max(y0 + 2, btop - int(0.34 * h))
    dr.polygon([(cx - 12, btop2), (cx + 12, btop2), (cx + 8, btop - 2),
                (cx - 16, btop - 2)], fill=(255, 253, 245), outline=INK)
    dr.line([(cx - 7, btop2 + 4), (cx + 7, btop2 + 4)], fill=INK, width=1)


def ill_space(dr, x0, y0, x1, y1):
    """Black starfield, satellite above the arc of Earth."""
    h = y1 - y0
    dr.rectangle([x0, y0, x1, y1], fill=(10, 10, 24))
    # Fixed star field (deterministic arithmetic, no random).
    for i in range(22):
        sx = x0 + 8 + ((i * 97) % max(1, (x1 - x0 - 16)))
        sy = y0 + 3 + ((i * 53) % max(1, int(0.6 * h)))
        r = 1 if i % 4 else 2
        dr.ellipse([sx - r, sy - r, sx + r, sy + r], fill=WHITE)
    # Earth arc along the bottom (clipped to the illustration box by
    # paste_ill, so only the cap above the box edge shows).
    dr.ellipse([x0 - 60, y1 - int(0.62 * h), x1 + 60, y1 + 130],
               fill=(28, 68, 140))
    dr.ellipse([x0 - 40, y1 - int(0.5 * h), x1 + 40, y1 + 110],
               fill=(52, 110, 190))
    # Thin orbit line.
    dr.arc([x0 + 10, y0 - int(0.6 * h), x1 + 40, y1 + 10], 200, 330,
           fill=(180, 180, 200), width=1)
    # Satellite: body + two solar panels, upper right.
    sx, sy = x1 - 72, y0 + int(0.18 * h)
    dr.rectangle([sx, sy, sx + 22, sy + 12], fill=(220, 224, 230),
                 outline=INK)
    dr.rectangle([sx - 20, sy + 2, sx - 2, sy + 10], fill=(60, 90, 160),
                 outline=INK)
    dr.rectangle([sx + 24, sy + 2, sx + 42, sy + 10], fill=(60, 90, 160),
                 outline=INK)


# --- Page ------------------------------------------------------------------

def build():
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img)
    MX, RX = 20, 1004          # content left / right
    CW = RX - MX

    # --- Masthead (0..~106) ---
    f_mast = F_SERIF_B(58)
    dr.text((W // 2, 4), "THE WORLD", font=f_mast, fill=INK, anchor="ma")
    mbox = dr.textbbox((W // 2, 4), "THE WORLD", font=f_mast, anchor="ma")
    y = mbox[3] + 6
    hline(dr, MX, RX, y, width=2)
    hline(dr, MX, RX, y + 4, width=2)
    y += 10
    f_date = F_SERIF(19)
    dr.text((W // 2, y), "Thursday 3 December 2026", font=f_date,
            fill=INK, anchor="ma")
    f_side = F_SANS_B(13)
    dr.text((MX, y + 3), "WORLD NEWS", font=f_side, fill=INK, anchor="la")
    dr.text((RX, y + 3), "PRICE: FREE", font=f_side, fill=INK, anchor="ra")
    y += 26
    hline(dr, MX, RX, y, fill=GREY_LINE, width=1)
    hero_top = y + 6

    HERO_H = 514
    hero_bot = hero_top + HERO_H
    GAP = 8

    # --- Hero panel: Buffett (left, ~55%) ---
    hero_x0, hero_x1 = MX, 556
    right_x0 = hero_x1 + GAP
    dr.rectangle([hero_x0, hero_top, hero_x1, hero_bot], outline=INK, width=1)
    # Text block sizes (measured): kicker 20, headline 46, subhead 54,
    # body 10 lines x 23 = 230, gaps 30, bottom pad 8 -> 388.
    hero_txt_w = (hero_x1 - hero_x0) - 28
    body_lines = wrap(
        "Warren Buffett, the most famous investor of his age, dies "
        "peacefully in Omaha on Tuesday at 96, Berkshire Hathaway "
        "announces. He built a failing textile mill into a $1.2 trillion "
        "conglomerate over six decades. His succession is already done: "
        "Greg Abel took over as chief executive on 1 January, and his son "
        "Howard became chairman on 18 September. Berkshire shares slip "
        "about 1% after the news. He gave away more than $72 billion in "
        "his lifetime.",
        F_SERIF(20), hero_txt_w)
    hero_text_h = 20 + 6 + 46 + 6 + 54 + 6 + len(body_lines) * 23 + 8
    ill_h = HERO_H - hero_text_h
    paste_ill(img, ill_hero, hero_x0 + 1, hero_top + 1, hero_x1 - 1,
              hero_top + ill_h)
    ty = hero_top + ill_h + 8
    tx = hero_x0 + 14
    f_kick = F_SANS_B(16)
    dr.text((tx, ty), "WALL STREET", font=f_kick, fill=RED)
    ty += 20 + 6
    dr.text((tx, ty), "BUFFETT DIES AT 96", font=F_SERIF_B(42), fill=INK)
    ty += 46 + 6
    ty = draw_lines(dr, tx, ty, wrap(
        "The Oracle of Omaha leaves a $1.2 trillion empire in safe hands",
        F_SERIF(23), hero_txt_w), F_SERIF(23), INK, 27)
    ty += 6
    draw_lines(dr, tx, ty, body_lines, F_SERIF(20), INK, 23)

    # --- Right column: two stacked panels ---
    panel_h = (HERO_H - GAP) // 2
    right_panels = [
        ("MAURITANIA", "224 MIGRANTS DIE AT SEA",
         "Boat from Senegal capsizes off Nouadhibou; 171 survive",
         "At least 224 people die when an overcrowded wooden boat "
         "carrying 395 migrants capsizes off Mauritania on Tuesday. The "
         "boat left Bargny, near Dakar, on 19 November, bound for "
         "Spain's Canary Islands.",
         ill_mauritania, 26),
        ("CHINA", "KIM'S FIRST STATE VISIT",
         "North Korea's leader embraced in Beijing, 44 years on",
         "Kim Jong Un arrives in Beijing by armoured train for a "
         "three-day state visit, the first by a North Korean leader to "
         "China since 1982. It is Kim's seventh trip to China; Xi "
         "greets him with a 21-gun salute.",
         ill_kimxi, 26),
    ]
    rp_w = RX - right_x0
    rp_txt_w = rp_w - 24
    for i, (kick, head, sub, body, ill, head_size) in enumerate(right_panels):
        py0 = hero_top + i * (panel_h + GAP)
        py1 = py0 + panel_h
        dr.rectangle([right_x0, py0, RX, py1], outline=INK, width=1)
        sub_lines = wrap(sub, F_SERIF(19), rp_txt_w)
        body_lines = wrap(body, F_SERIF(18), rp_txt_w)
        text_h = (20 + 4 + 30 + 4 + len(sub_lines) * 22 + 4
                  + len(body_lines) * 20 + 6)
        ill_h = panel_h - text_h
        paste_ill(img, ill, right_x0 + 1, py0 + 1, RX - 1, py0 + ill_h)
        ty = py0 + ill_h + 6
        tx = right_x0 + 12
        dr.text((tx, ty), kick, font=f_kick, fill=RED)
        ty += 20 + 4
        dr.text((tx, ty), head, font=F_SERIF_B(head_size), fill=INK)
        ty += 30 + 4
        ty = draw_lines(dr, tx, ty, sub_lines, F_SERIF(19), INK, 22)
        ty += 4
        draw_lines(dr, tx, ty, body_lines, F_SERIF(18), INK, 20)

    # --- Bottom row: three panels (Kyiv | Spain | Space) ---
    bot_top = hero_bot + GAP
    BOT_H = 268
    bot_bot = bot_top + BOT_H
    bw = 322
    bxs = [MX, MX + bw + 8, MX + 2 * (bw + 8)]
    bottom_panels = [
        ("UKRAINE", "DRONE HITS KYIV EMBASSY",
         "Russian drones kill 8 in Kyiv and injure 47 on Wednesday. One "
         "explodes outside the German embassy; staff are safe. Six more "
         "die at a bus station in Kharkiv. Twenty-four are killed across "
         "Ukraine.",
         ill_kyiv),
        ("SPAIN", "SÁNCHEZ STEPS DOWN",
         "Pedro Sánchez resigns as Socialist leader after Sunday's snap "
         "election defeat. The People's Party wins 132 seats and Vox 52 "
         "— 184 of 350, above the 176 majority. Feijóo is set to become "
         "prime minister. The Socialists fall to 116 seats; turnout was "
         "79.52%, the highest since 1982.",
         ill_spain),
        ("SPACE", "CHINA 'TESTED' A SPACE WEAPON",
         "Reuters reports China tested a kinetic space weapon in low "
         "orbit in late October, able to strike another satellite, "
         "alarming US officials. The Pentagon confirms it knew of the "
         "test, which left no dangerous debris.",
         ill_space),
    ]
    for (kick, head, body, ill), bx0 in zip(bottom_panels, bxs):
        bx1 = bx0 + bw
        dr.rectangle([bx0, bot_top, bx1, bot_bot], fill=BONE,
                     outline=INK, width=1)
        txt_w = bw - 24
        head_lines = wrap(head, F_SERIF_B(24), txt_w)
        body_lines = wrap(body, F_SERIF(17), txt_w)
        text_h = (18 + 4 + len(head_lines) * 27 + 4
                  + len(body_lines) * 19 + 6)
        ill_h = BOT_H - text_h
        paste_ill(img, ill, bx0 + 1, bot_top + 1, bx1 - 1, bot_top + ill_h)
        ty = bot_top + ill_h + 6
        tx = bx0 + 12
        dr.text((tx, ty), kick, font=F_SANS_B(15), fill=RED)
        ty += 18 + 4
        ty = draw_lines(dr, tx, ty, head_lines, F_SERIF_B(24), INK, 27)
        ty += 4
        draw_lines(dr, tx, ty, body_lines, F_SERIF(17), INK, 19)

    # --- Briefs strip ---
    strip_top = bot_bot + GAP
    strip_items = [
        "Mexico: magnitude 6.8 quake hits Chiapas; felt in Mexico City, "
        "4 hurt, no deaths",
        "Climate: November is the first month more than 2°C above "
        "pre-industrial levels",
        "Michael Caine, the legendary British actor, dies aged 93",
        "US: Trump urges Congress to approve a $1.5 trillion military "
        "budget",
        "BBC launches an independent review of its Israel-Palestine "
        "coverage",
        "California opens the world's largest wildlife crossing",
    ]
    f_strip = F_SANS(15)
    dr.rectangle([MX, strip_top, RX, strip_top + 92], fill=STRIP_BG)
    hline(dr, MX, RX, strip_top, fill=GREY_LINE, width=1)
    sy = strip_top + 6
    for item in strip_items:
        dr.text((MX + 12, sy), "•", font=f_strip, fill=RED)
        dr.text((MX + 30, sy), item, font=f_strip, fill=INK)
        sy += 14
    strip_bot = strip_top + 92

    # --- Footer: sources, bottom edge at y=1016 (8 px margin) ---
    hline(dr, MX, RX, strip_bot + 4, fill=GREY_LINE, width=1)
    dr.text((W // 2, 1016),
            "Sources: Berkshire Hathaway, BBC, AP, Reuters, Xinhua, USGS "
            "— 3 Dec 2026",
            font=F_SANS(14), fill=INK, anchor="mb")
    return img


def main(argv):
    out = argv[1] if len(argv) > 1 else os.path.join(HERE, "entry.png")
    img = build()
    img.save(out, "PNG")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
