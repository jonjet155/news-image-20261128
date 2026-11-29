#!/usr/bin/env python3
"""Draw the news-image-20261128 entry: 'Saturday 28 November 2026'.

Flat 2D vector front page, v7: v6's kevin #1 skeleton (giant hero with seat
bar + map top-right, 4-across panel rows) with the FULL v2 DATE CHECK text
restored at 11pt (4 lines) and a real bottom margin under the HOW SURE strip
(last ink row <= 1018). Footer stack rebalanced to pay for the taller
DATE CHECK box: hero/map band 196->190px, panel rows 140->133px with
38px illustrations, ALSO ON pitch 13->12px and 160->154px.
35 verified stories (13 illustrated panels + 22 ALSO ON), drawn with Pillow
locally. The graded program (main.py) only copies the finished entry.png.

Run: python3 draw.py  -> writes entry.png next to this file.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024

# ---------- palette: warm pastel, mustard / coral / beige ----------
BG = (247, 241, 227)        # warm cream page
INK = (28, 28, 28)
NAVY = (29, 43, 69)         # top strip
RED = (176, 58, 46)         # coral-red accent / ticker
MUSTARD = (217, 164, 65)
TEAL = (46, 125, 107)
PANEL_BG = (255, 253, 247)
PANEL_LINE = (28, 28, 28)
GREY = (110, 105, 95)
LIGHT_LINE = (205, 196, 175)
BEIGE_BAND = (239, 230, 208)
MAP_SEA = (220, 235, 245)
MAP_LAND = (222, 207, 174)
MAP_LAND2 = (210, 196, 158)
PIN_RED = (192, 57, 43)

TAG_FILL = {
    "CONFIRMED": (46, 125, 50),
    "OFFICIALS": (183, 121, 31),
    "SAID": (176, 58, 46),
    "REPORTED": (46, 111, 176),
}

REGION_FILL = {
    "N. AMERICA": (46, 111, 176),
    "LATIN AMERICA": (123, 162, 63),
    "EUROPE": (176, 58, 46),
    "MIDDLE EAST": (192, 122, 26),
    "AFRICA": (125, 90, 58),
    "S. & C. ASIA": (194, 24, 122),
    "EAST ASIA": (217, 79, 48),
    "SE ASIA": (46, 125, 107),
    "OCEANIA": (58, 125, 158),
    "SPACE": (74, 74, 110),
}

# ---------- fonts ----------
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_O = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


WARNINGS = []


def warn(msg):
    WARNINGS.append(msg)
    print("WARN:", msg, file=sys.stderr)


def wrap(text, fnt, max_w):
    """Greedy word wrap; never truncates, never adds '...'."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_w(text, fnt):
    return fnt.getlength(text)


def draw_lines(d, x, y, lines, fnt, fill, lh):
    for i, line in enumerate(lines):
        d.text((x, y + i * lh), line, font=fnt, fill=fill)
    return y + len(lines) * lh


def rrect(d, box, radius, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


# ---------- world map: simplified equirectangular polygons (lon, lat) ----------
NORTH_AMERICA = [
    (-168, 66), (-158, 58), (-152, 60), (-140, 60), (-135, 58), (-130, 54),
    (-125, 49), (-124, 42), (-120, 34), (-117, 32), (-114, 29), (-110, 24),
    (-105, 20), (-100, 18), (-96, 16), (-92, 15), (-88, 14), (-84, 13),
    (-80, 9), (-79, 9), (-83, 10), (-87, 13), (-90, 14), (-92, 15),
    (-95, 19), (-97, 22), (-97, 26), (-93, 30), (-89, 30), (-84, 30),
    (-81, 26), (-80, 32), (-76, 35), (-74, 39), (-70, 42), (-68, 45),
    (-65, 44), (-60, 47), (-55, 52), (-60, 55), (-65, 58), (-68, 58),
    (-72, 62), (-78, 62), (-82, 66), (-85, 66), (-90, 69), (-95, 69),
    (-100, 68), (-110, 68), (-120, 69), (-130, 70), (-140, 70), (-150, 70),
    (-158, 71), (-165, 68),
]
GREENLAND = [
    (-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68), (-22, 70),
    (-20, 74), (-25, 76), (-35, 77), (-45, 76), (-55, 74), (-60, 70),
]
SOUTH_AMERICA = [
    (-79, 9), (-77, 7), (-75, 5), (-77, 2), (-80, -3), (-81, -6),
    (-80, -10), (-77, -15), (-75, -18), (-72, -20), (-70, -23), (-70, -30),
    (-68, -35), (-65, -40), (-65, -45), (-66, -50), (-68, -52), (-66, -55),
    (-64, -55), (-62, -50), (-59, -45), (-59, -40), (-59, -35), (-56, -30),
    (-50, -28), (-48, -25), (-41, -23), (-39, -17), (-35, -9), (-35, -6),
    (-38, -3), (-42, -2), (-45, 0), (-50, 0), (-52, 4), (-55, 6),
    (-58, 7), (-62, 9), (-65, 10), (-70, 11), (-75, 10),
]
EUROPE = [
    (-10, 36), (-9, 38), (-8, 37), (-6, 36), (-2, 37), (0, 39), (2, 41),
    (3, 42), (6, 43), (8, 44), (10, 44), (12, 45), (14, 45), (16, 44),
    (18, 42), (19, 42), (21, 40), (23, 40), (24, 38), (26, 38), (27, 40),
    (28, 41), (28, 43), (28, 45),
    # eastern bulge: Ukraine, Belarus, western Russia to the Urals.
    # Shares its edge with ASIA so no sea gap opens between them.
    (30, 47), (33, 49), (36, 51), (39, 53), (42, 55), (45, 57), (48, 59),
    (50, 61), (52, 63), (55, 65), (58, 67), (60, 69),
    (25, 64), (22, 65), (20, 66), (18, 68), (16, 69), (14, 70), (12, 69),
    (10, 67), (8, 64), (6, 62), (5, 60), (5, 58), (-2, 57), (-4, 55),
    (-6, 53), (-8, 51), (-10, 50), (-10, 47), (-10, 43), (-10, 40),
]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51), (-2, 50)]
IRELAND = [(-10, 52), (-8, 52), (-6, 52), (-6, 54), (-8, 55), (-10, 54)]
AFRICA = [
    (-17, 15), (-16, 20), (-14, 25), (-11, 30), (-9, 32), (-6, 34), (-1, 35),
    (3, 37), (10, 37), (11, 34), (15, 32), (20, 32), (25, 31), (30, 31),
    (32, 31), (34, 28), (35, 24), (36, 20), (37, 18), (38, 15), (40, 12),
    (43, 11), (46, 11), (48, 11), (51, 11), (51, 10), (48, 6), (46, 2),
    (44, -2), (42, -5), (40, -8), (40, -12), (38, -16), (36, -20), (35, -23),
    (33, -26), (31, -29), (28, -32), (25, -34), (20, -35), (18, -33),
    (16, -30), (15, -27), (14, -22), (13, -18), (12, -14), (13, -10),
    (12, -6), (9, -1), (9, 4), (6, 4), (2, 6), (-2, 5), (-6, 4), (-8, 5),
    (-12, 8), (-15, 10), (-17, 12),
]
MADAGASCAR = [
    (44, -16), (47, -15), (50, -16), (50, -20), (48, -23), (45, -25),
    (43, -22), (43, -18),
]
ASIA = [
    # southern coast, eastward: Turkey, Levant, Red Sea, Arabia, Pakistan,
    # India, SE Asia, China, Korea, Siberia east, Bering
    (28, 41), (30, 39), (32, 37), (34, 36), (36, 36), (35, 34), (34, 31),
    (34, 29.5), (36, 28), (38, 24), (39, 20), (41, 15), (43, 12.5),
    (45, 13), (48, 14), (52, 15), (55, 17), (58, 20), (59, 22), (57, 25),
    (56, 26), (58, 25), (61, 25), (64, 25), (66, 25), (68, 23), (70, 21),
    (72, 19), (74, 15), (76, 10), (77, 8), (80, 10), (80, 15), (82, 17),
    (85, 20), (88, 22), (91, 22), (92, 20), (93, 17), (94, 15), (95, 12),
    (97, 10), (98, 8), (99, 6), (100, 5), (101, 3), (103, 1.5), (104, 2),
    (104, 5), (103, 7), (105, 9), (107, 11), (109, 13), (109, 16),
    (106, 20), (105, 21), (108, 21), (110, 20), (112, 22), (114, 22),
    (116, 23), (118, 25), (120, 27), (121, 28), (122, 30), (120, 32),
    (122, 34), (120, 36), (122, 38), (124, 40), (126, 40), (128, 38),
    (126, 35), (127, 35), (129, 35), (130, 37), (132, 38), (135, 40),
    (138, 42), (140, 44), (142, 46), (143, 48), (145, 50), (142, 52),
    (141, 53), (140, 55), (142, 57), (145, 59), (150, 60), (155, 59),
    (158, 55), (160, 52), (162, 56), (164, 60), (166, 62), (170, 64),
    (178, 65),
    # arctic coast, westward
    (170, 68), (160, 70), (150, 71), (140, 72), (130, 72), (120, 73),
    (110, 74), (100, 76), (90, 75), (80, 73), (70, 72), (60, 69),
    # Urals and Black Sea, southward: shared edge with EUROPE
    (58, 67), (55, 65), (52, 63), (50, 61), (48, 59), (45, 57), (42, 55),
    (39, 53), (36, 51), (33, 49), (30, 47), (28, 45), (28, 43),
]
TAIWAN = [
    (120.5, 22.5), (121, 23.5), (121.5, 25), (121, 25.5), (120.5, 24),
    (120.3, 23),
]
FALKLANDS = [(-62.0, -50.5), (-57.2, -50.5), (-56.4, -52.2), (-58.8, -53.0), (-62.0, -52.2)]
AUSTRALIA = [
    (113, -22), (114, -28), (114, -32), (115, -34), (118, -35), (122, -34),
    (125, -33), (129, -32), (132, -32), (135, -35), (137, -35), (140, -38),
    (142, -39), (145, -38), (147, -39), (150, -37), (151, -35), (153, -32),
    (153, -27), (152, -24), (150, -22), (148, -20), (146, -19), (144, -15),
    (142, -11), (141, -13), (139, -15), (137, -12), (136, -12), (135, -15),
    (133, -12), (132, -11), (130, -13), (128, -14), (126, -14), (124, -16),
    (122, -17), (120, -19), (118, -20), (116, -21), (114, -22),
]
NEW_ZEALAND = [
    (167, -45), (170, -43), (173, -41), (175, -38), (177, -38), (175, -40),
    (172, -42), (169, -44),
]
JAPAN = [
    (130, 31), (132, 33), (134, 34), (136, 35), (138, 35), (140, 37),
    (141, 40), (141, 43), (140, 44), (138, 40), (136, 37), (134, 35),
    (132, 34), (130, 33),
]
CONTINENTS = [
    NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, EUROPE, UK, IRELAND,
    AFRICA, MADAGASCAR, ASIA, TAIWAN, FALKLANDS, AUSTRALIA, NEW_ZEALAND,
    JAPAN,
]

# pin (lon, lat) per panel number; 13 is in orbit (no map pin)
PINS = {
    1: (121.3, 24.8),    # Taipei
    2: (70.5, 36.0),     # Kunar, Afghanistan
    3: (31.9, 51.0),     # Nizhyn, Ukraine
    4: (56.2, 27.2),     # Strait of Hormuz
    5: (144.5, -37.2),   # Melbourne, Victoria
    6: (-59.3, -51.7),   # Falkland Islands (polygon centroid)
    7: (97.0, 19.8),     # Moe Bye, Myanmar
    8: (35.3, 32.0),     # Israel
    9: (-74.0, 40.7),    # New York
    10: (-98.0, 39.0),   # central USA
    11: (20.3, 41.5),    # Tirana
    12: (-58.5, -34.8),  # Montevideo (on the coast, was -57.5 in the sea)
}

# map legend, kevin-style: short place names under the map, 2 columns
MAP_LEGEND = [
    (1, "Taipei"), (2, "Kunar"), (3, "Nizhyn"), (4, "Hormuz"),
    (5, "Melbourne"), (6, "Falklands"), (7, "Moe Bye"),
    (8, "Israel"), (9, "New York"), (10, "USA"), (11, "Tirana"),
    (12, "Montevideo"), (13, "orbit"),
]


# ---------- stories (coordinator-verified; do not add, drop or re-date) ----------
PANELS = [
    dict(n=1, cat="EAST ASIA \u2022 ELECTION", tag="CONFIRMED",
         sources="AP, CNA tally",
         head="KMT holds Taipei as Taiwan votes",
         deck="Chiang re-elected; nuclear referendum passes.",
         chip="53.7% IN TAIPEI",
         seats=(11, 1, 10),
         why="KMT keeps Taipei and 11 of 22 seats."),
    dict(n=2, cat="S. & C. ASIA \u2022 DISASTER", tag="OFFICIALS",
         sources="AP, Reuters",
         head="Afghan school blast kills 10, officials say",
         deck="Interior Ministry count: 110 hurt, most of them children. "
              "Reuters earlier reported 7 dead.",
         chip="10 DEAD, 110 HURT",
         why="Cause not established."),
    dict(n=3, cat="EUROPE \u2022 WAR", tag="SAID",
         sources="Reuters, AP",
         head="Russia claims 1,246 drones downed",
         deck="Overnight into Saturday, Moscow says. Ukraine: 10 killed Saturday, "
              "seven in Nizhyn.",
         chip="1,246 DRONES CLAIMED",
         why="Ukraine: 10 killed by Russian drones."),
    dict(n=4, cat="MIDDLE EAST \u2022 WAR", tag="SAID",
         sources="Al Jazeera, CBS",
         head="Iran war: Hormuz stays shut as drone downed",
         deck="Army says it downed a recon drone; Houthi missile attacks intercepted.",
         chip="STRAIT STAYS SHUT",
         why="Strait shut until Iran's terms met."),
    dict(n=5, cat="OCEANIA \u2022 ELECTION", tag="CONFIRMED",
         sources="AAP, Xinhua",
         head="Victoria votes Labor out after 12 years",
         deck="Liberals win a majority; Premier Carroll loses his own seat.",
         chip="12 YEARS",
         why="Labor loses power after 12 years."),
    dict(n=6, cat="LATIN AMERICA \u2022 LAW", tag="CONFIRMED",
         sources="Reuters, ITLOS",
         head="Tribunal rejects Argentina on Falklands oil",
         deck="Judges vote 18-3 not to halt UK drilling at Sea Lion.",
         chip="18-3 RULING",
         why="Sea Lion drilling can go ahead."),
    dict(n=7, cat="SE ASIA \u2022 WAR", tag="REPORTED",
         sources="AFP, BBC",
         head="Myanmar air strike hits a wedding",
         deck="Witnesses: about 20 dead at Moe Bye. Toll disputed; more strikes that day.",
         chip="WEDDING HIT",
         why="Toll disputed; more strikes that day."),
    dict(n=8, cat="MIDDLE EAST \u2022 POLITICS", tag="SAID",
         sources="Reuters, CNN",
         head="Netanyahu offers rival Eisenkot first turn",
         deck="Made on X; Eisenkot has not accepted. Talks continue Sunday.",
         chip="UNITY OFFER",
         why="Eisenkot has not accepted yet."),
    dict(n=9, cat="N. AMERICA \u2022 CULTURE", tag="CONFIRMED",
         sources="AP",
         head="Macy's 100th parade marches, two days late",
         deck="New York: first postponement ever (AP). Storm-delayed from Thursday.",
         chip="100TH PARADE",
         why="First postponement in 100 years."),
    dict(n=10, cat="N. AMERICA \u2022 BUSINESS", tag="CONFIRMED",
         sources="Reuters",
         head="Black Friday online spend hits record $13.1bn",
         deck="Adobe counts Saturday's online takings up 11.1%, beating its $12.9bn forecast.",
         chip="$13.1BN RECORD",
         why="Beats Adobe's $12.9bn forecast."),
    dict(n=11, cat="EUROPE \u2022 PROTEST", tag="CONFIRMED",
         sources="Reuters, Al Jazeera",
         head="Albania protests turn violent",
         deck="Tirana, Independence Day: protesters hurl firecrackers at police; an officer "
              "set ablaze.",
         chip="TIRANA",
         why="Protests turn violent in Tirana."),
    dict(n=12, cat="LATIN AMERICA \u2022 SPORT", tag="CONFIRMED",
         sources="Flashscore, ESPN",
         head="Palmeiras win the Copa Libertadores",
         deck="Sosa scores v Estudiantes, Montevideo; 1-0, fourth title.",
         chip="1-0 \u2022 4TH TITLE",
         why="Palmeiras take a fourth title."),
    dict(n=13, cat="SPACE \u2022 SCIENCE", tag="CONFIRMED",
         sources="Xinhua, China Daily",
         head="Tiangong crews hand over in orbit",
         deck="Shenzhou-23 and Shenzhou-24 crews complete in-orbit handover.",
         chip="CREW HANDOVER",
         why="Two Shenzhou crews complete handover."),
]

ALSO_ON = [
    # (number, line text, veracity) -- line = bold place + headline + (source)
    (14, "South Africa buries Mlambo-Ngcuka (Presidency)", "CONFIRMED"),
    (15, "Funerals for two MSF guards killed Fri (Reuters)", "REPORTED"),
    (16, "Honduras bus plunges into ravine, 9 dead (Reuters)", "CONFIRMED"),
    (17, "Albanese barred from Mexico, leaves Costa Rica (AP)", "CONFIRMED"),
    (18, "LA: magnitude 5.0 quake off Manhattan Beach (USGS)", "CONFIRMED"),
    (19, "College Board hack exposes student data (Reuters)", "CONFIRMED"),
    (20, "Brentford win 4-0 at Manchester United (Reuters)", "CONFIRMED"),
    (21, "Russell takes Qatar GP pole (Guardian)", "CONFIRMED"),
    (22, "Sudan blames neighbours for RSF (Sudan Tribune)", "OFFICIALS"),
    (23, "Congo: Lubanga launches new offensive (Le Monde)", "REPORTED"),
    (24, "Israeli strikes hit south Lebanon towns (Saba)", "REPORTED"),
    (25, "Crete: two migrants die, 41 rescued (Reuters)", "CONFIRMED"),
    (26, "France leads call for Palestinian vote (France24)", "CONFIRMED"),
    (27, "Uganda: Africa's first mRNA Ebola trial, reported Saturday (Le Monde)", "REPORTED"),
    (28, "Tokyo: Malinin wins NHK Trophy skating (Reuters)", "CONFIRMED"),
    (29, "Kamchatka: M6.7 quake, no damage reported (USGS)", "CONFIRMED"),
    (30, "Stenshorne wins F2 sprint in Qatar (Formula1.com)", "CONFIRMED"),
    (31, "Trump calls storm 'Act of God' in golf row (NBC)", "REPORTED"),
    (32, "Indian police water-cannon Meta protest (Reuters)", "CONFIRMED"),
    (33, "Prisoner escapes cuffs with soap (Guardian)", "REPORTED"),
    (34, "Senegal beat Ghana 4-2, beach soccer (CAF)", "CONFIRMED"),
    (35, "Gulf of Aden: gunmen board ship, leave (UKMTO)", "REPORTED"),
]

NUMBERS = [
    ("53.7%", "KMT's vote in Taipei"),
    ("110", "hurt in Kunar blast"),
    ("1,246", "drones: Russia's claim"),
    ("12 yrs", "of Labor rule ends, Victoria"),
    ("18-3", "sea tribunal ruling"),
    ("100th", "Macy's parade, NYC"),
]

REGIONS = [
    ("N. AMERICA", 5), ("LATIN AMERICA", 5), ("EUROPE", 7),
    ("MIDDLE EAST", 7), ("AFRICA", 5), ("S. & C. ASIA", 2),
    ("EAST ASIA", 1), ("SE ASIA", 1), ("OCEANIA", 1), ("SPACE", 1),
]

UTC_ITEMS = [
    ("05:30", "Kunar school blast"),
    ("06:30", "Ship boarded, Aden"),
    ("13:15", "Kamchatka quake"),
    ("16:20", "Taiwan count final"),
    ("18:28", "F2 sprint, Qatar"),
    ("20:00", "Libertadores final"),
]

DATE_CHECK = (
    "Every story here happened or was first reported on Saturday 28 November 2026. "
    "Left out, as other days' news: Peru helicopter crash (Fri 27 Nov) \u2022 Google "
    "datacentre halt (Thu 27 Nov) \u2022 Bisleri water sample (Thu 27 Nov) \u2022 TikTok "
    "ownership push (Wed 26 Nov) \u2022 Cygnus cargo launch (Sun 29 Nov) \u2022 "
    "Timberwolves 133-94 Mavericks (12 Nov). "
    "Verified Saturday, kept in: Black Friday sales \u2022 Uganda trial \u2022 Nizhyn deaths. "
    "Not yet: OPEC+ meets Sun 29 Nov \u2022 Qatar GP race Sun 29 Nov \u2022 "
    "Netanyahu-Eisenkot talks continue Sun 29 Nov. "
    "Markets were closed on Saturday: no closing prices shown."
)


# ---------- illustration helpers ----------
def burst(d, cx, cy, r, color):
    pts = []
    import math
    for i in range(16):
        ang = math.pi * i / 8
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=color)


def person(d, x, y, s, shirt, skin=(232, 190, 150)):
    d.ellipse([x, y, x + s, y + s], fill=skin, outline=INK, width=1)
    d.pieslice([x - s * 0.7, y + s * 0.8, x + s * 1.7, y + s * 2.6],
               180, 360, fill=shirt, outline=INK, width=1)


def skyline(d, x0, y_base, heights, w, color):
    x = x0
    for h in heights:
        d.rectangle([x, y_base - h, x + w, y_base], fill=color, outline=INK, width=1)
        x += w + 3


def draw_illustration(d, n, x0, y0, w, h):
    """Flat 2D scene per panel, inside box (x0, y0, w, h)."""
    x1, y1 = x0 + w, y0 + h
    if n == 1:  # Taiwan vote: skyline + Taipei 101 + red ballot box
        d.rectangle([x0, y0, x1, y1], fill=(214, 232, 240))
        d.rectangle([x0, y0 + h * 0.62, x1, y1], fill=(190, 205, 190))
        skyline(d, x0 + 8, y0 + h * 0.62, [26, 40, 30, 48, 34], 22, (150, 168, 180))
        # Taipei 101, tapered teal tower
        tx = x0 + w - 52
        d.polygon([(tx, y0 + 8), (tx + 30, y0 + 8), (tx + 24, y0 + h * 0.62),
                   (tx + 6, y0 + h * 0.62)], fill=(64, 140, 130), outline=INK)
        d.rectangle([tx + 12, y0 + 2, tx + 18, y0 + 8], fill=MUSTARD, outline=INK)
        for i in range(5):
            yy = y0 + 16 + i * 9
            d.line([tx + 4, yy, tx + 26, yy], fill=(255, 255, 255), width=1)
        # red ballot box with check
        bx, by, bw, bh = x0 + 14, y0 + h - 46, 64, 38
        d.rectangle([bx, by, bx + bw, by + bh], fill=RED, outline=INK, width=2)
        d.rectangle([bx + 8, by - 8, bx + bw - 8, by], fill=(140, 40, 32),
                    outline=INK, width=2)
        d.line([bx + 14, by + 20, bx + 26, by + 30, bx + 50, by + 8],
               fill=(255, 255, 255), width=4)
    elif n == 2:  # Afghan school: mountains, school, ambulance
        d.rectangle([x0, y0, x1, y1], fill=(238, 222, 190))
        d.polygon([(x0, y0 + h * 0.55), (x0 + w * 0.3, y0 + 8),
                   (x0 + w * 0.55, y0 + h * 0.55)], fill=(168, 140, 110),
                  outline=INK)
        d.polygon([(x0 + w * 0.45, y0 + h * 0.55), (x0 + w * 0.75, y0 + 2),
                   (x1, y0 + h * 0.55)], fill=(150, 124, 96), outline=INK)
        d.rectangle([x0, y0 + h * 0.55, x1, y1], fill=(214, 196, 158))
        # school building
        sx, sy, sw, sh = x0 + 16, y0 + h - 58, 120, 50
        d.rectangle([sx, sy, sx + sw, sy + sh], fill=(250, 246, 236),
                    outline=INK, width=2)
        d.polygon([(sx - 6, sy), (sx + sw + 6, sy), (sx + sw - 14, sy - 14),
                   (sx + 14, sy - 14)], fill=(150, 90, 60), outline=INK, width=2)
        for i in range(3):
            d.rectangle([sx + 12 + i * 36, sy + 12, sx + 30 + i * 36, sy + 30],
                        fill=(120, 170, 200), outline=INK, width=1)
        d.rectangle([sx + 52, sy + 32, sx + 68, sy + sh], fill=(120, 90, 60),
                    outline=INK, width=1)
        # ambulance
        ax, ay = x0 + w - 108, y0 + h - 34
        d.rectangle([ax, ay, ax + 92, ay + 24], fill=(255, 255, 255),
                    outline=INK, width=2)
        d.rectangle([ax + 62, ay - 10, ax + 92, ay + 24], fill=(255, 255, 255),
                    outline=INK, width=2)
        d.rectangle([ax + 18, ay + 4, ax + 34, ay + 20], fill=RED)
        d.rectangle([ax + 24, ay - 2, ax + 28, ay + 26], fill=RED)
        d.ellipse([ax + 12, ay + 20, ax + 26, ay + 34], fill=INK)
        d.ellipse([ax + 68, ay + 20, ax + 82, ay + 34], fill=INK)
    elif n == 3:  # drones at night over a city
        d.rectangle([x0, y0, x1, y1], fill=(24, 32, 56))
        for sx, sy in [(20, 10), (60, 22), (110, 8), (160, 18), (210, 10),
                       (260, 20), (300, 12)]:
            d.ellipse([x0 + sx, y0 + sy, x0 + sx + 3, y0 + sy + 3],
                      fill=(255, 255, 220))
        skyline(d, x0 + 6, y1, [30, 44, 26, 50, 36, 28], 44, (12, 16, 30))
        for wx in range(14, w - 10, 16):
            for wy in range(8, 40, 14):
                if (wx * 7 + wy * 3) % 5 < 2:
                    d.rectangle([x0 + wx, y1 - wy, x0 + wx + 4, y1 - wy + 5],
                                fill=(255, 214, 120))
        # drones: small white X shapes with red lights
        for dx, dy in [(70, 26), (170, 16), (250, 30)]:
            d.line([x0 + dx - 8, y0 + dy - 5, x0 + dx + 8, y0 + dy + 5],
                   fill=(255, 255, 255), width=2)
            d.line([x0 + dx - 8, y0 + dy + 5, x0 + dx + 8, y0 + dy - 5],
                   fill=(255, 255, 255), width=2)
            d.ellipse([x0 + dx - 3, y0 + dy - 3, x0 + dx + 3, y0 + dy + 3],
                      fill=RED)
        burst(d, x0 + 120, y0 + 52, 12, (255, 170, 60))
        burst(d, x0 + 230, y0 + 60, 9, (255, 120, 50))
    elif n == 4:  # Hormuz: sea, tanker, drone
        d.rectangle([x0, y0, x1, y1], fill=(168, 205, 228))
        d.ellipse([x0 + w - 46, y0 + 6, x0 + w - 10, y0 + 42], fill=(255, 190, 90),
                  outline=INK, width=1)
        d.rectangle([x0, y0 + h * 0.55, x1, y1], fill=(52, 120, 168))
        for wy in (0.62, 0.74, 0.88):
            d.line([x0 + 6, y0 + h * wy, x1 - 6, y0 + h * wy],
                   fill=(255, 255, 255), width=2)
        # tanker
        tx, ty = x0 + 30, y0 + h * 0.52
        d.polygon([(tx, ty), (tx + 150, ty), (tx + 138, ty + 26),
                   (tx + 12, ty + 26)], fill=(40, 48, 60), outline=INK, width=2)
        for i, c in enumerate([(217, 79, 48), (217, 164, 65), (46, 125, 107)]):
            d.rectangle([tx + 16 + i * 42, ty - 22, tx + 52 + i * 42, ty],
                        fill=c, outline=INK, width=1)
        d.rectangle([tx + 128, ty - 34, tx + 146, ty], fill=(240, 240, 240),
                    outline=INK, width=1)
        # recon drone silhouette
        dx, dy = x0 + w - 78, y0 + 22
        d.ellipse([dx, dy, dx + 34, dy + 8], fill=(30, 30, 30))
        d.line([dx + 2, dy + 4, dx - 12, dy - 2], fill=(30, 30, 30), width=2)
        d.line([dx + 32, dy + 4, dx + 46, dy - 2], fill=(30, 30, 30), width=2)
        d.ellipse([dx + 14, dy + 8, dx + 20, dy + 14], fill=(30, 30, 30))
    elif n == 5:  # Victoria: parliament + ballot box
        d.rectangle([x0, y0, x1, y1], fill=(222, 232, 214))
        d.rectangle([x0, y0 + h * 0.66, x1, y1], fill=(190, 205, 170))
        # parliament: cream block, columns, dome
        px, py, pw = x0 + 52, y0 + 26, 92
        d.rectangle([px, py + 18, px + pw, y0 + h * 0.66], fill=(246, 238, 220),
                    outline=INK, width=2)
        d.pieslice([px + 26, py - 6, px + pw - 26, py + 26], 180, 360,
                   fill=MUSTARD, outline=INK, width=2)
        for i in range(4):
            d.rectangle([px + 10 + i * 22, py + 22, px + 18 + i * 22,
                         y0 + h * 0.66], fill=(230, 220, 200), outline=INK,
                        width=1)
        # red ballot box
        bx, by, bw, bh = x0 + w - 66, y0 + h - 42, 52, 34
        d.rectangle([bx, by, bx + bw, by + bh], fill=RED, outline=INK, width=2)
        d.rectangle([bx + 6, by - 7, bx + bw - 6, by], fill=(140, 40, 32),
                    outline=INK, width=2)
        d.line([bx + 12, by + 18, bx + 22, by + 26, bx + 42, by + 8],
               fill=(255, 255, 255), width=3)
    elif n == 6:  # Falklands tribunal: sea, oil rig, gavel
        d.rectangle([x0, y0, x1, y1], fill=(188, 216, 228))
        d.rectangle([x0, y0 + h * 0.6, x1, y1], fill=(52, 120, 150))
        for wy in (0.68, 0.8, 0.92):
            d.line([x0 + 6, y0 + h * wy, x1 - 6, y0 + h * wy],
                   fill=(255, 255, 255), width=2)
        # oil rig
        rx = x0 + w - 92
        d.rectangle([rx, y0 + h * 0.42, rx + 76, y0 + h * 0.6],
                    fill=(60, 60, 60), outline=INK, width=2)
        d.polygon([(rx + 18, y0 + h * 0.42), (rx + 30, y0 + 12),
                   (rx + 44, y0 + 12), (rx + 52, y0 + h * 0.42)],
                  fill=(60, 60, 60), outline=INK, width=2)
        d.rectangle([rx + 26, y0 + 4, rx + 38, y0 + 14], fill=(60, 60, 60),
                    outline=INK, width=2)
        d.line([rx + 8, y0 + h * 0.6, rx - 6, y1], fill=(60, 60, 60), width=3)
        d.line([rx + 68, y0 + h * 0.6, rx + 82, y1], fill=(60, 60, 60), width=3)
        # gavel, top left
        gx, gy = x0 + 18, y0 + 16
        d.rectangle([gx, gy, gx + 34, gy + 12], fill=(150, 100, 50),
                    outline=INK, width=2)
        d.line([gx + 17, gy + 12, gx + 30, gy + 40], fill=(120, 80, 40), width=4)
        d.rectangle([gx + 2, gy + 42, gx + 46, gy + 48], fill=(150, 100, 50),
                    outline=INK, width=2)
    elif n == 7:  # Myanmar wedding: houses, bunting, plane
        d.rectangle([x0, y0, x1, y1], fill=(238, 226, 196))
        d.polygon([(x0, y0 + h * 0.5), (x0 + w * 0.35, y0 + 10),
                   (x0 + w * 0.6, y0 + h * 0.5)], fill=(168, 150, 110),
                  outline=INK)
        # plane silhouette
        d.polygon([(x0 + w - 70, y0 + 14), (x0 + w - 16, y0 + 18),
                   (x0 + w - 70, y0 + 22)], fill=(80, 80, 80))
        d.polygon([(x0 + w - 48, y0 + 12), (x0 + w - 40, y0 + 4),
                   (x0 + w - 34, y0 + 12)], fill=(80, 80, 80))
        # bunting string
        d.arc([x0 + 6, y0 + 26, x1 - 6, y0 + 62], 0, 180, fill=INK, width=2)
        for i, c in enumerate([(217, 79, 48), (217, 164, 65), (46, 125, 107),
                               (46, 111, 176), (194, 24, 122)]):
            fx = x0 + 22 + i * 30
            fy = y0 + 44 + (4 if i % 2 else 0)
            d.polygon([(fx, fy), (fx + 14, fy), (fx + 7, fy + 12)], fill=c,
                      outline=INK, width=1)
        # houses
        for hx, hw, hc in [(14, 52, (250, 240, 220)), (76, 46, (240, 220, 190)),
                           (132, 50, (250, 240, 220))]:
            d.rectangle([x0 + hx, y0 + h - 40, x0 + hx + hw, y1],
                        fill=hc, outline=INK, width=2)
            d.polygon([(x0 + hx - 4, y0 + h - 40), (x0 + hx + hw + 4, y0 + h - 40),
                       (x0 + hx + hw // 2, y0 + h - 56)], fill=(150, 90, 60),
                      outline=INK, width=2)
    elif n == 8:  # Netanyahu / Eisenkot: two podiums, two figures
        d.rectangle([x0, y0, x1, y1], fill=(222, 228, 238))
        d.rectangle([x0, y0 + h * 0.68, x1, y1], fill=(190, 198, 210))
        # backdrop banner, blue-white
        d.rectangle([x0 + 30, y0 + 8, x1 - 30, y0 + 26], fill=(255, 255, 255),
                    outline=INK, width=1)
        d.line([x0 + 30, y0 + 12, x1 - 30, y0 + 12], fill=(46, 111, 176), width=2)
        d.line([x0 + 30, y0 + 22, x1 - 30, y0 + 22], fill=(46, 111, 176), width=2)
        person(d, x0 + 48, y0 + 34, 16, (29, 43, 69))
        person(d, x0 + w - 64, y0 + 34, 16, (90, 100, 116))
        d.rectangle([x0 + 30, y0 + 62, x0 + 84, y1], fill=(29, 43, 69),
                    outline=INK, width=2)
        d.rectangle([x0 + w - 84, y0 + 62, x0 + w - 30, y1], fill=(120, 130, 146),
                    outline=INK, width=2)
        d.ellipse([x0 + w // 2 - 10, y0 + 44, x0 + w // 2 + 10, y0 + 64],
                  fill=(255, 255, 255), outline=INK, width=2)
        d.line([x0 + w // 2 - 6, y0 + 54, x0 + w // 2 - 1, y0 + 59,
                x0 + w // 2 + 7, y0 + 49], fill=TEAL, width=2)
    elif n == 9:  # Macy's parade: buildings, balloons, confetti
        d.rectangle([x0, y0, x1, y1], fill=(214, 232, 240))
        skyline(d, x0 + 4, y1, [34, 48, 30, 44, 36], 34, (140, 155, 170))
        # big red round balloon with highlight
        d.ellipse([x0 + 48, y0 + 8, x0 + 96, y0 + 52], fill=RED, outline=INK,
                  width=2)
        d.ellipse([x0 + 58, y0 + 14, x0 + 72, y0 + 28],
                  fill=(255, 120, 110))
        d.line([x0 + 72, y0 + 52, x0 + 66, y0 + 68], fill=INK, width=1)
        # yellow round balloon
        d.ellipse([x0 + w - 62, y0 + 14, x0 + w - 18, y0 + 50],
                  fill=MUSTARD, outline=INK, width=2)
        d.line([x0 + w - 40, y0 + 50, x0 + w - 46, y0 + 66], fill=INK, width=1)
        d.line([x0 + 70, y0 + 44, x0 + 64, y0 + 62], fill=INK, width=1)
        # confetti
        for cx, cy, c in [(30, 60, RED), (120, 20, TEAL), (150, 55, MUSTARD),
                          (90, 12, (46, 111, 176)), (180, 30, RED)]:
            d.rectangle([x0 + cx, y0 + cy, x0 + cx + 5, y0 + cy + 3], fill=c)
        # crowd dots
        for cx in range(10, w - 8, 14):
            d.ellipse([x0 + cx, y1 - 10, x0 + cx + 7, y1 - 3], fill=INK)
    elif n == 10:  # Black Friday: shopping bags + rising bars
        d.rectangle([x0, y0, x1, y1], fill=(226, 238, 222))
        # rising bar chart
        base = y1 - 12
        for i, bh in enumerate([14, 22, 30, 42]):
            bx = x0 + 16 + i * 26
            d.rectangle([bx, base - bh, bx + 18, base], fill=TEAL, outline=INK,
                        width=1)
        d.line([x0 + 12, base - 48, x0 + 110, base - 52], fill=RED, width=3)
        d.polygon([(x0 + 104, base - 58), (x0 + 116, base - 52),
                   (x0 + 104, base - 46)], fill=RED)
        # shopping bags
        for bx, bc in [(120, RED), (156, MUSTARD)]:
            d.rectangle([x0 + bx, y0 + h - 46, x0 + bx + 34, y0 + h - 8],
                        fill=bc, outline=INK, width=2)
            d.arc([x0 + bx + 7, y0 + h - 58, x0 + bx + 27, y0 + h - 38],
                  180, 360, fill=INK, width=2)
        d.text((x0 + 126, y0 + h - 38), "$", font=font(SANS_B, 16), fill=(255, 255, 255))
    elif n == 11:  # Albania protest: crowd, shield, sparks
        d.rectangle([x0, y0, x1, y1], fill=(232, 222, 200))
        d.rectangle([x0, y0 + h * 0.62, x1, y1], fill=(200, 188, 160))
        # crowd silhouettes
        for i, cx in enumerate(range(8, w - 16, 22)):
            person(d, x0 + cx, y0 + h - 52, 10, (60, 60, 60) if i % 2 else (90, 60, 50))
        # police shield
        sx, sy = x0 + w - 58, y0 + 12
        d.polygon([(sx, sy), (sx + 36, sy), (sx + 36, sy + 26), (sx + 18, sy + 40),
                   (sx, sy + 26)], fill=(46, 111, 176), outline=INK, width=2)
        d.line([sx + 18, sy + 6, sx + 18, sy + 34], fill=(255, 255, 255), width=2)
        # firecracker sparks
        burst(d, x0 + 40, y0 + 22, 10, (255, 170, 60))
        burst(d, x0 + 100, y0 + 14, 8, (255, 120, 50))
        burst(d, x0 + 150, y0 + 26, 7, (255, 170, 60))
        d.line([x0 + 30, y0 + 34, x0 + 46, y0 + 46], fill=(120, 120, 120), width=2)
    elif n == 12:  # Palmeiras: pitch, trophy, ball
        d.rectangle([x0, y0, x1, y1], fill=(96, 168, 96))
        d.rectangle([x0, y0 + h * 0.5, x1, y1], fill=(80, 148, 80))
        d.line([x0, y0 + h * 0.5, x1, y0 + h * 0.5], fill=(255, 255, 255), width=2)
        d.ellipse([x0 + w // 2 - 22, y0 + h * 0.5 - 16, x0 + w // 2 + 22,
                   y0 + h * 0.5 + 16], outline=(255, 255, 255), width=2)
        # goal
        d.rectangle([x0 + 10, y0 + 10, x0 + 58, y0 + 34], outline=(255, 255, 255),
                    width=2)
        for gx in range(14, 58, 8):
            d.line([x0 + gx, y0 + 10, x0 + gx, y0 + 34], fill=(255, 255, 255),
                   width=1)
        # trophy, gold cup
        tx, ty = x0 + w - 66, y0 + 12
        d.polygon([(tx, ty), (tx + 34, ty), (tx + 30, ty + 22), (tx + 4, ty + 22)],
                  fill=MUSTARD, outline=INK, width=2)
        d.arc([tx - 8, ty + 2, tx + 6, ty + 16], 90, 270, fill=MUSTARD, width=3)
        d.arc([tx + 28, ty + 2, tx + 42, ty + 16], 270, 90, fill=MUSTARD, width=3)
        d.rectangle([tx + 13, ty + 22, tx + 21, ty + 32], fill=MUSTARD,
                    outline=INK, width=1)
        d.rectangle([tx + 6, ty + 32, tx + 28, ty + 37], fill=MUSTARD,
                    outline=INK, width=1)
        # ball
        bx, by = x0 + 52, y0 + h - 30
        d.ellipse([bx, by, bx + 20, by + 20], fill=(255, 255, 255), outline=INK,
                  width=2)
        d.polygon([(bx + 8, by + 6), (bx + 13, by + 9), (bx + 11, by + 14),
                   (bx + 6, by + 14), (bx + 5, by + 9)], fill=INK)
    elif n == 13:  # Tiangong: space, Earth curve, station
        d.rectangle([x0, y0, x1, y1], fill=(18, 24, 48))
        for sx, sy in [(16, 8), (50, 20), (90, 6), (140, 16), (170, 8),
                       (30, 34), (120, 30)]:
            d.ellipse([x0 + sx, y0 + sy, x0 + sx + 3, y0 + sy + 3],
                      fill=(255, 255, 220))
        # Earth curve
        d.pieslice([x0 - 40, y1 - 26, x1 + 40, y1 + 90], 180, 360,
                   fill=(52, 120, 200), outline=INK, width=2)
        d.arc([x0 - 20, y1 - 18, x1 + 20, y1 + 70], 200, 340,
              fill=(140, 200, 240), width=3)
        # station: core module + solar panels
        sx, sy = x0 + w // 2 - 52, y0 + 26
        d.rectangle([sx + 22, sy, sx + 82, sy + 14], fill=(240, 240, 240),
                    outline=INK, width=2)
        d.rectangle([sx, sy + 4, sx + 22, sy + 10], fill=(46, 111, 176),
                    outline=INK, width=1)
        d.rectangle([sx + 82, sy + 4, sx + 104, sy + 10], fill=(46, 111, 176),
                    outline=INK, width=1)
        d.rectangle([sx + 46, sy - 8, sx + 58, sy], fill=(240, 240, 240),
                    outline=INK, width=1)
        d.ellipse([sx + 96, sy + 16, sx + 112, sy + 32], fill=(240, 240, 240),
                  outline=INK, width=1)


# ---------- panel rendering ----------
def tag_chip(d, x, y, tag, fnt):
    tw = text_w(tag, fnt) + 10
    rrect(d, [x, y, x + tw, y + 15], 3, fill=TAG_FILL[tag])
    d.text((x + 5, y + 2), tag, font=fnt, fill=(255, 255, 255))
    return tw


def num_badge(d, x, y, n, r=11):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=(255, 255, 255),
              outline=INK, width=2)
    fnt = font(SANS_B, 12 if r >= 11 else 10)
    t = str(n)
    tw = text_w(t, fnt)
    d.text((x + r - tw / 2, y + r - 7), t, font=fnt, fill=INK)


def draw_panel(img, d, p, x0, y0, w, h, wide):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=PANEL_BG, outline=PANEL_LINE,
                width=2)
    inner = 6
    ix0, ix1 = x0 + inner, x0 + w - inner
    iw = ix1 - ix0
    ill_h = 90 if wide else 38
    # illustrations are drawn once at a 300x90 reference size, then scaled
    # to the panel box, so one scene works for wide and small panels alike
    tmp = Image.new("RGB", (300, 90), BG)
    td = ImageDraw.Draw(tmp)
    draw_illustration(td, p["n"], 0, 0, 300, 90)
    tmp = tmp.resize((w - 4, ill_h), Image.LANCZOS)
    img.paste(tmp, (x0 + 2, y0 + 2))
    # data chip strip at illustration bottom
    chip_f = font(SANS_B, 10 if wide else 9)
    cw = text_w(p["chip"], chip_f) + 14
    cy = y0 + 2 + ill_h - 16
    d.rectangle([x0 + 2, cy, x0 + 2 + cw, cy + 16], fill=(28, 28, 28))
    d.text((x0 + 9, cy + 2), p["chip"], font=chip_f, fill=(255, 255, 255))
    # veracity tag, top right of illustration
    tag_f = font(SANS_B, 9)
    tw = text_w(p["tag"], tag_f) + 10
    tag_chip(d, x0 + w - 2 - tw - 4, y0 + 6, p["tag"], tag_f)
    # number badge, top left of illustration
    num_badge(d, x0 + 6, y0 + 6, p["n"], r=11 if wide else 10)
    # category line + sources
    cat_f = font(SANS_B, 10 if wide else 8)
    src_f = font(SANS, 9 if wide else 8)
    y = y0 + 2 + ill_h + 4
    d.text((ix0, y), p["cat"], font=cat_f, fill=RED)
    sw = text_w(p["sources"], src_f)
    d.text((ix1 - sw, y + (1 if wide else 0)), p["sources"], font=src_f,
           fill=GREY)
    y += 15 if wide else 12
    # headline
    head_f = font(SANS_B, 20 if wide else 15)
    head_lh = 23 if wide else 17
    head_lines = wrap(p["head"], head_f, iw)
    if len(head_lines) > (2 if wide else 3):
        warn("panel %d headline wraps to %d lines: %s"
             % (p["n"], len(head_lines), p["head"]))
    y = draw_lines(d, ix0, y, head_lines, head_f, INK, head_lh)
    y += 2
    # deck
    deck_f = font(SANS, 11 if wide else 10)
    deck_lh = 13 if wide else 11.5
    deck_lines = wrap(p["deck"], deck_f, iw)
    max_deck = 3 if wide else 4
    if len(deck_lines) > max_deck:
        warn("panel %d deck wraps to %d lines (max %d): %s"
             % (p["n"], len(deck_lines), max_deck, p["deck"]))
    y = draw_lines(d, ix0, y, deck_lines, deck_f, INK, deck_lh)
    # seat bar (panel 1 only): kevin's hero data-viz — stacked KMT/Indep/DPP
    # seats of 22, drawn between deck and WHY so the tally is seen, not told
    if p.get("seats"):
        kmt, ind, dpp = p["seats"]
        total = kmt + ind + dpp
        bx, by = ix0, y + 2
        bh = 12
        segs = [(kmt, (46, 111, 176), "KMT %d" % kmt),
                (ind, (150, 150, 150), "%d" % ind),
                (dpp, (46, 125, 50), "DPP %d" % dpp)]
        xx = bx
        for count, fill, label in segs:
            sw = iw * count / total
            d.rectangle([xx, by, xx + sw, by + bh], fill=fill, outline=INK,
                        width=1)
            if label:
                lf2 = font(SANS_B, 8)
                d.text((xx + (sw - text_w(label, lf2)) / 2, by + 2), label,
                       font=lf2, fill=(255, 255, 255))
            xx += sw
        y = by + bh
    # WHY IT MATTERS, only where it fits (one line on small panels)
    bottom = y0 + h - 3
    why_f = font(SANS, 10 if wide else 9)
    why_b = font(SANS_B, 10 if wide else 9)
    label = "WHY IT MATTERS  " if wide else "WHY: "
    lw = text_w(label, why_b)
    avail = bottom - (y + 3)
    if avail >= 12:
        why_lines = wrap(p["why"], why_f, iw - lw)
        if len(why_lines) == 1:
            d.text((ix0, y + 3), label, font=why_b, fill=RED)
            d.text((ix0 + lw, y + 3), why_lines[0], font=why_f, fill=INK)
            y += 3 + (13 if wide else 11)
        elif avail >= 26 and len(why_lines) <= 2:
            d.text((ix0, y + 3), label, font=why_b, fill=RED)
            y = draw_lines(d, ix0 + lw, y + 3, why_lines, why_f, INK,
                           12 if wide else 11)
        else:
            pass
    if y > bottom + 1:
        warn("panel %d overflows bottom by %dpx" % (p["n"], y - bottom))


def draw_hero(img, d, p, x0, y0, w, h):
    """Giant hero (kevin skeleton): illustration left, text right,
    seat bar inside. Panel 1 only."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=PANEL_BG, outline=PANEL_LINE,
                width=2)
    ill_w, ill_h = 228, h - 4
    tmp = Image.new("RGB", (300, ill_h), BG)
    td = ImageDraw.Draw(tmp)
    draw_illustration(td, p["n"], 0, 0, 300, ill_h)
    tmp = tmp.resize((ill_w, ill_h), Image.LANCZOS)
    img.paste(tmp, (x0 + 2, y0 + 2))
    # number badge top-left; veracity tag bottom-right of the illustration
    # (top-right would cover the Taipei 101 spire)
    num_badge(d, x0 + 6, y0 + 6, p["n"], r=11)
    tag_f = font(SANS_B, 9)
    tw = text_w(p["tag"], tag_f) + 10
    tag_chip(d, x0 + 2 + ill_w - tw - 4, y0 + 2 + ill_h - 21, p["tag"], tag_f)
    # text column
    tx = x0 + 2 + ill_w + 8
    twd = x0 + w - 6 - tx
    y = y0 + 8
    cat_f = font(SANS_B, 11)
    src_f = font(SANS, 9)
    d.text((tx, y), p["cat"], font=cat_f, fill=RED)
    sw = text_w(p["sources"], src_f)
    d.text((tx + twd - sw, y + 1), p["sources"], font=src_f, fill=GREY)
    y += 17
    sub_f = font(SANS_B, 10)
    d.text((tx, y), "22 SEATS  \u2022  UNOFFICIAL COUNT", font=sub_f, fill=GREY)
    y += 15
    head_f = font(SANS_B, 28)
    head_lines = wrap(p["head"], head_f, twd)
    if len(head_lines) > 2:
        warn("hero headline wraps to %d lines: %s" % (len(head_lines), p["head"]))
    y = draw_lines(d, tx, y, head_lines, head_f, INK, 32)
    y += 4
    # Chiang / Shen labels above the seat bar, kevin-style
    lab_f = font(SANS_B, 11)
    d.text((tx, y), "Chiang, KMT: 53.7%", font=lab_f, fill=INK)
    rt = "Shen 45.7%"
    d.text((tx + twd - text_w(rt, lab_f), y), rt, font=lab_f, fill=INK)
    y += 15
    # seat bar: KMT 11 / Indep 1 / DPP 10 of 22
    kmt, ind, dpp = p["seats"]
    total = kmt + ind + dpp
    bh = 14
    segs = [(kmt, (46, 111, 176), "KMT %d" % kmt),
            (ind, (150, 150, 150), ""),
            (dpp, (46, 125, 50), "DPP %d" % dpp)]
    xx = tx
    for count, fill, label in segs:
        swd = twd * count / total
        d.rectangle([xx, y, xx + swd, y + bh], fill=fill, outline=INK, width=1)
        if label:
            lf2 = font(SANS_B, 9)
            d.text((xx + (swd - text_w(label, lf2)) / 2, y + 2), label,
                   font=lf2, fill=(255, 255, 255))
        xx += swd
    y += bh + 6
    deck_f = font(SANS, 11)
    deck_lines = wrap(p["deck"], deck_f, twd)
    if len(deck_lines) > 2:
        warn("hero deck wraps to %d lines" % len(deck_lines))
    y = draw_lines(d, tx, y, deck_lines, deck_f, INK, 14)
    y += 4
    why_b = font(SANS_B, 10)
    why_f = font(SANS, 10)
    label = "WHY IT MATTERS  "
    lw = text_w(label, why_b)
    why_lines = wrap(p["why"], why_f, twd - lw)
    if len(why_lines) > 1:
        warn("hero why wraps to %d lines" % len(why_lines))
    d.text((tx, y), label, font=why_b, fill=RED)
    y = draw_lines(d, tx + lw, y, why_lines, why_f, INK, 13)
    y += 4
    src2_f = font(SANS, 9)
    d.text((tx, y), "16:20 UTC count final", font=src2_f, fill=GREY)
    if y > y0 + h - 4:
        warn("hero overflows bottom by %dpx" % (y - (y0 + h)))


# ---------- top strips ----------
def draw_top(d):
    # navy strip
    d.rectangle([0, 0, W, 20], fill=NAVY)
    f = font(SANS_B, 10)
    t = ("THE WORLD IN ONE DAY  \u2022  35 DATED STORIES  \u2022  10 REGIONS  "
         "\u2022  ALL FROM SATURDAY 28 NOVEMBER 2026")
    d.text(((W - text_w(t, f)) / 2, 4), t, font=f, fill=(255, 255, 255))
    # masthead
    mf = font(SERIF_B, 58)
    t = "Saturday 28 November 2026"
    d.text(((W - text_w(t, mf)) / 2, 22), t, font=mf, fill=INK)
    # ticker: 3 biggest stories
    tf = font(SANS_B, 14)
    t = ("KMT holds Taipei in Taiwan vote  \u2022  Afghan school blast: officials count "
         "10 dead  \u2022  Russia claims 1,246 drones downed")
    if text_w(t, tf) > W - 16:
        warn("ticker too wide: %dpx" % text_w(t, tf))
    d.text(((W - text_w(t, tf)) / 2, 84), t, font=tf, fill=RED)
    # numbers strip
    y0, y1 = 100, 140
    cell = (W - 16) / 6
    nf = font(SANS_B, 24)
    lf = font(SANS, 10)
    for i, (num, label) in enumerate(NUMBERS):
        cx = 8 + i * cell
        d.text((cx + (cell - text_w(num, nf)) / 2, y0 + 2), num, font=nf,
               fill=RED)
        d.text((cx + (cell - text_w(label, lf)) / 2, y0 + 28), label,
               font=lf, fill=INK)
        if i:
            d.line([cx, y0 + 4, cx, y1 - 4], fill=LIGHT_LINE, width=1)
    d.line([8, y1, W - 8, y1], fill=LIGHT_LINE, width=1)
    # region bar
    rf = font(SANS_B, 9)
    chips = []
    total = 0
    for name, count in REGIONS:
        t = "%s %d" % (name, count)
        cw = text_w(t, rf) + 12
        chips.append((t, cw, REGION_FILL[name]))
        total += cw
    total += 4 * (len(chips) - 1)
    x = (W - total) / 2
    y = 144
    for t, cw, fill in chips:
        rrect(d, [x, y, x + cw, y + 16], 3, fill=fill)
        d.text((x + 6, y + 3), t, font=rf, fill=(255, 255, 255))
        x += cw + 4
    # UTC strip
    d.rectangle([0, 162, W, 180], fill=BEIGE_BAND)
    uf = font(SANS_B, 10)
    uf2 = font(SANS, 10)
    parts = ["THE DAY IN UTC"]
    for tm, what in UTC_ITEMS:
        parts.append("%s %s" % (tm, what))
    line = "   \u2022   ".join(parts)
    # draw label bold, rest regular: measure by segments
    x = 8
    d.text((x, 166), "THE DAY IN UTC", font=uf, fill=RED)
    x += text_w("THE DAY IN UTC", uf) + 8
    rest = "  \u2022  ".join("%s %s" % (tm, what) for tm, what in UTC_ITEMS)
    if x + text_w(rest, uf2) > W - 8:
        warn("UTC strip too wide: %dpx" % (x + text_w(rest, uf2)))
    d.text((x, 166), rest, font=uf2, fill=INK)


# ---------- bottom: map + ALSO ON + DATE CHECK ----------
def draw_map(d, x0, y0, w, h):
    """Map box, kevin-style: map on top, numbered pin legend list below."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=PANEL_BG, outline=PANEL_LINE,
                width=2)
    hf = font(SANS_B, 11)
    d.text((x0 + 8, y0 + 5), "WHERE IT HAPPENED", font=hf, fill=INK)
    sf = font(SANS, 9)
    note = "pins = picture numbers"
    d.text((x0 + w - 8 - text_w(note, sf), y0 + 6), note, font=sf, fill=GREY)
    mx0, my0 = x0 + 4, y0 + 20
    mw, mh = w - 8, 112
    d.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=MAP_SEA)

    def proj(lon, lat):
        return (mx0 + (lon + 180) * mw / 360.0,
                my0 + (72 - lat) * mh / 130.0)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=MAP_LAND, outline=(170, 155, 120))
    # pins 1-12
    pf = font(SANS_B, 8)
    for n in range(1, 13):
        lon, lat = PINS[n]
        px, py = proj(lon, lat)
        r = 6
        d.ellipse([px - r - 1, py - r - 1, px + r + 1, py + r + 1],
                  fill=(255, 255, 255))
        d.ellipse([px - r, py - r, px + r, py + r], fill=PIN_RED,
                  outline=INK, width=1)
        t = str(n)
        tw = text_w(t, pf)
        d.text((px - tw / 2, py - 5), t, font=pf, fill=(255, 255, 255))
    # satellite glyph for panel 13, in the clear Gulf of Guinea sea
    sx, sy = mx0 + 186, my0 + 74
    d.text((sx - 16, sy + 1), "13", font=font(SANS_B, 9), fill=INK)
    d.rectangle([sx, sy + 4, sx + 10, sy + 10], fill=(120, 120, 140),
                outline=INK, width=1)
    d.rectangle([sx + 10, sy, sx + 20, sy + 14], fill=(200, 200, 210),
                outline=INK, width=1)
    d.rectangle([sx + 20, sy + 4, sx + 30, sy + 10], fill=(120, 120, 140),
                outline=INK, width=1)
    # pin legend list, 3 columns under the map
    lf = font(SANS_B, 9)
    nf = font(SANS_B, 9)
    ly = y0 + 20 + 112 + 5
    col_w = (w - 16) // 3
    for idx, (n, place) in enumerate(MAP_LEGEND):
        col = idx // 5
        row = idx % 5
        cx = x0 + 8 + col * col_w
        cy = ly + row * 11
        t = str(n)
        d.text((cx, cy), t, font=nf, fill=PIN_RED)
        d.text((cx + text_w("12 ", nf), cy), place, font=lf, fill=INK)


def draw_also_on(d, x0, y0, w, h):
    """ALSO ON, v2's layout: full width, 2 columns, larger 11pt type,
    one line per story (11 rows per column)."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=PANEL_BG, outline=PANEL_LINE,
                width=2)
    hf = font(SANS_B, 12)
    t = "ALSO ON SATURDAY 28 NOVEMBER \u2014 22 MORE DATED STORIES"
    d.text((x0 + 8, y0 + 5), t, font=hf, fill=INK)
    sf = font(SANS, 9)
    note = "C=confirmed, O=officials, S=claim, R=reported"
    d.text((x0 + w - 8 - text_w(note, sf), y0 + 7), note, font=sf, fill=GREY)
    # 11pt lines + number+letter chips: the per-item veracity letter
    # (C/O/S/R) rides in the number chip, so no line loses width to a tag
    bf = font(SANS_B, 11)
    letter = {"CONFIRMED": "C", "OFFICIALS": "O", "SAID": "S",
              "REPORTED": "R"}
    col_w = (w - 16 - 24) // 2
    pitch = 12
    y_start = y0 + 18
    for idx, (n, line, tag) in enumerate(ALSO_ON):
        col = idx // 11
        row = idx % 11
        cx = x0 + 8 + col * (col_w + 12)
        cy = y_start + row * pitch
        # number + veracity-letter chip, coloured by veracity
        rrect(d, [cx, cy, cx + 28, cy + 12], 2, fill=TAG_FILL[tag])
        nf = font(SANS_B, 9)
        t = "%d %s" % (n, letter[tag])
        d.text((cx + 14 - text_w(t, nf) / 2, cy + 1), t, font=nf,
               fill=(255, 255, 255))
        if text_w(line, bf) > col_w - 32:
            warn("ALSO ON %d too wide (%dpx > %dpx): %s"
                 % (n, text_w(line, bf), col_w - 32, line))
        d.text((cx + 32, cy + 1), line, font=bf, fill=INK)


def draw_date_check(d, y0, y1):
    d.rectangle([8, y0, W - 8, y1], fill=PANEL_BG, outline=RED, width=2)
    # red label block, label vertically centred in the taller v7 box
    d.rectangle([8, y0, 118, y1], fill=RED)
    lf = font(SANS_B, 12)
    d.text((20, y0 + 15), "DATE", font=lf, fill=(255, 255, 255))
    d.text((20, y0 + 27), "CHECK", font=lf, fill=(255, 255, 255))
    tf = font(SANS, 11)
    lines = wrap(DATE_CHECK, tf, W - 8 - 126 - 8)
    if len(lines) > 4:
        warn("DATE CHECK wraps to %d lines" % len(lines))
    draw_lines(d, 126, y0 + 3, lines, tf, INK, 13)


def draw_footer_legend(d, y):
    """Single-line HOW SURE legend, kevin's footer pattern."""
    f = font(SANS_B, 8)
    bf = font(SANS, 8)
    x = 8
    d.text((x, y), "HOW SURE", font=f, fill=RED)
    x += text_w("HOW SURE", f) + 8
    for tag, desc in [("CONFIRMED", "confirmed event"),
                      ("OFFICIALS", "officials' count"),
                      ("SAID", "one party's claim"),
                      ("REPORTED", "a single outlet")]:
        d.rectangle([x, y + 1, x + 8, y + 9], fill=TAG_FILL[tag])
        d.text((x + 11, y), desc, font=bf, fill=INK)
        x += 11 + text_w(desc, bf) + 10
    tail = "\u2022  all art drawn, not photographed  \u2022  times are UTC"
    d.text((x, y), tail, font=bf, fill=GREY)
    if x + text_w(tail, bf) > W - 8:
        warn("footer legend too wide: %dpx" % (x + text_w(tail, bf)))


# ---------- compose: kevin skeleton (v5) ----------
def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_top(d)
    # hero band: giant hero (panel 1, seat bar inside) + map, y 184-374
    draw_hero(img, d, PANELS[0], 8, 184, 604, 190)
    draw_map(d, 618, 184, W - 8 - 618, 190)
    # rows of panels, 4 across: stories 2-13, 133px rows
    w4 = (W - 16 - 18) // 4
    rows = [(PANELS[1:5], 378), (PANELS[5:9], 515), (PANELS[9:13], 652)]
    for group, y in rows:
        x = 8
        for p in group:
            draw_panel(img, d, p, x, y, w4, 133, wide=False)
            x += w4 + 6
    # ALSO ON full width, 2 columns, y 789-943
    draw_also_on(d, 8, 789, W - 16, 154)
    # DATE CHECK footer, y 947-1005
    draw_date_check(d, 947, 1005)
    # HOW SURE legend line (ink to y+9; y=1007 -> last ink 1016, 7px clear)
    draw_footer_legend(d, 1007)
    img.save(OUT, "PNG", optimize=True)
    size = os.path.getsize(OUT)
    print("wrote %s  %d bytes  %dx%d" % (OUT, size, W, H))
    if size > 1048576:
        warn("entry.png over 1 MiB: %d bytes" % size)
    if WARNINGS:
        print("%d warnings" % len(WARNINGS), file=sys.stderr)
        sys.exit(2)
    print("no warnings")


if __name__ == "__main__":
    main()
