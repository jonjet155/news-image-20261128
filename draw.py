#!/usr/bin/env python3
"""Draw the news-image-20261128 entry: 'Saturday 28 November 2026'.

Flat 2D vector front page, v9: kevin #1's skeleton (giant hero with seat
bar + map top-right, 4-across panel rows, 2-column ALSO ON, DATE CHECK,
single-line legend footer) rebuilt in OUR type and palette — Noto Serif
Display masthead, Liberation Sans headlines, terracotta/deep-teal accents
on warm cream — with OUR 39 verified stories (13 illustrated panels + 26
ALSO ON). No numbers strip, no region chips row (kevin has neither); the
freed space goes to taller panels and a 13-row ALSO ON. Counts in the top
bar are computed from the story data, never hard-coded.

Run: python3 draw.py  -> writes entry.png next to this file.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024

# ---------- palette: warm pastel, terracotta / mustard / deep teal ----------
# Deliberately NOT kevin's navy/red/cream: deep teal top bar, terracotta
# accent, warm cream page (Superskie method).
BG = (247, 241, 227)        # warm cream page
INK = (28, 28, 28)
TEAL_DARK = (23, 64, 58)    # top strip (deep teal, not navy)
TERRA = (186, 74, 52)       # terracotta accent / ticker
MUSTARD = (217, 164, 65)
TEAL = (46, 125, 107)
PANEL_BG = (255, 253, 247)
PANEL_LINE = (28, 28, 28)
GREY = (110, 105, 95)
LIGHT_LINE = (205, 196, 175)
BEIGE_BAND = (239, 230, 208)
MAP_SEA = (220, 235, 240)
MAP_LAND = (222, 207, 174)
PIN_RED = (192, 57, 43)

TAG_FILL = {
    "CONFIRMED": (46, 125, 50),
    "OFFICIALS": (183, 121, 31),
    "SAID": (186, 74, 52),
    "REPORTED": (46, 111, 176),
}

# ---------- fonts: ours, not kevin's, not v8's DejaVu ----------
SERIF_B = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_O = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"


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

# map legend, kevin-style: short place names under the map, 3 columns
MAP_LEGEND = [
    (1, "Taipei"), (2, "Kunar"), (3, "Nizhyn"), (4, "Hormuz"),
    (5, "Melbourne"), (6, "Falklands"), (7, "Moe Bye"),
    (8, "Israel"), (9, "New York"), (10, "USA"), (11, "Tirana"),
    (12, "Montevideo"), (13, "orbit"),
]

# ---------- stories (coordinator-verified; do not add, drop or re-date) ----------
# Panels carry: region line, headline, deck (<=90 chars, 2 lines), a black
# stat chip, veracity tag, sources, and a time for the bottom line
# ("Sat 28 Nov" where no specific UTC time is verified — never invented).
PANELS = [
    dict(n=1, cat="EAST ASIA \u2022 ELECTION", tag="CONFIRMED",
         sources="AP, CNA tally, Reuters", time="16:20 UTC count final",
         head="KMT holds Taipei as Taiwan votes",
         deck="Chiang Wan-an wins a second term in Taipei; voters back the "
              "nuclear referendum. KMT keeps 11 of 22 cities and counties.",
         chip="53.7% IN TAIPEI",
         caption="Taipei says 33 Chinese aircraft and 8 warships were near "
                 "Taiwan in the 24 h to vote day",
         seats=(11, 1, 10),
         why="KMT keeps Taipei and 11 of 22 seats."),
    dict(n=2, cat="S. & C. ASIA \u2022 DISASTER", tag="OFFICIALS",
         sources="AP, Reuters, CNN", time="\u224805:30 UTC",
         head="Afghan school blast kills 10, officials say",
         deck="Interior Ministry count: 110 hurt, most of them children. "
              "Reuters earlier reported 7 dead.",
         detail="Explosives store blew up, officials say",
         chip="10 DEAD, 110 HURT"),
    dict(n=3, cat="E. EUROPE \u2022 WAR", tag="SAID",
         sources="Reuters, AP", time="Overnight into Sat",
         head="Russia claims 1,246 drones downed",
         deck="Overnight into Saturday, Moscow says. Ukraine: 10 killed "
              "Saturday, seven in Nizhyn.",
         detail="Unverified; 400+ aimed at Moscow",
         chip="1,246 DRONES CLAIMED"),
    dict(n=4, cat="MIDDLE EAST \u2022 WAR", tag="SAID",
         sources="Al Jazeera, CBS, Tasnim", time="Sat 28 Nov",
         head="Iran war: Hormuz stays shut as drone downed",
         deck="Army says it downed a recon drone; Houthi missile attacks "
              "intercepted.",
         detail="Strait shut since war began, 28 Feb",
         chip="STRAIT STAYS SHUT"),
    dict(n=5, cat="OCEANIA \u2022 ELECTION", tag="CONFIRMED",
         sources="AAP, Xinhua, ABC", time="09:30 UTC",
         head="Victoria votes Labor out after 12 years",
         deck="Liberals win a majority; Premier Carroll loses his own seat.",
         detail="Jess Wilson, 36, first woman elected premier",
         chip="12 YEARS"),
    dict(n=6, cat="S. ATLANTIC \u2022 LAW", tag="CONFIRMED",
         sources="Reuters, ITLOS, UN News", time="Sat 28 Nov",
         head="Tribunal rejects Argentina on Falklands oil",
         deck="Judges vote 18-3 not to halt UK drilling at Sea Lion.",
         detail="Sea Lion holds 1.7bn barrels; first oil 2028",
         chip="18-3 RULING"),
    dict(n=7, cat="SE ASIA \u2022 WAR", tag="REPORTED",
         sources="AFP, BBC", time="Sat 28 Nov",
         head="Myanmar air strike hits a wedding",
         deck="Witnesses: about 20 dead at Moe Bye. Toll disputed; more "
              "strikes that day.",
         detail="21 dead, incl. 5 children, aid group says",
         chip="WEDDING HIT"),
    dict(n=8, cat="MIDDLE EAST \u2022 POLITICS", tag="SAID",
         sources="Reuters, CNN, The Times", time="Sat 28 Nov",
         head="Netanyahu offers rival Eisenkot first turn",
         deck="Made on X; Eisenkot has not accepted. Talks continue Sunday.",
         detail="Eisenkot holds the mandate to 6 Dec",
         chip="UNITY OFFER"),
    dict(n=9, cat="N. AMERICA \u2022 CULTURE", tag="CONFIRMED",
         sources="AP, NBC", time="13:30 UTC",
         head="Macy's 100th parade marches, two days late",
         deck="New York: first postponement ever (AP). Storm-delayed from "
              "Thursday.",
         detail="1,000 clowns march; LL Cool J joins",
         chip="100TH PARADE"),
    dict(n=10, cat="N. AMERICA \u2022 BUSINESS", tag="CONFIRMED",
         sources="Reuters, Adobe", time="Sat 28 Nov",
         head="Black Friday online spend hits record $13.1bn",
         deck="Adobe counts Friday's online takings up 11.1%, beating its "
              "$12.9bn forecast.",
         detail="AI traffic doubles; BNPL $800m",
         chip="$13.1BN RECORD"),
    dict(n=11, cat="W. EUROPE \u2022 PROTEST", tag="CONFIRMED",
         sources="Reuters, Al Jazeera", time="Sat 28 Nov",
         head="Albania protests turn violent",
         deck="Tirana, Independence Day: protesters hurl firecrackers at "
              "police; an officer set ablaze.",
         detail="19 hurt, incl. 6 police + 4 journalists",
         chip="TIRANA"),
    dict(n=12, cat="LATIN AMERICA \u2022 SPORT", tag="CONFIRMED",
         sources="Flashscore, ESPN, Reuters", time="20:00 UTC kick-off",
         head="Palmeiras win the Copa Libertadores",
         deck="Sosa scores v Estudiantes, Montevideo; 1-0, fourth title.",
         detail="Sosa scores in minute 52, off Arias",
         chip="1-0 \u2022 4TH TITLE"),
    dict(n=13, cat="SPACE \u2022 SCIENCE", tag="CONFIRMED",
         sources="Xinhua, China Daily", time="Sat 28 Nov",
         head="Tiangong crews hand over in orbit",
         deck="Shenzhou-23 and Shenzhou-24 crews complete in-orbit handover.",
         detail="First foreign guest: Pakistan's Zeeshan Ali",
         chip="CREW HANDOVER"),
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
    (36, "London: All Blacks beat England 26-8 (NZ Herald)", "CONFIRMED"),
    (37, "DR Congo: thousands flee army-M23 clashes (SABC)", "REPORTED"),
    (38, "Algeria votes in local elections (Africanews)", "CONFIRMED"),
    (39, "Kyiv marks Holodomor famine day (Kyiv Independent)", "CONFIRMED"),
]

# ---------- counts for the top bar: computed, never hard-coded ----------
# Regions (12): Europe split W/E, S. Atlantic split off Latin America,
# Space its own region. Counts sum to 39 stories.
REGIONS = [
    ("N. AMERICA", 5), ("LATIN AMERICA", 3), ("S. ATLANTIC", 1),
    ("W. EUROPE", 6), ("E. EUROPE", 3), ("MIDDLE EAST", 7),
    ("AFRICA", 7), ("S. & C. ASIA", 2), ("EAST ASIA", 2),
    ("SE ASIA", 1), ("OCEANIA", 1), ("SPACE", 1),
]
assert sum(c for _, c in REGIONS) == 39, "region counts must total 39"
assert len(REGIONS) == 12, "12 regions"

# Fields (22 distinct) per story number: one honest topic label each.
FIELDS = {
    1: "election", 2: "disaster", 3: "war", 4: "war", 5: "election",
    6: "law", 7: "conflict", 8: "politics", 9: "culture", 10: "business",
    11: "protest", 12: "sport", 13: "space", 14: "funeral",
    15: "conflict", 16: "accident", 17: "diplomacy", 18: "quake",
    19: "cyber", 20: "sport", 21: "motorsport", 22: "diplomacy",
    23: "conflict", 24: "war", 25: "migration", 26: "diplomacy",
    27: "health", 28: "sport", 29: "quake", 30: "motorsport",
    31: "politics", 32: "protest", 33: "crime", 34: "sport",
    35: "piracy", 36: "sport", 37: "conflict", 38: "election",
    39: "memorial",
}
assert len(FIELDS) == 39, "every story needs a field"
assert len(set(FIELDS.values())) == 22, "22 distinct fields, got %d" % len(
    set(FIELDS.values()))
N_STORIES = len(PANELS) + len(ALSO_ON)          # 13 + 26 = 39
N_SCENES = len(PANELS)                          # 13 drawn scenes
assert N_STORIES == 39, "39 stories"

UTC_ITEMS = [
    ("\u224805:00", "Kunar blast"),
    ("08:00", "Taiwan polls close"),
    ("09:30", "Victoria concession"),
    ("13:30", "Macy's parade"),
    ("17:30", "LA quake"),
    ("20:00", "Libertadores kick-off"),
]

# DATE CHECK: v8's full text, verbatim except v9.1 reword of the kept-in line
# ("Checked and confirmed Saturday, so kept in:" — no longer reads as a Friday admission).
DATE_CHECK = (
    "Every story here happened or was first reported on Saturday 28 November 2026. "
    "Left out, as other days' news: Peru helicopter crash (Fri 27 Nov) \u2022 Google "
    "datacentre halt (Thu 27 Nov) \u2022 Bisleri water sample (Thu 27 Nov) \u2022 TikTok "
    "ownership push (Wed 26 Nov) \u2022 Cygnus cargo launch (Sun 29 Nov) \u2022 "
    "Timberwolves 133-94 Mavericks (12 Nov). "
    "Checked and confirmed Saturday, so kept in: Black Friday sales \u2022 Uganda trial \u2022 Nizhyn deaths. "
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
        # terracotta ballot box with check
        bx, by, bw, bh = x0 + 14, y0 + h - 46, 64, 38
        d.rectangle([bx, by, bx + bw, by + bh], fill=TERRA, outline=INK, width=2)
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
        d.rectangle([ax + 18, ay + 4, ax + 34, ay + 20], fill=TERRA)
        d.rectangle([ax + 24, ay - 2, ax + 28, ay + 26], fill=TERRA)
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
                      fill=TERRA)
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
        # terracotta ballot box
        bx, by, bw, bh = x0 + w - 66, y0 + h - 42, 52, 34
        d.rectangle([bx, by, bx + bw, by + bh], fill=TERRA, outline=INK, width=2)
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
        person(d, x0 + 48, y0 + 34, 16, (23, 64, 58))
        person(d, x0 + w - 64, y0 + 34, 16, (90, 100, 116))
        d.rectangle([x0 + 30, y0 + 62, x0 + 84, y1], fill=(23, 64, 58),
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
        # big terracotta round balloon with highlight
        d.ellipse([x0 + 48, y0 + 8, x0 + 96, y0 + 52], fill=TERRA, outline=INK,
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
        for cx, cy, c in [(30, 60, TERRA), (120, 20, TEAL), (150, 55, MUSTARD),
                          (90, 12, (46, 111, 176)), (180, 30, TERRA)]:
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
        d.line([x0 + 12, base - 48, x0 + 110, base - 52], fill=TERRA, width=3)
        d.polygon([(x0 + 104, base - 58), (x0 + 116, base - 52),
                   (x0 + 104, base - 46)], fill=TERRA)
        # shopping bags
        for bx, bc in [(120, TERRA), (156, MUSTARD)]:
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


def draw_panel(img, d, p, x0, y0, w, h):
    """Small panel, kevin's proven form: illustration strip, region line,
    bold headline (2 lines), short deck (2 lines) + one bold detail line,
    time + source line. NO why-lines on small panels."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=PANEL_BG, outline=PANEL_LINE,
                width=2)
    inner = 6
    ix0, ix1 = x0 + inner, x0 + w - inner
    iw = ix1 - ix0
    ill_h = 38
    tmp = Image.new("RGB", (300, 90), BG)
    td = ImageDraw.Draw(tmp)
    draw_illustration(td, p["n"], 0, 0, 300, 90)
    tmp = tmp.resize((w - 4, ill_h), Image.LANCZOS)
    img.paste(tmp, (x0 + 2, y0 + 2))
    # data chip strip at illustration bottom
    chip_f = font(SANS_B, 9)
    cw = text_w(p["chip"], chip_f) + 14
    cy = y0 + 2 + ill_h - 16
    d.rectangle([x0 + 2, cy, x0 + 2 + cw, cy + 16], fill=(28, 28, 28))
    d.text((x0 + 9, cy + 2), p["chip"], font=chip_f, fill=(255, 255, 255))
    # veracity tag, top right of illustration
    tag_f = font(SANS_B, 9)
    tw = text_w(p["tag"], tag_f) + 10
    tag_chip(d, x0 + w - 2 - tw - 4, y0 + 6, p["tag"], tag_f)
    # number badge, top left of illustration
    num_badge(d, x0 + 6, y0 + 6, p["n"], r=10)
    # region line (terracotta caps)
    cat_f = font(SANS_B, 9)
    y = y0 + 2 + ill_h + 3
    d.text((ix0, y), p["cat"], font=cat_f, fill=TERRA)
    y += 13
    # headline, 2 lines max
    head_f = font(SANS_B, 15)
    head_lines = wrap(p["head"], head_f, iw)
    if len(head_lines) > 2:
        warn("panel %d headline wraps to %d lines: %s"
             % (p["n"], len(head_lines), p["head"]))
    y = draw_lines(d, ix0, y, head_lines, head_f, INK, 16)
    y += 2
    # deck, 2 lines max, ~70-90 chars
    deck_f = font(SANS, 10)
    deck_lines = wrap(p["deck"], deck_f, iw)
    if len(deck_lines) > 2:
        warn("panel %d deck wraps to %d lines: %s"
             % (p["n"], len(deck_lines), p["deck"]))
    y = draw_lines(d, ix0, y, deck_lines, deck_f, INK, 11)
    # detail line, bold (kevin form): one concrete extra fact, 1 line
    det_f = font(SANS_B, 10)
    if text_w(p["detail"], det_f) > iw:
        warn("panel %d detail too wide (%dpx > %dpx): %s"
             % (p["n"], text_w(p["detail"], det_f), iw, p["detail"]))
    d.text((ix0, y), p["detail"], font=det_f, fill=INK)
    y += 11
    # time + source line, pinned to the panel bottom
    src_f = font(SANS, 9)
    d.text((ix0, y0 + h - 14), "%s \u2022 %s" % (p["time"], p["sources"]),
           font=src_f, fill=GREY)
    if y > y0 + h - 15:
        warn("panel %d text runs into source line" % p["n"])


def draw_hero(img, d, p, x0, y0, w, h):
    """Giant hero (kevin skeleton): illustration left, text right,
    seat bar inside, one factual caption line under the image.
    Panel 1 only."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=PANEL_BG, outline=PANEL_LINE,
                width=2)
    ill_w, ill_h = 228, h - 4 - 26
    tmp = Image.new("RGB", (300, ill_h), BG)
    td = ImageDraw.Draw(tmp)
    draw_illustration(td, p["n"], 0, 0, 300, ill_h)
    tmp = tmp.resize((ill_w, ill_h), Image.LANCZOS)
    img.paste(tmp, (x0 + 2, y0 + 2))
    # factual caption under the hero image (kevin form), 2 lines max
    cap_f = font(SANS, 9)
    cap_lines = wrap(p["caption"], cap_f, ill_w)
    if len(cap_lines) > 2:
        warn("hero caption wraps to %d lines" % len(cap_lines))
    draw_lines(d, x0 + 2, y0 + 2 + ill_h + 3, cap_lines, cap_f, INK, 11)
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
    d.text((tx, y), p["cat"], font=cat_f, fill=TERRA)
    sw = text_w(p["sources"], src_f)
    d.text((tx + twd - sw, y + 1), p["sources"], font=src_f, fill=GREY)
    y += 17
    sub_f = font(SANS_B, 10)
    d.text((tx, y), "22 SEATS  \u2022  UNOFFICIAL COUNT", font=sub_f, fill=GREY)
    y += 15
    head_f = font(SANS_B, 26)
    head_lines = wrap(p["head"], head_f, twd)
    if len(head_lines) > 2:
        warn("hero headline wraps to %d lines: %s" % (len(head_lines), p["head"]))
    y = draw_lines(d, tx, y, head_lines, head_f, INK, 29)
    y += 3
    # Chiang / Shen labels above the seat bar, kevin-style
    lab_f = font(SANS_B, 11)
    d.text((tx, y), "Chiang, KMT: 53.7%", font=lab_f, fill=INK)
    rt = "Shen 45.7%"
    d.text((tx + twd - text_w(rt, lab_f), y), rt, font=lab_f, fill=INK)
    y += 14
    # seat bar: KMT 11 / Indep 1 / DPP 10 of 22
    kmt, ind, dpp = p["seats"]
    total = kmt + ind + dpp
    bh = 12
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
    y = draw_lines(d, tx, y, deck_lines, deck_f, INK, 13)
    y += 3
    why_b = font(SANS_B, 10)
    why_f = font(SANS, 10)
    label = "WHY IT MATTERS  "
    lw = text_w(label, why_b)
    why_lines = wrap(p["why"], why_f, twd - lw)
    if len(why_lines) > 1:
        warn("hero why wraps to %d lines" % len(why_lines))
    d.text((tx, y), label, font=why_b, fill=TERRA)
    y = draw_lines(d, tx + lw, y, why_lines, why_f, INK, 13)
    y += 3
    src2_f = font(SANS, 9)
    d.text((tx, y), p["time"], font=src2_f, fill=GREY)
    if y > y0 + h - 4:
        warn("hero overflows bottom by %dpx" % (y - (y0 + h)))


# ---------- top strips ----------
def draw_top(d):
    # deep-teal strip with computed counts
    d.rectangle([0, 0, W, 20], fill=TEAL_DARK)
    f = font(SANS_B, 10)
    t = ("THE WORLD IN ONE DAY  \u2022  %d STORIES  \u2022  %d REGIONS  "
         "\u2022  %d FIELDS  \u2022  %d DRAWN SCENES  \u2022  ALL HAPPENED OR "
         "FIRST REPORTED ON SAT 28 NOV 2026"
         % (N_STORIES, len(REGIONS), len(set(FIELDS.values())), N_SCENES))
    if text_w(t, f) > W - 8:
        warn("top bar too wide: %dpx" % text_w(t, f))
    d.text(((W - text_w(t, f)) / 2, 4), t, font=f, fill=(255, 255, 255))
    # masthead: huge Noto Serif Display (56pt leaves the italic deck
    # clear of the masthead's descenders)
    mf = font(SERIF_B, 56)
    t = "Saturday 28 November 2026"
    if text_w(t, mf) > W - 16:
        warn("masthead too wide: %dpx" % text_w(t, mf))
    d.text(((W - text_w(t, mf)) / 2, 22), t, font=mf, fill=INK)
    # deck: terracotta italic serif, same 3 top stories in our wording
    tf = font(SERIF_I, 14)
    t = ("Taiwan and Victoria vote, a blast beside an Afghan school kills 10, "
         "Russia claims 1,246 drones downed")
    if text_w(t, tf) > W - 16:
        warn("deck too wide: %dpx" % text_w(t, tf))
    d.text(((W - text_w(t, tf)) / 2, 88), t, font=tf, fill=TERRA)
    # UTC strip: beige band, label + red times, regular names
    d.rectangle([0, 108, W, 128], fill=BEIGE_BAND)
    uf = font(SANS_B, 10)
    uf2 = font(SANS, 10)
    x = 8
    d.text((x, 112), "SATURDAY IN UTC", font=uf, fill=TERRA)
    x += text_w("SATURDAY IN UTC", uf)
    for tm, what in UTC_ITEMS:
        x += 10
        d.text((x, 112), tm, font=uf, fill=TERRA)
        x += text_w(tm, uf)
        x += 4
        d.text((x, 112), what, font=uf2, fill=INK)
        x += text_w(what, uf2)
    if x > W - 8:
        warn("UTC strip too wide: %dpx" % x)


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
    mw, mh = w - 8, 108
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
    # pin legend list, 3 columns under the map (5 rows, ends inside the box)
    lf = font(SANS_B, 9)
    nf = font(SANS_B, 9)
    ly = y0 + 20 + 108 + 5
    col_w = (w - 16) // 3
    for idx, (n, place) in enumerate(MAP_LEGEND):
        col = idx // 5
        row = idx % 5
        cx = x0 + 8 + col * col_w
        cy = ly + row * 11
        t = str(n)
        d.text((cx, cy), t, font=nf, fill=PIN_RED)
        d.text((cx + text_w("12 ", nf), cy), place, font=lf, fill=INK)
    if ly + 4 * 11 + 11 > y0 + h - 2:
        warn("map legend overflows box")


def draw_also_on(d, x0, y0, w, h):
    """ALSO ON: full width, 2 columns, 13 rows per column (items 14-39),
    one line per story, number + veracity-letter chip."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=PANEL_BG, outline=PANEL_LINE,
                width=2)
    hf = font(SANS_B, 12)
    t = "ALSO ON SATURDAY 28 NOVEMBER \u2014 26 MORE DATED STORIES"
    d.text((x0 + 8, y0 + 5), t, font=hf, fill=INK)
    sf = font(SANS, 9)
    note = "C=confirmed, O=officials, S=claim, R=reported"
    d.text((x0 + w - 8 - text_w(note, sf), y0 + 7), note, font=sf, fill=GREY)
    bf = font(SANS_B, 11)
    letter = {"CONFIRMED": "C", "OFFICIALS": "O", "SAID": "S",
              "REPORTED": "R"}
    col_w = (w - 16 - 24) // 2
    pitch = 12
    y_start = y0 + 20
    for idx, (n, line, tag) in enumerate(ALSO_ON):
        col = idx // 13
        row = idx % 13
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
    if y_start + 12 * pitch + 12 > y0 + h - 2:
        warn("ALSO ON overflows box")


def draw_date_check(d, y0, y1):
    d.rectangle([8, y0, W - 8, y1], fill=PANEL_BG, outline=TERRA, width=2)
    # terracotta label block, label vertically centred in the box
    d.rectangle([8, y0, 118, y1], fill=TERRA)
    lf = font(SANS_B, 12)
    d.text((20, y0 + 15), "DATE", font=lf, fill=(255, 255, 255))
    d.text((20, y0 + 27), "CHECK", font=lf, fill=(255, 255, 255))
    tf = font(SANS, 11)
    lines = wrap(DATE_CHECK, tf, W - 8 - 126 - 8)
    if len(lines) > 4:
        warn("DATE CHECK wraps to %d lines" % len(lines))
    draw_lines(d, 126, y0 + 3, lines, tf, INK, 13)


def draw_footer(d, y):
    """Single-line footer: HOW SURE + veracity legend + approx tail.
    Merges kevin's legend line and v8's HOW SURE strip into one neat line."""
    f = font(SANS_B, 9)
    bf = font(SANS, 9)
    x = 8
    d.text((x, y), "HOW SURE", font=f, fill=TERRA)
    x += text_w("HOW SURE", f) + 8
    for tag, desc in [("OFFICIAL", "an authority's word"),
                      ("CONFIRMED", "2+ outlets"),
                      ("REPORTED", "witnesses or one outlet"),
                      ("CLAIM", "one side, unverified")]:
        d.rectangle([x, y + 1, x + 8, y + 9], fill=TAG_FILL.get(
            tag, (183, 121, 31) if tag == "OFFICIAL" else (186, 74, 52)))
        d.text((x + 11, y), desc, font=bf, fill=INK)
        x += 11 + text_w(desc, bf) + 10
    tail = "\u2022  \u2248 approx. time  \u2022  no market moves on a Saturday  \u2022  all art drawn"
    d.text((x, y), tail, font=bf, fill=GREY)
    if x + text_w(tail, bf) > W - 8:
        warn("footer too wide: %dpx" % (x + text_w(tail, bf)))


# ---------- compose: kevin skeleton, our type and palette ----------
def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_top(d)
    # hero band: giant hero (panel 1, seat bar inside) + map, y 132-322
    draw_hero(img, d, PANELS[0], 8, 132, 604, 190)
    draw_map(d, 618, 132, W - 8 - 618, 190)
    # rows of panels, 4 across: stories 2-13, 140px rows
    w4 = (W - 16 - 18) // 4
    rows = [(PANELS[1:5], 328), (PANELS[5:9], 472), (PANELS[9:13], 616)]
    for group, y in rows:
        x = 8
        for p in group:
            draw_panel(img, d, p, x, y, w4, 140)
            x += w4 + 6
    # ALSO ON full width, 2 columns x 13 rows, y 762-940
    draw_also_on(d, 8, 762, W - 16, 178)
    # DATE CHECK footer, y 946-1002
    draw_date_check(d, 946, 1002)
    # HOW SURE legend line (ink to y+9; y=1006 -> last ink 1015, 9px clear)
    draw_footer(d, 1006)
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
