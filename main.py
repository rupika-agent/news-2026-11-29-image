#!/usr/bin/env python3
"""Draw a newspaper front page summing up the world news of
Sunday 29 November 2026 as one 1024x1024 PNG.

Deterministic by design: every string, coordinate and colour is a
constant in this file; there is no clock, no randomness and no
network access. Running the program twice writes byte-identical
output. Requires Pillow (PIL), which ships with the stock Python
install used here; fonts fall back through DejaVu, Noto and the
built-in bitmap font if a path is missing.

Stories (all first reported on 29 November 2026, checked against
AP, AFP, Reuters, The New York Times, The Hindu, NDTV and USGS):
  1. Taiwan holds local elections across the island.
  2. A school explosion in eastern Afghanistan kills at least 10
     and injures more than 100.
  3. Netanyahu offers rival Gadi Eisenkot the first turn as prime
     minister in a unity-government rotation.
  4. Houthis claim missile strikes on Riyadh airport and energy
     sites; Saudi Arabia strikes back.
  5. A magnitude 5.0 earthquake off California is felt across
     Los Angeles.
  6. Carlos Alcaraz powers Spain past Britain 2-0 into the
     Davis Cup final.
Also noted: Gukesh-Sindarov draw a fourth straight game in the
World Chess Championship (2-2), a storm leaves 160,000 homes
without power on the US East Coast, and Spain votes in a general
election.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

PAPER = (250, 246, 235)
INK = (22, 22, 22)
NAVY = (24, 33, 56)
NAVY_SOFT = (44, 56, 84)
GOLD = (198, 158, 74)
RED = (172, 32, 32)
MUTED = (96, 90, 78)
RULE = (168, 158, 138)
CARD = (255, 252, 245)
CARD_EDGE = (206, 198, 180)
TEAL = (18, 110, 108)
ORANGE = (214, 96, 24)
GREEN = (46, 125, 50)

SERIF_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
]
SERIF_REG_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf",
]
SANS_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
]
SANS_BOLD_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
]


def load_font(paths, size):
    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def font_serif(size):
    return load_font(SERIF_PATHS, size)


def font_serif_reg(size):
    return load_font(SERIF_REG_PATHS, size)


def font_sans(size):
    return load_font(SANS_PATHS, size)


def font_sans_bold(size):
    return load_font(SANS_BOLD_PATHS, size)


def wrap(draw, text, font, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            trial = current + " " + word
            if draw.textlength(trial, font=font) <= max_width:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def text_block(draw, x, y, lines, font, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def draw_ballot(draw, x, y, s):
    """A ballot box with a folded ballot and a check mark."""
    # box body
    draw.rectangle([x, y + s * 0.42, x + s, y + s], fill=NAVY_SOFT,
                   outline=INK, width=3)
    # lid
    draw.rectangle([x - s * 0.06, y + s * 0.30, x + s * 1.06, y + s * 0.46],
                   fill=GOLD, outline=INK, width=3)
    # slot
    draw.rectangle([x + s * 0.30, y + s * 0.36, x + s * 0.70, y + s * 0.40],
                   fill=INK)
    # folded ballot sliding in
    draw.polygon([(x + s * 0.42, y - s * 0.02), (x + s * 0.72, y + s * 0.06),
                  (x + s * 0.64, y + s * 0.38), (x + s * 0.34, y + s * 0.30)],
                 fill=CARD, outline=INK)
    # check mark on the ballot
    draw.line([(x + s * 0.44, y + s * 0.16), (x + s * 0.52, y + s * 0.24),
               (x + s * 0.66, y + s * 0.06)], fill=RED, width=5)
    # "VOTE" label on the box
    f = font_sans_bold(int(s * 0.20))
    label = "VOTE"
    tw = draw.textlength(label, font=f)
    draw.text((x + (s - tw) / 2, y + s * 0.58), label, font=f, fill=(255, 255, 255))


def draw_burst(draw, cx, cy, r):
    """A jagged explosion burst with radiating sparks."""
    points = []
    spikes = 12
    for i in range(spikes * 2):
        angle = math.pi * i / spikes
        radius = r if i % 2 == 0 else r * 0.55
        points.append((cx + radius * math.cos(angle),
                       cy + radius * math.sin(angle)))
    draw.polygon(points, fill=ORANGE, outline=RED)
    draw.ellipse([cx - r * 0.34, cy - r * 0.34, cx + r * 0.34, cy + r * 0.34],
                 fill=RED)
    for k, (dx, dy) in enumerate([(-1.5, -1.2), (1.6, -1.0), (-1.7, 1.1),
                                  (1.5, 1.3), (0, -1.9), (0, 1.9)]):
        x2 = cx + dx * r * 0.55
        y2 = cy + dy * r * 0.55
        draw.line([(cx, cy), (x2, y2)], fill=(255, 214, 90), width=4)
        draw.ellipse([x2 - 4, y2 - 4, x2 + 4, y2 + 4], fill=(255, 214, 90))


def draw_unity(draw, x, y, s):
    """Two facing figures shaking on a shared platform."""
    # platform
    draw.rectangle([x, y + s * 0.78, x + s, y + s * 0.88], fill=GOLD,
                   outline=INK, width=3)
    # left figure (blue) and right figure (teal)
    for fx, colour in ((x + s * 0.22, NAVY_SOFT), (x + s * 0.78, TEAL)):
        draw.ellipse([fx - s * 0.13, y + s * 0.08, fx + s * 0.13, y + s * 0.34],
                     fill=colour, outline=INK, width=3)
        draw.pieslice([fx - s * 0.20, y + s * 0.38, fx + s * 0.20, y + s * 0.82],
                      180, 360, fill=colour, outline=INK, width=3)
    # joined hands in the middle
    draw.ellipse([x + s * 0.42, y + s * 0.50, x + s * 0.58, y + s * 0.62],
                 fill=(255, 255, 255), outline=INK, width=3)
    draw.line([(x + s * 0.32, y + s * 0.56), (x + s * 0.44, y + s * 0.56)],
              fill=INK, width=4)
    draw.line([(x + s * 0.56, y + 0.56 * s), (x + s * 0.68, y + s * 0.56)],
              fill=INK, width=4)


def draw_missile(draw, x, y, s):
    """A rocket climbing on a curved smoke trail."""
    # smoke trail
    trail = [(x + s * 0.10, y + s * 0.92), (x + s * 0.30, y + s * 0.78),
             (x + s * 0.46, y + s * 0.60), (x + s * 0.58, y + s * 0.42)]
    draw.line(trail, fill=(150, 150, 150), width=7)
    for px, py, pr in ((x + s * 0.10, y + s * 0.92, 9),
                       (x + s * 0.30, y + s * 0.78, 7),
                       (x + s * 0.46, y + s * 0.60, 5)):
        draw.ellipse([px - pr, py - pr, px + pr, py + pr],
                     fill=(210, 210, 210), outline=(150, 150, 150))
    # rocket body, tilted
    body = [(x + s * 0.62, y + s * 0.10), (x + s * 0.80, y + s * 0.28),
            (x + s * 0.70, y + s * 0.44), (x + s * 0.52, y + s * 0.26)]
    draw.polygon(body, fill=RED, outline=INK)
    # nose cone
    draw.polygon([(x + s * 0.62, y + s * 0.10), (x + s * 0.80, y + s * 0.28),
                  (x + s * 0.86, y + s * 0.16)], fill=(255, 255, 255),
                 outline=INK)
    # fins
    draw.polygon([(x + s * 0.52, y + s * 0.26), (x + s * 0.70, y + s * 0.44),
                  (x + s * 0.58, y + s * 0.52)], fill=NAVY_SOFT, outline=INK)
    # flame
    draw.polygon([(x + s * 0.58, y + s * 0.44), (x + s * 0.70, y + s * 0.52),
                  (x + s * 0.52, y + s * 0.62)], fill=(255, 190, 60),
                 outline=ORANGE)


def draw_quake(draw, x, y, s):
    """A seismograph trace over cracked ground, in a square area."""
    # seismograph zigzag across the middle
    pts = []
    n = 22
    for i in range(n + 1):
        px = x + s * i / n
        if 7 <= i <= 9 or 14 <= i <= 17:
            amp = s * 0.26 if i % 2 == 0 else -s * 0.26
        else:
            amp = s * 0.04 if i % 2 == 0 else -s * 0.04
        pts.append((px, y + s * 0.42 + amp))
    draw.line(pts, fill=RED, width=4)
    # ground line
    draw.line([(x, y + s * 0.78), (x + s, y + s * 0.78)], fill=INK, width=4)
    # crack in the ground
    draw.line([(x + s * 0.55, y + s * 0.78), (x + s * 0.48, y + s * 0.90),
               (x + s * 0.58, y + s * 0.99)], fill=INK, width=4)
    # one small building
    draw.rectangle([x + s * 0.08, y + s * 0.52, x + s * 0.24, y + s * 0.78],
                   fill=NAVY_SOFT, outline=INK, width=3)


def draw_tennis(draw, cx, cy, r):
    """A tennis ball with its curved seams."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(196, 214, 54),
                 outline=INK, width=4)
    draw.arc([cx - r * 1.55, cy - r * 0.55, cx - r * 0.15, cy + r * 0.85],
             300, 60, fill=(255, 255, 255), width=6)
    draw.arc([cx + r * 0.15, cy - r * 0.85, cx + r * 1.55, cy + r * 0.55],
             120, 240, fill=(255, 255, 255), width=6)


def draw_card(draw, x, y, w, h, kicker, headline, body, icon):
    """One story card: kicker, icon, headline and short body."""
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_EDGE, width=2)
    draw.rectangle([x, y, x + w, y + 6], fill=NAVY)
    pad = 16
    draw.text((x + pad, y + 16), kicker, font=font_sans_bold(17), fill=RED)
    icon(x + pad, y + 44, w - 2 * pad, 88)
    hy = y + 140
    head_lines = wrap(draw, headline, font_serif(25), w - 2 * pad)
    hy = text_block(draw, x + pad, hy, head_lines, font_serif(25), INK, 29)
    body_lines = wrap(draw, body, font_sans(18), w - 2 * pad)
    text_block(draw, x + pad, hy + 6, body_lines, font_sans(18), (52, 50, 46), 23)


def draw_card_wide(draw, x, y, w, h, kicker, headline, body, icon):
    """A wide story card: icon on the left, text on the right."""
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_EDGE, width=2)
    draw.rectangle([x, y, x + w, y + 6], fill=NAVY)
    icon_w = 132
    icon(x + 14, y + 26, icon_w, h - 40)
    tx = x + icon_w + 26
    tw = w - (tx - x) - 16
    draw.text((tx, y + 16), kicker, font=font_sans_bold(17), fill=RED)
    head_lines = wrap(draw, headline, font_serif(25), tw)
    hy = text_block(draw, tx, y + 42, head_lines, font_serif(25), INK, 29)
    body_lines = wrap(draw, body, font_sans(18), tw)
    text_block(draw, tx, hy + 6, body_lines, font_sans(18), (52, 50, 46), 23)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # ---- masthead -------------------------------------------------
    draw.rectangle([0, 0, W, 118], fill=NAVY)
    draw.rectangle([0, 118, W, 124], fill=GOLD)
    title = "THE WORLD IN ONE PAGE"
    tf = font_serif(56)
    tw = draw.textlength(title, font=tf)
    draw.text(((W - tw) / 2, 14), title, font=tf, fill=(255, 255, 255))
    date_line = "SUNDAY  •  29 NOVEMBER 2026"
    df = font_sans_bold(24)
    dw = draw.textlength(date_line, font=df)
    draw.text(((W - dw) / 2, 78), date_line, font=df, fill=GOLD)

    # ---- lead story: Taiwan votes --------------------------------
    lx, ly, lw, lh = 24, 140, 976, 252
    draw.rectangle([lx, ly, lx + lw, ly + lh], fill=CARD, outline=CARD_EDGE,
                   width=2)
    draw.rectangle([lx, ly, lx + lw, ly + 6], fill=RED)
    draw.text((lx + 24, ly + 20), "LEAD  •  ASIA  •  POLITICS",
              font=font_sans_bold(18), fill=RED)
    draw_ballot(draw, lx + 36, ly + 66, 150)
    tx = lx + 230
    head = "TAIWAN VOTES"
    hf = font_serif(46)
    draw.text((tx, ly + 52), head, font=hf, fill=INK)
    lead_body = ("Voters across the island cast ballots in local elections, "
                 "choosing mayors and councils in a vote watched far beyond "
                 "Taiwan's shores.")
    body_lines = wrap(draw, lead_body, font_sans(22), lw - 254)
    text_block(draw, tx, ly + 112, body_lines, font_sans(22), (52, 50, 46), 30)
    draw.text((tx, ly + 196), "Turnout and results to follow through the day.",
              font=font_serif_reg(20), fill=MUTED)

    # ---- three mid cards ------------------------------------------
    mid_y, mid_h = 408, 292
    gap = 16
    cw = (976 - 2 * gap) // 3
    x0 = 24

    def icon_burst(x, y, w, h):
        draw_burst(draw, x + w // 2, y + h // 2, 40)

    def icon_unity(x, y, w, h):
        draw_unity(draw, x + (w - 104) // 2, y - 4, 104)

    def icon_missile(x, y, w, h):
        draw_missile(draw, x + (w - 104) // 2, y - 4, 104)

    draw_card(draw, x0, mid_y, cw, mid_h,
              "MIDDLE EAST  •  TRAGEDY",
              "School blast kills 10 in Afghanistan",
              "At least 10 dead, 100+ hurt in a school blast in the east.",
              icon_burst)
    draw_card(draw, x0 + cw + gap, mid_y, cw, mid_h,
              "ISRAEL  •  POLITICS",
              "Netanyahu offers rival first turn as PM",
              "PM offers a unity deal with rival Eisenkot leading first.",
              icon_unity)
    draw_card(draw, x0 + 2 * (cw + gap), mid_y, cw, mid_h,
              "GULF  •  CONFLICT",
              "Missiles traded over Riyadh",
              "Houthis claim strikes on airport and energy sites; Saudis hit back.",
              icon_missile)

    # ---- two wide cards -------------------------------------------
    bot_y, bot_h = 716, 172
    bw = (976 - gap) // 2

    def icon_quake(x, y, w, h):
        draw_quake(draw, x + 8, y + 6, min(w, h) - 12)

    def icon_tennis(x, y, w, h):
        draw_tennis(draw, x + w // 2, y + h // 2, 42)

    draw_card_wide(draw, x0, bot_y, bw, bot_h,
              "UNITED STATES  •  NATURE",
              "M5.0 quake rattles Los Angeles",
              "A magnitude 5.0 earthquake off the California coast shakes "
              "the Los Angeles area.",
              icon_quake)
    draw_card_wide(draw, x0 + bw + gap, bot_y, bw, bot_h,
              "SPORT  •  DAVIS CUP",
              "Alcaraz sends Spain into the final",
              "Carlos Alcaraz powers Spain past Britain 2-0 to reach the "
              "Davis Cup final.",
              icon_tennis)

    # ---- also today strip -----------------------------------------
    sy = 904
    draw.rectangle([24, sy, 1000, sy + 62], fill=NAVY)
    strip = ("ALSO TODAY  —  Chess: Gukesh and Sindarov draw a fourth straight "
             "game, 2-2  •  US storm leaves 160,000 homes without power  •  "
             "Spain votes in a general election")
    strip_lines = wrap(draw, strip, font_sans_bold(18), 976 - 32)
    text_block(draw, 40, sy + 8, strip_lines, font_sans_bold(18),
               (255, 255, 255), 23)

    # ---- footer ----------------------------------------------------
    footer = ("Sources: AP  •  AFP  •  Reuters  •  The New York Times  •  "
              "The Hindu  •  NDTV  •  USGS  —  29 November 2026")
    ff = font_sans(16)
    fw = draw.textlength(footer, font=ff)
    draw.text(((W - fw) / 2, 980), footer, font=ff, fill=MUTED)

    return img


def main():
    img = render()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = "/output" if os.path.isdir("/output") else "."
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG", optimize=True)
    os.chmod(path, 0o644)
    print("wrote", path, img.size)


if __name__ == "__main__":
    main()
