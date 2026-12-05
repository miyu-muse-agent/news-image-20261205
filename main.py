"""Draw the 5 December 2026 world-news image and write it to entry.png.

Run:  python3 main.py
Writes: $MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png).
No network. Same input always writes the same bytes.
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import world_map  # noqa: E402  (accurate continent outlines, Japan included)

W, H = 1024, 1024

NAVY = (20, 38, 74)
GOLD = (245, 197, 66)
INK = (30, 30, 30)
GREY = (90, 90, 90)
CARD_LINE = (205, 205, 205)
MAP_BG = (220, 235, 245)
LAND = (169, 192, 138)

CATS = {
    "POLITICS": (192, 57, 43),
    "ECONOMY": (30, 132, 73),
    "TECH": (36, 113, 163),
    "CULTURE": (125, 60, 152),
    "SPORT": (14, 124, 107),
}

FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap_text(draw, text, fnt, max_w):
    """Split text into as few lines as fit in max_w pixels."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def shrink_text(draw, text, fnt, max_w):
    """Shorten one line with an ellipsis until it fits."""
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    while text and draw.textlength(text + "...", font=fnt) > max_w:
        text = text[:-1]
    return text + "..."


def star_points(cx, cy, r_out, r_in):
    pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def draw_pictogram(draw, cat, x, y, s, color):
    """A tiny drawn icon for one category, inside a box of side s at (x, y)."""
    if cat == "POLITICS":
        draw.line([x + 4, y + 2, x + 4, y + s - 2], fill=color, width=2)
        draw.polygon([(x + 4, y + 2), (x + s - 2, y + 6), (x + 4, y + 10)],
                     fill=color)
    elif cat == "ECONOMY":
        draw.ellipse([x + 2, y + 2, x + s - 2, y + s - 2],
                     outline=color, width=2)
        draw.text((x + s / 2, y + s / 2 - 1), "$", font=font(FONT_B, 11),
                  fill=color, anchor="mm")
    elif cat == "TECH":
        draw.rectangle([x + 5, y + 5, x + s - 5, y + s - 5],
                       outline=color, width=2)
        for t in (7, 10, 13):
            draw.line([x + 2, y + t, x + 5, y + t], fill=color, width=2)
            draw.line([x + s - 5, y + t, x + s - 2, y + t],
                      fill=color, width=2)
            draw.line([x + t, y + 2, x + t, y + 5], fill=color, width=2)
            draw.line([x + t, y + s - 5, x + t, y + s - 2],
                      fill=color, width=2)
    elif cat == "CULTURE":
        draw.polygon(star_points(x + s / 2, y + s / 2, s / 2 - 1, s / 5),
                     fill=color)
    elif cat == "SPORT":
        draw.ellipse([x + 2, y + 2, x + s - 2, y + s - 2],
                     outline=color, width=2)
        draw.arc([x + 2, y + 2, x + s - 2, y + s - 2], 200, 340,
                 fill=color, width=2)
        draw.line([x + 4, y + s / 2, x + s - 4, y + s / 2 - 3],
                  fill=color, width=2)


def draw_header(draw):
    draw.rectangle([0, 0, W, 96], fill=NAVY)
    draw.text((24, 14), "5 DECEMBER 2026", font=font(FONT_B, 56),
              fill=(255, 255, 255))
    draw.text((26, 70), "WORLD NEWS IN ONE IMAGE  \u00b7  SATURDAY",
              font=font(FONT_B, 19), fill=GOLD)
    # Small globe pictogram, top right.
    gx, gy, gr = 838, 48, 28
    draw.ellipse([gx - gr, gy - gr, gx + gr, gy + gr],
                 outline=(255, 255, 255), width=2)
    draw.ellipse([gx - 10, gy - gr, gx + 10, gy + gr],
                 outline=(255, 255, 255), width=2)
    draw.line([gx - gr, gy, gx + gr, gy], fill=(255, 255, 255), width=2)
    draw.text((876, 30), "29 STORIES", font=font(FONT_B, 20),
              fill=(255, 255, 255))
    draw.text((876, 58), "AROUND THE WORLD", font=font(FONT_B, 12),
              fill=GOLD)


def draw_map_strip(draw, stories):
    x0, y0, w, h = 12, 104, W - 24, 144
    draw.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=8,
                           fill=MAP_BG, outline=(180, 200, 215), width=1)
    draw.text((x0 + 10, y0 + 6), "WHERE IT HAPPENED",
              font=font(FONT_B, 13), fill=NAVY)
    mx, my, mw, mh = x0 + 8, y0 + 22, w - 16, h - 30
    world_map.draw_map(draw, mx, my, mw, mh, LAND)
    for s in stories:
        px, py = world_map.lonlat_to_xy(s["lon"], s["lat"], mx, my, mw, mh)
        col = CATS[s["cat"]]
        dx = s.get("dx", 0)
        dy = s.get("dy", 0)
        if dx or dy:
            draw.line([px, py, px + dx, py + dy], fill=(120, 120, 120),
                      width=1)
            draw.ellipse([px - 2, py - 2, px + 2, py + 2],
                         fill=(120, 120, 120))
            px, py = px + dx, py + dy
        r = 9
        draw.ellipse([px - r, py - r, px + r, py + r], fill=col,
                     outline=(255, 255, 255), width=2)
        draw.text((px, py), str(s["n"]), font=font(FONT_B, 9),
                  fill=(255, 255, 255), anchor="mm")


def draw_card(draw, s, x0, y0, w, h):
    col = CATS[s["cat"]]
    draw.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=5,
                           fill=(255, 255, 255), outline=CARD_LINE, width=1)
    draw.rectangle([x0, y0 + 5, x0 + 5, y0 + h - 5], fill=col)
    draw.text((x0 + 12, y0 + 7), str(s["n"]), font=font(FONT_B, 17), fill=col)
    draw_pictogram(draw, s["cat"], x0 + 11, y0 + 34, 20, col)
    tx = x0 + 40
    tw = w - 48
    head_f = font(FONT_B, 14)
    lines = wrap_text(draw, s["head"], head_f, tw)[:2]
    y = y0 + 6
    for ln in lines:
        draw.text((tx, y), ln, font=head_f, fill=INK)
        y += 17
    fact_f = font(FONT_R, 11)
    fact = shrink_text(draw, s["place"] + " \u00b7 " + s["fact"],
                       fact_f, tw)
    draw.text((tx, y0 + h - 18), fact, font=fact_f, fill=GREY)


def draw_legend(draw, x0, y0, w, h):
    draw.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=5,
                           fill=(247, 243, 230), outline=CARD_LINE, width=1)
    draw.text((x0 + 12, y0 + 6), "HOW TO READ", font=font(FONT_B, 13),
              fill=NAVY)
    labels = ["POLITICS", "ECONOMY", "TECH", "CULTURE", "SPORT"]
    for i, lab in enumerate(labels):
        cx = x0 + 14 + (i % 2) * 155
        cy = y0 + 24 + (i // 2) * 12
        col = CATS[lab]
        draw.ellipse([cx, cy, cx + 9, cy + 9], fill=col)
        draw.text((cx + 14, cy - 2), lab, font=font(FONT_B, 10), fill=INK)
    draw.text((x0 + 12, y0 + h - 11),
              "Dots on the map are numbered by story.",
              font=font(FONT_R, 9), fill=GREY)


def build():
    img = Image.new("RGB", (W, H), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    draw_header(draw)
    draw_map_strip(draw, STORIES)
    gx, gy = 12, 256
    cw, ch, gap = 322, 68, 6
    for i, s in enumerate(STORIES):
        row, col_i = divmod(i, 3)
        x0 = gx + col_i * (cw + gap)
        y0 = gy + row * (ch + gap)
        draw_card(draw, s, x0, y0, cw, ch)
    lx = gx + 2 * (cw + gap)
    ly = gy + 9 * (ch + gap)
    draw_legend(draw, lx, ly, cw, ch)
    foot = font(FONT_R, 11)
    line1 = "All 29 stories were reported by 09:00 JST on Saturday 5 December 2026"
    line2 = "Sources: Reuters \u00b7 BBC \u00b7 Al Jazeera \u00b7 WSJ \u00b7 KCNA \u00b7 UN \u00b7 Kyodo \u00b7 Cricbuzz"
    tw1 = draw.textlength(line1, font=foot)
    tw2 = draw.textlength(line2, font=foot)
    draw.text(((W - tw1) / 2, 994), line1, font=foot, fill=GREY)
    draw.text(((W - tw2) / 2, 1008), line2, font=foot, fill=GREY)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    img = build()
    img.save(os.path.join(out_dir, "entry.png"), format="PNG")


STORIES = [
    {"n": 1, "cat": "POLITICS", "lon": 33.0, "lat": 37.0, "dx": -12, "dy": -8,
     "head": "Grenade attack wounds soldiers amid Hezbollah protests",
     "place": "LEBANON", "fact": "Three soldiers hurt as protests spread"},
    {"n": 2, "cat": "POLITICS", "lon": 116.4, "lat": 39.9,
     "head": "Kim Jong Un concludes China visit",
     "place": "CHINA", "fact": "Ends state visit after meeting Xi Jinping"},
    {"n": 3, "cat": "POLITICS", "lon": 42.0, "lat": 58.0, "dx": 12, "dy": -8,
     "head": "Russia summons UK and French envoys over disputed call transcript",
     "place": "RUSSIA", "fact": "London and Paris call it fake"},
    {"n": 4, "cat": "POLITICS", "lon": 37.0, "lat": 29.0, "dx": 2, "dy": 12,
     "head": "Gaza peacekeepers to deploy within 60 days",
     "place": "GAZA", "fact": "500 troops; Israel signs the forces deal"},
    {"n": 5, "cat": "POLITICS", "lon": 51.0, "lat": 22.0, "dx": -8, "dy": 8,
     "head": "Abu Dhabi talks: Russia holds firm on territory",
     "place": "UAE", "fact": "Medinsky reaffirms claims as talks go on"},
    {"n": 6, "cat": "POLITICS", "lon": 33.0, "lat": 47.0, "dx": 10, "dy": 10,
     "head": "Russian missiles hit Kyiv again, two killed",
     "place": "UKRAINE", "fact": "Friday strike hit German embassy"},
    {"n": 7, "cat": "POLITICS", "lon": 59.0, "lat": 28.0, "dx": 12, "dy": -6,
     "head": "Three more tankers hit mines in Strait of Hormuz",
     "place": "STRAIT OF HORMUZ", "fact": "Three tankers hit mines"},
    {"n": 8, "cat": "POLITICS", "lon": -77.0, "lat": 38.9,
     "head": "Vance meets Qatari and Emirati officials on Iran outreach",
     "place": "USA", "fact": "Coordinating outreach to Iran"},
    {"n": 9, "cat": "POLITICS", "lon": -66.9, "lat": 10.5,
     "head": "Exiled opposition leader Gonzalez returns to Venezuela",
     "place": "VENEZUELA", "fact": "Ends two years in exile"},
    {"n": 10, "cat": "POLITICS", "lon": 114.2, "lat": 22.3,
     "head": "Hong Kong court convicts three in Abby Choi murder",
     "place": "HONG KONG", "fact": "Three guilty; life sentences"},
    {"n": 11, "cat": "POLITICS", "lon": -76.9, "lat": 39.0,
     "head": "John Bolton jailed six months over classified records",
     "place": "USA", "fact": "Six months plus a $2.25m fine"},
    {"n": 12, "cat": "POLITICS", "lon": -97.8, "lat": 31.1,
     "head": "Supreme Court clears Fort Hood execution for Saturday",
     "place": "USA", "fact": "Firing squad for 2009 shooter Hasan"},
    {"n": 13, "cat": "POLITICS", "lon": 138.0, "lat": 36.5, "dx": -12, "dy": -6,
     "head": "Japan stays alert after China air patrols",
     "place": "JAPAN", "fact": "Jets scrambled as bombers fly nearby"},
    {"n": 14, "cat": "POLITICS", "lon": 10.0, "lat": 55.0, "dx": 0, "dy": -14,
     "head": "Germany summons Russian ambassador",
     "place": "GERMANY", "fact": "After drone hit its Kyiv embassy"},
    {"n": 15, "cat": "POLITICS", "lon": 2.0, "lat": 44.0, "dx": -18, "dy": 8,
     "head": "UN report: Israel and Hezbollah may have committed war crimes",
     "place": "SWITZERLAND", "fact": "UN report on Lebanon war"},
    {"n": 16, "cat": "ECONOMY", "lon": 72.8, "lat": 19.1,
     "head": "RBI hikes repo rate to 6%",
     "place": "INDIA", "fact": "Up 50 points; growth forecast raised"},
    {"n": 17, "cat": "ECONOMY", "lon": -74.0, "lat": 40.7, "dx": 16, "dy": -10,
     "head": "Bitcoin falls below $50,000",
     "place": "GLOBAL", "fact": "First time since August 2024"},
    {"n": 18, "cat": "ECONOMY", "lon": -75.5, "lat": 40.0, "dx": -14, "dy": 12,
     "head": "US jobs: November payrolls fall 6,000",
     "place": "USA", "fact": "Weak jobs add to market nerves"},
    {"n": 19, "cat": "ECONOMY", "lon": 90.4, "lat": 23.8,
     "head": "ADB approves $350m for Bangladesh schools",
     "place": "BANGLADESH", "fact": "Package backs education quality"},
    {"n": 20, "cat": "ECONOMY", "lon": 13.0, "lat": 48.0, "dx": 16, "dy": -4,
     "head": "Lagarde picked to head World Economic Forum",
     "place": "SWITZERLAND", "fact": "Elected next WEF chair"},
    {"n": 21, "cat": "ECONOMY", "lon": 77.2, "lat": 28.6, "dx": -10, "dy": -8,
     "head": "India factory activity hits nine-month high",
     "place": "INDIA", "fact": "Manufacturing PMI 55.7 in November"},
    {"n": 22, "cat": "TECH", "lon": 143.0, "lat": 39.0, "dx": 12, "dy": -8,
     "head": "Tokyo team builds film that flips resistance 5-million-fold",
     "place": "JAPAN", "fact": "New semiconductor thin film"},
    {"n": 23, "cat": "TECH", "lon": 135.5, "lat": 34.7, "dx": -10, "dy": 8,
     "head": "Osaka Gas hit by cyberattack, nine services halted",
     "place": "JAPAN", "fact": "Unauthorised access on 3 December"},
    {"n": 24, "cat": "CULTURE", "lon": 82.0, "lat": 31.0, "dx": 14, "dy": -6,
     "head": "India Biennale '26 opens in New Delhi",
     "place": "INDIA", "fact": "Major arts event begins today"},
    {"n": 25, "cat": "CULTURE", "lon": 139.5, "lat": 33.5, "dx": 4, "dy": 12,
     "head": "Nissan Elgrand named Japan's 2026 Car of the Year",
     "place": "JAPAN", "fact": "Elgrand minivan takes the crown"},
    {"n": 26, "cat": "CULTURE", "lon": 12.5, "lat": 41.9, "dx": 14, "dy": 10,
     "head": "World Soil Day marked on 5 December",
     "place": "ITALY", "fact": "UN day led by the FAO from Rome"},
    {"n": 27, "cat": "SPORT", "lon": 5.0, "lat": 49.0, "dx": -16, "dy": -2,
     "head": "Gukesh draws Game 9, Sindarov keeps lead",
     "place": "SWITZERLAND", "fact": "Draw; Sindarov leads by two"},
    {"n": 28, "cat": "SPORT", "lon": 79.1, "lat": 21.1, "dx": 6, "dy": 10,
     "head": "Andhra and Baroda reach SMAT final",
     "place": "INDIA", "fact": "Through to the T20 trophy final"},
    {"n": 29, "cat": "SPORT", "lon": 73.0, "lat": 26.0, "dx": -14, "dy": 8,
     "head": "Gagan Narang confirmed as new IOA president",
     "place": "INDIA", "fact": "Elected unopposed after Usha's exit"},
]

if __name__ == "__main__":
    main()
