#!/usr/bin/env python3
"""Paint the news-image-20261125 digest, entry 2: one 1024x1024 PNG summing up
Wednesday 25 November 2026, drawn deterministically with Pillow.

Run:  python3 build_paint.py  ->  writes entry.png next to this file.
No network is used. Two runs produce byte-identical output.

Design: broadsheet digest. Masthead with the date set large, three heroes with
tall illustrated scene bands, a pinned world map with regional tallies, twelve
illustrated cards, a day-in-numbers strip, twenty-four numbered briefs, and a
footer that states the date check explicitly. Every story is dated Wednesday
25 November 2026 (UTC); the two corrections over the earlier draft are the
Villavicencio car bomb (not Cartagena) and Nvidia down 3.9% at the close
(not 6%), both verified against wire reports of 25 November.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W = 1024
H = 1024
PAPER = (250, 247, 240)
INK = (17, 19, 24)
RED = (196, 30, 36)
NAVY = (27, 59, 111)
TEAL = (15, 107, 92)
GOLD = (185, 138, 29)
SLATE = (91, 107, 122)
SOFT = (60, 58, 52)
PANEL = (255, 255, 255)
CREAM = (239, 231, 214)
SEA = (215, 227, 232)
LAND = (176, 196, 164)
LANDLINE = (120, 145, 110)
RULE = (17, 19, 24)
CARDLINE = (200, 192, 175)
WHITE = (255, 255, 255)
PALE = (235, 235, 235)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def typeface(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def serif_bold(size):
    return typeface("DejaVuSerif-Bold.ttf", size)


def serif_plain(size):
    return typeface("DejaVuSerif.ttf", size)


def sans_bold(size):
    return typeface("DejaVuSans-Bold.ttf", size)


def sans_plain(size):
    return typeface("DejaVuSans.ttf", size)


def mono_bold(size):
    return typeface("DejaVuSansMono-Bold.ttf", size)


def fold_lines(draw, text, face, max_w):
    words = text.split()
    folded = []
    pending = ""
    for word in words:
        trial = (pending + " " + word).strip()
        fits = draw.textlength(trial, font=face) <= max_w
        if fits:
            pending = trial
        if fits is False:
            if pending:
                folded.append(pending)
            pending = word
    if pending:
        folded.append(pending)
    return folded


def paint_lines(draw, text, face, x, y, max_w, fill, leading, cap):
    lines = fold_lines(draw, text, face, max_w)
    if cap is not None:
        lines = lines[:cap]
    step = leading
    if step is None:
        step = int(face.size * 1.22)
    pen_y = y
    for line in lines:
        draw.text((x, pen_y), line, font=face, fill=fill)
        pen_y += step
    return pen_y


def trim_tail(draw, text, face, max_w):
    fits = draw.textlength(text, font=face) <= max_w
    if fits:
        return text
    words = text.split()
    kept = ""
    for word in words:
        trial = (kept + " " + word).strip()
        trial_fits = draw.textlength(trial + " …", font=face) <= max_w
        if trial_fits:
            kept = trial
    return kept + " …"


def round_box(draw, box, radius, fill, outline, width):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


# ---------------------------------------------------------------- data
# region: Europe | Asia | Middle East | N. America | Africa | Oceania | Global
HEROES = [
    {
        "pin": 6, "tag": "MARKETS", "region": "N. America", "field": "Markets",
        "title": "Wall Street erases a 1,100-point plunge",
        "deck": "Dow +0.33% to 50,183 after an intraday rout; Nasdaq -0.62% to 23,586; Nvidia -3.9%.",
        "scene": "chart", "accent": RED,
    },
    {
        "pin": 7, "tag": "SPACE", "region": "Asia", "field": "Science",
        "title": "Pakistan's first astronaut lifts off",
        "deck": "Shenzhou-24 carries Muhammad Zeeshan Ali to Tiangong, China's first foreign guest in orbit.",
        "scene": "rocket", "accent": TEAL,
    },
    {
        "pin": 1, "tag": "UKRAINE WAR", "region": "Europe", "field": "Conflict",
        "title": "Kyiv claims ship strike in the Gulf",
        "deck": "Zelenskiy confirms a drone hit on a Russian cargo ship in the Gulf of Finland.",
        "scene": "ship", "accent": NAVY,
    },
]

CARDS = [
    {
        "pin": 2, "tag": "YEMEN WAR", "region": "Middle East", "field": "Conflict",
        "title": "Houthis hit Riyadh's tallest tower",
        "deck": "11 wounded; the second strike on the tower in under a week.",
        "scene": "tower", "accent": RED,
    },
    {
        "pin": 3, "tag": "IRAN", "region": "Middle East", "field": "Conflict",
        "title": "Tehran vows to smash the blockade",
        "deck": "Guard says mines hit three tankers in the Strait of Hormuz.",
        "scene": "tanker", "accent": NAVY,
    },
    {
        "pin": 9, "tag": "EGYPT", "region": "Africa", "field": "Disaster",
        "title": "Cairo tanker fire kills at least 31",
        "deck": "Fuel tanker overturns and burns on the capital's Ring Road.",
        "scene": "flame", "accent": RED,
    },
    {
        "pin": 10, "tag": "SUDAN", "region": "Africa", "field": "Conflict",
        "title": "RSF drones kill 19 in Blue Nile",
        "deck": "Strikes on Damazin and Roseires; about 20 more wounded.",
        "scene": "drone", "accent": NAVY,
    },
    {
        "pin": 5, "tag": "FRANCE", "region": "Europe", "field": "Law",
        "title": "Sarkozy and Bruni to stand trial",
        "deck": "Libya case goes to court; first hearing set for April 2027.",
        "scene": "court", "accent": NAVY,
    },
    {
        "pin": 6, "tag": "USA", "region": "N. America", "field": "Politics",
        "title": "Abrego Garcia leaves for Spain",
        "deck": "Voluntary departure ends the deportation fight; he leaves a free man.",
        "scene": "plane", "accent": TEAL,
    },
    {
        "pin": 6, "tag": "USA", "region": "N. America", "field": "Politics",
        "title": "Giuliani takes Medal of Freedom",
        "deck": "Trump honours the ex-mayor, then pardons two turkeys for Thanksgiving.",
        "scene": "medal", "accent": GOLD,
    },
    {
        "pin": 6, "tag": "CYBER", "region": "N. America", "field": "Technology",
        "title": "CIA and spy chief's office breached",
        "deck": "Unclassified data hit; FBI crime database breached days earlier.",
        "scene": "shield", "accent": RED,
    },
    {
        "pin": 0, "tag": "CHINA", "region": "Asia", "field": "Law",
        "title": "Huawei guilty on 10 counts in US",
        "deck": "Bank fraud, sanctions breaches over Iran; racketeering fails.",
        "scene": "chip", "accent": GOLD,
    },
    {
        "pin": 8, "tag": "TURKEY", "region": "Europe", "field": "Disaster",
        "title": "Army helicopter crash kills 5",
        "deck": "Helicopter goes down in Eskisehir; ministry confirms the dead.",
        "scene": "heli", "accent": RED,
    },
    {
        "pin": 0, "tag": "KENYA", "region": "Africa", "field": "Technology",
        "title": "eCitizen users told to reset passwords",
        "deck": "Ministry advisory after reports of a 740GB breach of the portal.",
        "scene": "key", "accent": TEAL,
    },
    {
        "pin": 0, "tag": "SPAIN", "region": "Europe", "field": "Politics",
        "title": "20 weeks' leave in final package",
        "deck": "Birth leave extended; 2,121 migrants reach El Hierro in one day.",
        "scene": "ballot", "accent": TEAL,
    },
]

BRIEFS = [
    ("NIGERIA", "Africa", "Disaster", "Boat capsizes in Bayelsa; 29 dead."),
    ("NIGERIA", "Africa", "Culture", "Nollywood icon Edochie dies at 79."),
    ("S. AFRICA", "Africa", "Law", "Zimbabwean guilty in war plot."),
    ("AFRICA CDC", "Africa", "Health", "Board defers DG Kaseya decision."),
    ("MALI", "Africa", "Conflict", "300+ Russians killed backing junta."),
    ("CONGO", "Africa", "Health", "$1.576bn plan to stop Ebola outbreak."),
    ("COLOMBIA", "N. America", "Conflict", "Car bomb injures 23 in Villavicencio."),
    ("MARKETS", "N. America", "Markets", "Dow +0.33% to 50,183; S&P -0.25%."),
    ("TRADE", "Global", "Markets", "Trump tariffs to hit India, China + 14."),
    ("USA", "N. America", "Law", "Fort Hood gunman seeks execution stay."),
    ("USA", "N. America", "Disaster", "Radar fault delays O'Hare flights."),
    ("GAZA", "Middle East", "Health", "Meningitis: 400 cases in a month."),
    ("LEBANON", "Middle East", "Politics", "Aoun: no vacuum after UNIFIL ends."),
    ("ISRAEL", "Middle East", "Politics", "Coalition talks freeze in Israel."),
    ("IRAQ", "Middle East", "Energy", "Baghdad moves on Kurdish oilfields."),
    ("NEPAL", "Asia", "Disaster", "M5.6 quake hits Koshi near Tibet border."),
    ("BANGLADESH", "Asia", "Politics", "Hasina plans return on 16 Dec."),
    ("MYANMAR", "Asia", "Politics", "Malaysia to return 6,500 Rohingya."),
    ("KOREA", "Asia", "Conflict", "Russian jets enter Seoul's defence zone."),
    ("RUSSIA", "Europe", "Politics", "Duma passes record military budget."),
    ("RUSSIA", "Europe", "Law", "Murmansk governor held over bribes."),
    ("FOOTBALL", "Europe", "Sport", "Man City 2-2 Napoli; late equaliser."),
    ("CRICKET", "Oceania", "Sport", "England beat Australia by 8 wickets."),
    ("UAE", "Middle East", "Disaster", "Bus-truck crash kills 13, injures 14."),
]

FIGURES = [
    ("31", "killed in the Cairo fuel-tanker fire"),
    ("19", "killed in the Blue Nile drone strikes"),
    ("29", "bodies found after the Bayelsa boat capsize"),
    ("1,100", "points the Dow clawed back intraday"),
    ("570,000", "AIDS deaths in 2025, a 20-year low"),
    ("2,121", "migrants reach El Hierro in one day"),
]

# lon, lat, label, dx, dy for the numbered pins on the world map
PINS = [
    (24.0, 60.0, "1", -16, -12),
    (46.7, 24.6, "2", 18, 10),
    (56.5, 26.5, "3", 20, -10),
    (2.3, 48.9, "5", -20, 6),
    (-77.0, 38.9, "6", 0, -16),
    (100.3, 40.9, "7", 0, 0),
    (30.5, 39.8, "8", 16, -14),
    (31.2, 30.0, "9", -18, 12),
    (34.4, 11.8, "10", 18, -10),
]

# ---------------------------------------------------------------- scenes
def scene_tile(img, kind, x, y, w, h, fg, accent):
    tile = Image.new("RGBA", (160, 92), (0, 0, 0, 0))
    draw = ImageDraw.Draw(tile)
    cx = 80
    cy = 46
    if kind == "chart":
        draw.line([(14, 76), (146, 76)], fill=fg, width=2)
        draw.line([(14, 76), (14, 14)], fill=fg, width=2)
        draw.line([(20, 30), (46, 52), (70, 66), (96, 44), (122, 30), (146, 20)], fill=accent, width=4)
        for px, py in [(46, 52), (70, 66), (96, 44)]:
            draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=fg)
        draw.polygon([(122, 30), (146, 20), (146, 76), (122, 76)], fill=accent)
    if kind == "rocket":
        draw.polygon([(cx, 8), (cx + 12, 32), (cx + 12, 58), (cx, 68), (cx - 12, 58), (cx - 12, 32)], fill=fg)
        draw.ellipse([cx - 5, 24, cx + 5, 34], fill=accent)
        draw.polygon([(cx - 12, 50), (cx - 24, 68), (cx - 12, 60)], fill=accent)
        draw.polygon([(cx + 12, 50), (cx + 24, 68), (cx + 12, 60)], fill=accent)
        draw.polygon([(cx - 5, 68), (cx + 5, 68), (cx + 10, 84), (cx - 10, 84)], fill=accent)
        for sx, sy in [(28, 16), (132, 22), (140, 62), (22, 66)]:
            draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=fg)
        draw.line([(cx - 34, 84), (cx + 34, 84)], fill=fg, width=3)
    if kind == "ship":
        draw.polygon([(16, 50), (144, 50), (132, 68), (28, 68)], fill=fg)
        draw.rectangle([cx - 6, 22, cx + 6, 50], fill=fg)
        draw.polygon([(cx + 6, 22), (cx + 32, 36), (cx + 6, 38)], fill=accent)
        draw.rectangle([cx - 26, 40, cx - 8, 50], fill=accent)
        draw.ellipse([118, 14, 138, 34], fill=accent)
        draw.line([(116, 28), (126, 22)], fill=accent, width=2)
        for wx in [10, 60, 110]:
            draw.arc([wx, 72, wx + 34, 84], 180, 360, fill=fg, width=2)
    if kind == "tower":
        draw.polygon([(cx - 16, 78), (cx - 7, 10), (cx + 7, 10), (cx + 16, 78)], fill=fg)
        draw.rectangle([cx - 26, 74, cx + 26, 82], fill=fg)
        for k in range(4):
            wy = 22 + k * 13
            draw.rectangle([cx - 4, wy, cx + 4, wy + 6], fill=accent)
        draw.ellipse([cx + 20, 6, cx + 38, 24], fill=accent)
        draw.line([(cx + 18, 12), (cx + 28, 18)], fill=accent, width=2)
        draw.line([(cx - 34, 84), (cx + 34, 84)], fill=fg, width=2)
    if kind == "tanker":
        draw.polygon([(12, 48), (148, 48), (136, 70), (24, 70)], fill=fg)
        draw.rectangle([cx + 10, 26, cx + 32, 48], fill=fg)
        draw.rectangle([cx - 32, 34, cx - 10, 48], fill=accent)
        for mx, my in [(24, 22), (136, 20)]:
            draw.ellipse([mx - 5, my - 5, mx + 5, my + 5], outline=fg, width=2)
            draw.line([(mx - 9, my), (mx + 9, my)], fill=fg, width=1)
            draw.line([(mx, my - 9), (mx, my + 9)], fill=fg, width=1)
        draw.line([(10, 78), (150, 78)], fill=fg, width=2)
    if kind == "flame":
        draw.rectangle([30, 52, 96, 74], fill=fg)
        draw.ellipse([104, 60, 126, 82], fill=fg)
        draw.ellipse([38, 60, 58, 82], fill=fg)
        draw.polygon([(cx - 4, 52), (cx + 22, 20), (cx + 34, 44), (cx + 12, 52)], fill=accent)
        draw.polygon([(cx - 18, 52), (cx - 2, 30), (cx + 10, 50)], fill=fg)
        draw.line([(20, 84), (140, 84)], fill=fg, width=2)
    if kind == "drone":
        draw.ellipse([cx - 22, 34, cx + 22, 58], fill=fg)
        draw.ellipse([cx - 8, 40, cx + 8, 52], fill=accent)
        draw.line([(cx - 22, 46), (cx - 44, 30)], fill=fg, width=3)
        draw.line([(cx + 22, 46), (cx + 44, 30)], fill=fg, width=3)
        draw.line([(cx - 54, 28), (cx - 34, 28)], fill=fg, width=3)
        draw.line([(cx + 34, 28), (cx + 54, 28)], fill=fg, width=3)
        draw.line([(cx - 8, 58), (cx - 12, 72)], fill=fg, width=3)
        draw.line([(cx + 8, 58), (cx + 12, 72)], fill=fg, width=3)
        draw.line([(16, 78), (144, 78)], fill=fg, width=2)
    if kind == "court":
        draw.rectangle([16, 16, 144, 26], fill=fg)
        draw.polygon([(16, 16), (cx, 4), (144, 16)], fill=fg)
        for k in range(4):
            px = 28 + k * 28
            draw.rectangle([px, 28, px + 10, 66], fill=fg)
        draw.rectangle([16, 66, 144, 76], fill=fg)
        draw.ellipse([cx - 6, 34, cx + 6, 46], fill=accent)
    if kind == "plane":
        draw.polygon([(12, 46), (cx + 12, 36), (148, 42), (cx + 6, 50), (cx - 2, 62), (cx - 10, 50)], fill=fg)
        draw.polygon([(cx - 2, 34), (cx + 10, 16), (cx + 14, 36)], fill=fg)
        draw.line([(10, 76), (150, 76)], fill=fg, width=2)
    if kind == "medal":
        draw.ellipse([cx - 24, 30, cx + 24, 78], fill=fg)
        draw.ellipse([cx - 15, 39, cx + 15, 69], fill=accent)
        draw.polygon([(cx - 16, 32), (cx - 6, 8), (cx + 6, 8), (cx + 16, 32)], fill=RED)
        draw.text((cx - 4, 46), "1", font=sans_bold(14), fill=WHITE)
    if kind == "shield":
        draw.polygon([(cx, 10), (cx + 26, 22), (cx + 26, 50), (cx, 78), (cx - 26, 50), (cx - 26, 22)], fill=fg)
        draw.ellipse([cx - 9, 30, cx + 9, 48], outline=accent, width=3)
        draw.line([(cx, 48), (cx, 60)], fill=accent, width=3)
    if kind == "chip":
        draw.rounded_rectangle([cx - 26, 20, cx + 26, 72], radius=5, fill=fg)
        draw.rectangle([cx - 13, 33, cx + 13, 59], fill=accent)
        for k in range(3):
            px = cx - 18 + k * 18
            draw.line([(px, 10), (px, 20)], fill=fg, width=3)
            draw.line([(px, 72), (px, 82)], fill=fg, width=3)
            py = 30 + k * 16
            draw.line([(cx - 36, py), (cx - 26, py)], fill=fg, width=3)
            draw.line([(cx + 26, py), (cx + 36, py)], fill=fg, width=3)
    if kind == "heli":
        draw.ellipse([cx - 24, 34, cx + 24, 58], fill=fg)
        draw.rectangle([cx + 20, 40, cx + 42, 48], fill=fg)
        draw.line([(cx - 36, 28), (cx + 36, 28)], fill=fg, width=3)
        draw.line([(cx, 28), (cx, 34)], fill=fg, width=3)
        draw.line([(cx - 10, 58), (cx - 14, 72)], fill=fg, width=3)
        draw.line([(cx + 10, 58), (cx + 14, 72)], fill=fg, width=3)
        draw.ellipse([cx - 14, 40, cx - 2, 52], fill=accent)
    if kind == "key":
        draw.ellipse([cx - 30, 24, cx + 2, 56], outline=fg, width=5)
        draw.line([(cx - 2, 40), (cx + 36, 40)], fill=fg, width=5)
        draw.line([(cx + 22, 40), (cx + 22, 54)], fill=fg, width=4)
        draw.line([(cx + 34, 40), (cx + 34, 50)], fill=fg, width=4)
        draw.ellipse([cx + 28, 62, cx + 44, 78], fill=accent)
    if kind == "ballot":
        draw.rectangle([cx - 26, 38, cx + 26, 78], fill=fg)
        draw.rectangle([cx - 14, 22, cx + 14, 38], fill=fg)
        draw.line([(cx - 16, 54), (cx - 5, 66), (cx + 18, 44)], fill=accent, width=4)
    tile = tile.resize((w, h), Image.LANCZOS)
    img.paste(tile, (x, y), tile)


# ---------------------------------------------------------------- world map
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 71), (-105, 68), (-95, 80), (-80, 80), (-70, 68), (-60, 55), (-55, 47), (-65, 44), (-75, 35), (-81, 25), (-87, 21), (-95, 16), (-105, 20), (-115, 28), (-122, 37), (-124, 48), (-135, 58), (-155, 58)],
    [(-58, 64), (-42, 60), (-32, 68), (-22, 70), (-30, 76), (-50, 77), (-60, 72)],
    [(-79, 9), (-70, 12), (-60, 10), (-50, 5), (-42, 0), (-35, -8), (-39, -16), (-43, -24), (-50, -30), (-58, -36), (-65, -42), (-68, -52), (-73, -50), (-74, -38), (-72, -25), (-77, -12), (-81, -4), (-80, 2)],
    [(-17, 15), (-15, 22), (-10, 29), (-5, 35), (0, 36), (10, 37), (20, 32), (30, 31), (34, 28), (39, 21), (44, 12), (51, 11), (47, 2), (41, -6), (39, -14), (35, -22), (30, -29), (25, -34), (18, -33), (15, -26), (12, -17), (9, -2), (9, 4), (-8, 5), (-14, 9)],
    [(-10, 36), (-9, 43), (-3, 48), (0, 50), (4, 53), (8, 57), (12, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 64), (26, 70), (20, 70), (14, 67), (8, 62), (5, 58), (0, 51), (-5, 48), (-8, 43)],
    [(30, 62), (40, 68), (55, 69), (70, 72), (85, 74), (100, 76), (115, 75), (130, 72), (145, 72), (160, 69), (178, 65), (170, 60), (160, 55), (150, 50), (142, 46), (138, 37), (130, 34), (126, 38), (122, 30), (118, 24), (110, 20), (106, 10), (101, 8), (97, 14), (92, 20), (88, 22), (83, 17), (79, 12), (76, 9), (73, 19), (68, 23), (62, 25), (56, 26), (50, 29), (44, 30), (38, 36), (33, 38), (29, 42), (28, 46), (30, 56), (30, 62)],
    [(113, -22), (114, -30), (117, -34), (122, -33), (128, -32), (134, -33), (138, -35), (142, -38), (146, -39), (150, -37), (153, -27), (150, -22), (146, -19), (142, -11), (136, -12), (131, -11), (126, -14), (121, -18), (116, -21)],
]


def lonlat_to_xy(lon, lat, x0, y0, w, h):
    px = x0 + (lon + 180.0) / 360.0 * w
    py = y0 + (90.0 - lat) / 180.0 * h
    return (px, py)


def world_chart(draw, x0, y0, w, h):
    round_box(draw, [x0, y0, x0 + w, y0 + h], 6, SEA, None, 1)
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat, x0, y0, w, h) for lon, lat in poly]
        draw.polygon(pts, fill=LAND)
        draw.line(pts + [pts[0]], fill=LANDLINE, width=1)
    for lon, lat, num, dx, dy in PINS:
        px, py = lonlat_to_xy(lon, lat, x0, y0, w, h)
        qx, qy = px + dx, py + dy
        draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
        draw.line([(px, py), (qx, qy)], fill=RED, width=1)
        draw.ellipse([qx - 9, qy - 9, qx + 9, qy + 9], fill=RED, outline=WHITE, width=2)
        label = num
        tw = draw.textlength(label, font=sans_bold(10))
        draw.text((qx - tw / 2, qy - 6), label, font=sans_bold(10), fill=WHITE)


# ---------------------------------------------------------------- tallies
def count_tallies():
    regions = {}
    fields = {}
    for item in HEROES + CARDS:
        regions[item["region"]] = regions.get(item["region"], 0) + 1
        fields[item["field"]] = fields.get(item["field"], 0) + 1
    for _label, region, field, _text in BRIEFS:
        regions[region] = regions.get(region, 0) + 1
        fields[field] = fields.get(field, 0) + 1
    region_order = sorted(regions.items(), key=lambda kv: (-kv[1], kv[0]))
    field_order = sorted(fields.items(), key=lambda kv: (-kv[1], kv[0]))
    return region_order, field_order


def tally_bars(draw, x, y, w, heading, pairs, bar_color):
    draw.text((x, y), heading, font=sans_bold(12), fill=RED)
    pen_y = y + 20
    top = max(count for _name, count in pairs)
    for name, count in pairs:
        draw.text((x, pen_y), name, font=sans_plain(12), fill=INK)
        bar_x = x + 96
        bar_w = int((w - 96 - 28) * count / top)
        draw.rectangle([bar_x, pen_y + 2, bar_x + bar_w, pen_y + 12], fill=bar_color)
        draw.text((bar_x + bar_w + 6, pen_y), str(count), font=sans_bold(12), fill=INK)
        pen_y += 20
    return pen_y


# ---------------------------------------------------------------- layout
def paint():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    total_stories = len(HEROES) + len(CARDS) + len(BRIEFS)

    # masthead
    draw.rectangle([0, 0, W, 5], fill=RED)
    draw.text((28, 20), "THE WORLD IN ONE DAY", font=serif_bold(38), fill=INK)
    draw.text((28, 78), "ONE DAY  ·  ONE IMAGE  ·  THE NEWS THAT MATTERED", font=sans_bold(12), fill=SLATE)
    date_w = draw.textlength("25 NOVEMBER 2026", font=serif_bold(26))
    draw.text((W - 28 - date_w, 20), "25 NOVEMBER 2026", font=serif_bold(26), fill=RED)
    day_w = draw.textlength("WEDNESDAY", font=sans_bold(15))
    draw.text((W - 28 - day_w, 56), "WEDNESDAY", font=sans_bold(15), fill=INK)
    count_line = str(total_stories) + " STORIES · 9 AFRICA · 8 AMERICAS"
    count_w = draw.textlength(count_line, font=sans_plain(11))
    draw.text((W - 28 - count_w, 78), count_line, font=sans_plain(11), fill=SLATE)
    draw.line([(28, 104), (W - 28, 104)], fill=RULE, width=2)
    draw.line([(28, 108), (W - 28, 108)], fill=RULE, width=1)

    # hero row: scene art on the right of the band, labels on solid accent at left
    hero_y = 114
    hero_h = 176
    hero_w = 317
    hero_gap = 8
    for idx, hero in enumerate(HEROES):
        hx = 28 + idx * (hero_w + hero_gap)
        round_box(draw, [hx, hero_y, hx + hero_w, hero_y + hero_h], 6, PANEL, RULE, 1)
        scene_h = 92
        draw.rounded_rectangle([hx + 1, hero_y + 1, hx + hero_w - 1, hero_y + scene_h], radius=6, fill=hero["accent"])
        draw.rectangle([hx + 1, hero_y + scene_h - 12, hx + hero_w - 1, hero_y + scene_h], fill=hero["accent"])
        scene_tile(img, hero["scene"], hx + hero_w - 178, hero_y + 1, 176, scene_h, WHITE, (255, 214, 130))
        draw.text((hx + 12, hero_y + 14), "HERO " + str(idx + 1), font=sans_bold(11), fill=WHITE)
        paint_lines(draw, hero["tag"], sans_bold(11), hx + 12, hero_y + 32, 124, WHITE, 13, 2)
        draw.text((hx + 12, hero_y + 66), "PIN " + str(hero["pin"]), font=sans_plain(10), fill=PALE)
        text_y = hero_y + scene_h + 8
        paint_lines(draw, hero["title"], serif_bold(18), hx + 12, text_y, hero_w - 24, INK, 21, 2)
        paint_lines(draw, hero["deck"], sans_plain(12), hx + 12, text_y + 44, hero_w - 24, SOFT, 14, 2)

    # map band + tallies
    band_y = 298
    band_h = 132
    map_x, map_w = 28, 540
    world_chart(draw, map_x, band_y, map_w, band_h - 16)
    draw.text((map_x, band_y + band_h - 12),
              "PINNED: 1 GULF OF FINLAND  2 RIYADH  3 HORMUZ  5 PARIS  6 WASHINGTON  7 JIUQUAN  8 ESKISEHIR  9 CAIRO  10 BLUE NILE",
              font=sans_plain(10), fill=SLATE)
    region_order, field_order = count_tallies()
    tally_bars(draw, 592, band_y, 190, "BY REGION", region_order[:5], NAVY)
    tally_bars(draw, 802, band_y, 190, "BY SUBJECT", field_order[:5], TEAL)

    # cards grid: scene art at the left of the band, tag text clear of it
    grid_y = 438
    card_w = 236
    card_h = 100
    gap = 8
    for idx, card in enumerate(CARDS):
        row = idx // 4
        col = idx % 4
        cx = 28 + col * (card_w + gap)
        cy = grid_y + row * (card_h + gap)
        round_box(draw, [cx, cy, cx + card_w, cy + card_h], 5, PANEL, CARDLINE, 1)
        pic_h = 42
        draw.rounded_rectangle([cx + 1, cy + 1, cx + card_w - 1, cy + pic_h], radius=5, fill=card["accent"])
        draw.rectangle([cx + 1, cy + pic_h - 10, cx + card_w - 1, cy + pic_h], fill=card["accent"])
        scene_tile(img, card["scene"], cx + 1, cy + 1, 62, pic_h, WHITE, (255, 214, 130))
        text_x = cx + 70
        draw.text((text_x, cy + 7), card["tag"], font=sans_bold(11), fill=WHITE)
        pin_note = ""
        if card["pin"]:
            pin_note = " · PIN " + str(card["pin"])
        draw.text((text_x, cy + 24), card["region"].upper() + " · " + card["field"].upper() + pin_note,
                  font=sans_plain(9), fill=PALE)
        text_y = cy + pic_h + 6
        paint_lines(draw, card["title"], sans_bold(13), cx + 8, text_y, card_w - 16, INK, 14, 2)
        paint_lines(draw, card["deck"], sans_plain(11), cx + 8, text_y + 28, card_w - 16, SOFT, 12, 2)

    # day in numbers
    num_y = 762
    num_h = 56
    round_box(draw, [28, num_y, W - 28, num_y + num_h], 6, NAVY, None, 1)
    draw.text((44, num_y + 8), "THE DAY", font=sans_bold(11), fill=WHITE)
    draw.text((44, num_y + 24), "IN NUMBERS", font=sans_bold(11), fill=WHITE)
    seg_w = (W - 28 - 170) // 6
    for idx, (big, label) in enumerate(FIGURES):
        sx = 28 + 170 + idx * seg_w
        if idx:
            draw.line([(sx - 6, num_y + 8), (sx - 6, num_y + num_h - 8)], fill=(120, 140, 170), width=1)
        draw.text((sx, num_y + 5), big, font=sans_bold(20), fill=GOLD)
        paint_lines(draw, label, sans_plain(9), sx, num_y + 28, seg_w - 12, (225, 230, 238), 11, 2)

    # briefs
    brief_y = 824
    draw.text((28, brief_y), "THE REST OF THE DAY", font=sans_bold(13), fill=RED)
    draw.line([(28, brief_y + 20), (W - 28, brief_y + 20)], fill=RULE, width=1)
    col_w = 316
    for idx, (label, _region, _field, text) in enumerate(BRIEFS):
        col = idx // 8
        row = idx % 8
        bx = 28 + col * (col_w + 8)
        by = brief_y + 26 + row * 18
        draw.text((bx, by), str(idx + 1).rjust(2) + ".", font=mono_bold(11), fill=RED)
        draw.text((bx + 24, by), label + " — ", font=sans_bold(11), fill=INK)
        label_w = draw.textlength(label + " — ", font=sans_bold(11))
        fitted = trim_tail(draw, text, sans_plain(11), col_w - 24 - label_w)
        draw.text((bx + 24 + label_w, by), fitted, font=sans_plain(11), fill=SOFT)

    # footer
    draw.line([(28, 1000), (W - 28, 1000)], fill=RULE, width=1)
    draw.text((28, 1006), "DATE CHECK: ALL 39 STORIES DATED WEDNESDAY 25 NOVEMBER 2026 (UTC)",
              font=sans_bold(10), fill=SLATE)
    tail = "SOURCES: THE HEAR · REUTERS · AP · 25 NOV 2026"
    draw.text((W - 28 - draw.textlength(tail, font=sans_plain(10)), 1006),
              tail, font=sans_plain(10), fill=SLATE)

    img.save(OUT, format="PNG", optimize=True)
    size = os.path.getsize(OUT)
    print("wrote", OUT, size, "bytes", img.size)
    return size


if __name__ == "__main__":
    paint()
