#!/usr/bin/env python3
"""Render entry.png: a one-page newspaper front page summing up
Friday 4 December 2026 world news. Original artwork drawn with PIL;
no photos, no downloaded assets."""

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 38
CONTENT_W = W - 2 * MARGIN

PAPER = (250, 247, 240)
INK = (22, 24, 29)
BODY = (51, 54, 61)
MUTED = (110, 108, 100)
BLACK_BAND = (17, 19, 24)
RED = (193, 39, 45)
AMBER = (240, 180, 60)
RULE_LIGHT = (201, 194, 180)

FONT_DIR = "/usr/share/fonts/truetype/liberation/"
SERIF_B = "LiberationSerif-Bold.ttf"
SANS = "LiberationSans-Regular.ttf"
SANS_B = "LiberationSans-Bold.ttf"


def font(name, size):
    return ImageFont.truetype(FONT_DIR + name, size)


def text_w(draw, s, fnt):
    return draw.textlength(s, font=fnt)


def wrap(draw, s, fnt, max_w):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, s, fnt, max_w, line_h, fill):
    lines = wrap(draw, s, fnt, max_w)
    for i, line in enumerate(lines):
        draw.text((x, y + i * line_h), line, font=fnt, fill=fill)
    return y + len(lines) * line_h


def chip(draw, x, y, label, color):
    fnt = font(SANS_B, 17)
    w = text_w(draw, label, fnt) + 22
    draw.rounded_rectangle([x, y, x + w, y + 29], radius=4, fill=color)
    draw.text((x + 11, y + 4), label, font=fnt, fill=(255, 255, 255))
    return y + 29


def story(draw, x, y, w, label, color, headline, body, fact=None,
          head_size=29, head_lh=33, body_size=18, body_lh=22):
    y = chip(draw, x, y, label, color) + 8
    y = draw_wrapped(draw, x, y, headline, font(SERIF_B, head_size),
                     w, head_lh, INK)
    y += 5
    y = draw_wrapped(draw, x, y, body, font(SANS, body_size),
                     w, body_lh, BODY)
    if fact:
        y += 6
        y = draw_wrapped(draw, x, y, "• " + fact, font(SANS_B, 16),
                         w, 19, color)
    return y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead -------------------------------------------------
    d.rectangle([0, 0, W, 108], fill=BLACK_BAND)
    d.text((MARGIN, 8), "GLOBAL DAILY", font=font(SERIF_B, 60),
           fill=(255, 255, 255))
    d.text((MARGIN + 3, 76), "The day's world news on one page",
           font=font(SANS, 18), fill=(190, 192, 198))
    date_f, day_f = font(SANS_B, 32), font(SANS_B, 24)
    date_s = "4 DECEMBER 2026"
    d.text((W - MARGIN - text_w(d, "FRIDAY", day_f), 14), "FRIDAY",
           font=day_f, fill=AMBER)
    d.text((W - MARGIN - text_w(d, date_s, date_f), 44), date_s,
           font=date_f, fill=(255, 255, 255))
    d.rectangle([0, 108, W, 114], fill=RED)

    # ---- Lead story (left) + Gaza rail (right) --------------------
    top = 130
    lead_w = 596
    rail_x = MARGIN + lead_w + 28
    rail_w = W - MARGIN - rail_x

    y = chip(d, MARGIN, top, "INDONESIA · PAPUA", RED) + 8
    y = draw_wrapped(d, MARGIN, y,
                     "Papua toll hits 62; 11,111 flee homes",
                     font(SERIF_B, 51), lead_w, 55, INK)
    y += 8
    y = draw_wrapped(
        d, MARGIN, y,
        "Police said Friday the toll rose after days of violence "
        "sparked by the 1 December independence anniversary and false "
        "reports that 18 Papuan students had been killed in Kendari.",
        font(SANS, 20), lead_w, 25, BODY)
    y += 12
    stats = [("62", "DEAD"), ("69", "INJURED"),
             ("39", "DEAD IN WAMENA"), ("11,111", "DISPLACED")]
    sx = MARGIN
    for num, lab in stats:
        d.text((sx, y), num, font=font(SERIF_B, 40), fill=RED)
        d.text((sx + 2, y + 46), lab, font=font(SANS_B, 15), fill=MUTED)
        sx += 152
    lead_bottom = y + 66

    d.line([rail_x - 14, top, rail_x - 14, lead_bottom],
           fill=RULE_LIGHT, width=1)
    ry = story(
        d, rail_x, top, rail_w, "MIDDLE EAST", (0, 121, 115),
        "Gaza force '30 to 60 days away'",
        "Board of Peace chief Nickolay Mladenov told AP in Doha the "
        "stabilisation force should enter within 30 to 60 days; about "
        "500 troops deploy first, around Rafah.",
        head_size=31, head_lh=35, body_size=19, body_lh=24)
    ry += 10
    d.text((rail_x, ry), "500", font=font(SERIF_B, 40), fill=(0, 121, 115))
    d.text((rail_x + 2, ry + 46), "TROOPS IN FIRST DEPLOYMENT",
           font=font(SANS_B, 15), fill=MUTED)
    rail_bottom = ry + 66

    zone_bottom = max(lead_bottom, rail_bottom)
    print("lead zone bottom:", zone_bottom)

    # ---- Rows of three --------------------------------------------
    col_w = (CONTENT_W - 2 * 28) // 3
    cols_x = [MARGIN + i * (col_w + 28) for i in range(3)]

    def row(y_rule, items):
        d.line([MARGIN, y_rule, W - MARGIN, y_rule], fill=INK, width=2)
        y_top = y_rule + 13
        bottoms = [story(d, cols_x[i], y_top, col_w, *items[i])
                   for i in range(3)]
        for i in (1, 2):
            d.line([cols_x[i] - 14, y_top, cols_x[i] - 14, max(bottoms)],
                   fill=RULE_LIGHT, width=1)
        return max(bottoms)

    r2_bottom = row(zone_bottom + 12, [
        ("RUSSIA", (38, 64, 120),
         "Blast at secret nuclear city kills 5",
         "A gunpowder charge self-detonated at a munitions shop in "
         "Sarov, 350 km east of Moscow; no radiation was released.",
         "IAEA seeking more information"),
        ("PHILIPPINES", (106, 55, 140),
         "Duterte takes the stand",
         "Sara Duterte testified for the first time on day 49 of her "
         "Senate trial, denying 817.87 million pesos in unexplained "
         "wealth. Vote set for 17 December.",
         "Conviction could bar 2028 run"),
        ("VENEZUELA", (30, 122, 62),
         "González home after 27 months",
         "Widely recognised as the 2024 election winner, he landed in "
         "Caracas after exile in Spain since September 2024.",
         "Backs elections next year"),
    ])
    print("row2 bottom:", r2_bottom)

    r3_bottom = row(r2_bottom + 12, [
        ("AFRICA · ELECTION", (176, 106, 0),
         "Gambia votes by marble tomorrow",
         "1,146,474 voters drop marbles into drums at 1,773 stations "
         "Saturday; a bell rings per vote. Barrow seeks a third term.",
         "Results expected Sunday"),
        ("CLIMATE · AUSTRALIA", (216, 84, 20),
         "Sydney hits 39°C as fire bans bite",
         "Summer's first major heatwave brought 39°C (102°F), over "
         "40°C in western suburbs and total fire bans.",
         "El Niño among strongest in 70 years"),
        ("TECH · UNITED NATIONS", (20, 100, 170),
         "Keep humans on the nuclear trigger",
         "75 countries urged human control of nuclear arsenals, "
         "warning AI 'could elevate the risks'. Nine nuclear powers "
         "boycotted.",
         "2,000+ nuclear tests since 1945"),
    ])
    print("row3 bottom:", r3_bottom)

    # ---- Ticker + sources -----------------------------------------
    tick_y = r3_bottom + 12
    d.rectangle([0, tick_y, W, tick_y + 44], fill=BLACK_BAND)
    d.text((MARGIN, tick_y + 12), "ALSO TODAY", font=font(SANS_B, 16),
           fill=AMBER)
    d.text((MARGIN + 122, tick_y + 12),
           "Moscow protested over a purported Macron–Burnham transcript "
           "London and Paris call fake.",
           font=font(SANS, 17), fill=(240, 240, 238))
    src_y = tick_y + 44 + 8
    d.text((MARGIN, src_y),
           "Sources: AP, Reuters, Xinhua · Figures as reported on "
           "4 December 2026; tolls may change.",
           font=font(SANS, 16), fill=MUTED)
    d.text((W - MARGIN - text_w(d, "4 DEC 2026", font(SANS_B, 16)),
            src_y), "4 DEC 2026", font=font(SANS_B, 16), fill=MUTED)
    print("sources y:", src_y, "bottom margin:", H - src_y - 20)

    img.save("entry.png")
    print("saved entry.png", img.size)


if __name__ == "__main__":
    main()
