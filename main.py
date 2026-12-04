#!/usr/bin/env python3
"""The World Today - Friday 4 December 2026 in one image.

Draws a 1024x1024 newspaper-style broadsheet summarising the day's
world news: masthead, three hero stories, a world map with markers,
twelve illustrated cards, region headline lists, a UTC timeline and a
footer with a date check. Standard library plus Pillow for raster
output; no network access at runtime; deterministic output.
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024
DATE_STR = "Friday 4 December 2026"
SLUG = "news-image-20261204"

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)
PAPER_DARK = (238, 232, 219)
INK = (20, 33, 61)
INK_SOFT = (58, 66, 84)
RULE = (20, 33, 61)
RED = (163, 51, 39)
GOLD = (176, 132, 26)
WHITE = (255, 255, 255)
SEA = (214, 226, 232)
LAND = (74, 96, 110)
MAP_DOT = (196, 208, 214)

SECTION_COLORS = {
    "North America": (29, 78, 137),
    "Latin America": (179, 84, 30),
    "Europe West": (46, 107, 79),
    "Europe East & Ukraine": (122, 59, 110),
    "Middle East": (163, 51, 39),
    "Africa": (138, 109, 27),
    "Asia": (15, 118, 110),
    "Markets & Business": (51, 65, 85),
    "Tech, Science & Climate": (91, 33, 182),
}


def tint(color, frac):
    """Mix a section colour toward the paper for a light card tint."""
    return tuple(int(color[i] + (PAPER[i] - color[i]) * frac) for i in range(3))


# ---------------------------------------------------------------- stories
# kind: "hero" | "ill" (illustrated card) | "list" (headline list)
# lat/lon only where the story has a place worth marking on the map.
STORIES = [
    # --- heroes ---
    dict(kind="hero", region="Europe East & Ukraine",
         head="Russian strike hits Kyiv mall — 4 killed",
         body="Third straight day of daytime attacks; 33 civilians killed "
              "in three days; German embassy damaged.",
         src="AP · BBC", icon="blast", lat=50.45, lon=30.52),
    dict(kind="hero", region="Middle East",
         head="US 'kicking hell out of Iran' as blockade bites",
         body="Trump hails the blockade; Iran says more tankers hit mines "
              "off Hormuz.",
         src="Al Jazeera", icon="ship", lat=26.6, lon=56.3),
    dict(kind="hero", region="Markets & Business",
         head="Bitcoin plunges 14% to a two-year low",
         body="Bitcoin falls to about $51,500 on quantum-encryption fears.",
         src="Al Jazeera · CNBC", icon="coin"),
    # --- illustrated cards ---
    dict(kind="ill", region="North America",
         head="Nvidia chief: AI chips were smuggled to China",
         body="Senate grills Huang on chips smuggled to China and on affairs.",
         src="BBC", icon="chip", lat=38.9, lon=-77.04),
    dict(kind="ill", region="Europe West",
         head="Norway ousts Nobel Peace Prize chair",
         body="Frydnes denied a second term — a first in the prize's 125 years.",
         src="SCMP · BBC", icon="medal", lat=59.91, lon=10.75),
    dict(kind="ill", region="Middle East",
         head="Storm floods Gaza tents; hospitals swamped",
         body="Winter rain floods camps; a boy, 5, drowns; 500 troops due in 60 days.",
         src="Al Jazeera", icon="storm", lat=31.5, lon=34.47),
    dict(kind="ill", region="Middle East",
         head="Eisenkot on cusp of new Israel government",
         body="Coalition hinges on two rabbis ahead of a Sunday deadline.",
         src="SCMP · AP", icon="parliament", lat=31.77, lon=35.21),
    dict(kind="ill", region="Asia",
         head="Kim and Xi pledge closer ties in Beijing",
         body="Kim's first state visit to China; talks give Pyongyang 'greater leverage'.",
         src="BBC", icon="flags", lat=39.9, lon=116.4),
    dict(kind="ill", region="Tech, Science & Climate",
         head="Strongest El Nino on record to persist",
         body="UN warns the record event runs into next year, pushing global heat higher.",
         src="UN · BBC", icon="sun", lat=0.0, lon=-140.0),
    dict(kind="ill", region="Asia",
         head="Modi's parliament bills cleared",
         body="Women's reservation and delimitation bills pass the Rajya Sabha 177-65.",
         src="Edex Live · BBC", icon="parliament", lat=28.6, lon=77.2),
    dict(kind="ill", region="Africa",
         head="100+ feared dead in migrant boat tragedy",
         body="Overcrowded boat runs aground off Mauritania; Senegalese families mourn.",
         src="BBC", icon="boat", lat=14.69, lon=-17.45),
    dict(kind="ill", region="North America",
         head="Carney drops Canada's 2030 climate target",
         body="PM drops the target as his major-projects bill advances.",
         src="BBC", icon="leaf", lat=45.42, lon=-75.7),
    dict(kind="ill", region="Middle East",
         head="Houthi missile intercepted over Riyadh",
         body="Four injured by debris; Syria says a naval chief died in a Saudi exercise.",
         src="Qatar Tribune · BBC", icon="shield", lat=24.71, lon=46.68),
    dict(kind="ill", region="Africa",
         head="Ethiopia backs Abiy for president",
         body="Ruling party backs plans for PM Abiy Ahmed to become president.",
         src="BBC", icon="star", lat=9.0, lon=38.75),
    dict(kind="ill", region="Europe West",
         head="Milan-Cortina flame lit in Athens",
         body="Flame received at the Panathenaic Stadium; 63-day relay begins.",
         src="UNN · Reuters", icon="flame", lat=37.98, lon=23.73),
    # --- headline list ---
    dict(kind="list", region="North America",
         head="US Supreme Court split over assault-rifle bans", src="BBC"),
    dict(kind="list", region="North America",
         head="Fort Hood attacker faces firing-squad execution Saturday",
         src="BBC"),
    dict(kind="list", region="North America",
         head="Trump denies plan to sack defence chief Hegseth", src="SCMP"),
    dict(kind="list", region="Latin America",
         head="Venezuela's Gonzalez to return from exile after 2 years",
         src="SCMP"),
    dict(kind="list", region="Latin America",
         head="Paraguay ex-first lady charged over bank collapse", src="BBC"),
    dict(kind="list", region="Latin America",
         head="Bolivia ex-army chief guilty of 2024 uprising", src="BBC"),
    dict(kind="list", region="Latin America",
         head="Chile frees French athletes held over geoglyph stunt", src="BBC"),
    dict(kind="list", region="Latin America",
         head="Argentina poverty rises to 43.4% in Q3", src="OneTurn"),
    dict(kind="list", region="Europe West",
         head="EU accuses Meta of failing users on scam ads", src="SCMP"),
    dict(kind="list", region="Europe West",
         head="Netherlands, Spain, Ireland to boycott Eurovision 2026",
         src="UNN · Reuters"),
    dict(kind="list", region="Europe West",
         head="Germany passes new military-service law", src="UNN · Reuters"),
    dict(kind="list", region="Europe East & Ukraine",
         head="UN: 91 nations demand return of Ukrainian children",
         src="Al Jazeera"),
    dict(kind="list", region="Europe East & Ukraine",
         head="39 Ukrainian drones enter Estonia's airspace",
         src="Qatar Tribune"),
    dict(kind="list", region="Middle East",
         head="EU force boards suspected Russian 'shadow fleet' ship",
         src="BBC"),
    dict(kind="list", region="Middle East",
         head="UNESCO lists Jerusalem bagel as Palestinian heritage",
         src="Qatar Tribune"),
    dict(kind="list", region="Africa",
         head="122 bodies found in Cape Town funeral-parlour fraud probe",
         src="BBC"),
    dict(kind="list", region="Africa",
         head="Botswana probes deaths of 40+ elephants", src="BBC"),
    dict(kind="list", region="Asia",
         head="Nepal declares nearly 4,000 flood victims dead", src="OneTurn"),
    dict(kind="list", region="Asia",
         head="China moves to regulate human-robot relationships", src="BBC"),
    dict(kind="list", region="Markets & Business",
         head="Billionaires top 3,000; wealth nears $20 trillion", src="SCMP"),
    dict(kind="list", region="Markets & Business",
         head="Oil rises: Brent $63.02, WTI $59.36", src="UNN · Reuters"),
    dict(kind="list", region="Markets & Business",
         head="Yen nears 160 per dollar; US yields top 5%", src="OneTurn"),
    dict(kind="list", region="Tech, Science & Climate",
         head="Anthropic to open AI lab in India in early 2027",
         src="Edex Live"),
    dict(kind="list", region="Tech, Science & Climate",
         head="Tech firms urge urgent upgrade to stronger encryption",
         src="BBC"),
]

# Regions in display order; sections with 0-1 stories are merged away.
REGION_ORDER = [
    "North America", "Latin America", "Europe West",
    "Europe East & Ukraine", "Middle East", "Africa", "Asia",
    "Markets & Business", "Tech, Science & Climate",
]

TIMELINE = [
    ("12:53", "China moves to regulate human-robot ties"),
    ("13:10", "Syria naval chief killed during Saudi exercise"),
    ("15:35", "Huang tells Senate: Nvidia chips smuggled to China"),
    ("16:01", "Carney drops Canada's 2030 climate target"),
    ("16:21", "Russian strike hits Kyiv shopping mall"),
    ("17:25", "500 troops to deploy to Gaza within 60 days"),
    ("19:15", "Bitcoin -13.7% at $51,500 in New York"),
    ("00:07", "4 Dec: Bitcoin steadies near $52,900 (Finnhub)"),
]

SOURCES = ("AP, BBC, Reuters, Al Jazeera, SCMP, Qatar Tribune, "
           "Edex Live, UNN, OneTurn, Finnhub")


# ---------------------------------------------------------------- fonts
def load_fonts(base):
    """Bundled fonts first, system fonts as fallback, PIL default last."""
    def try_font(names, size):
        for path in names:
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
        return ImageFont.load_default()

    fdir = os.path.join(base, "fonts")
    serif = os.path.join(fdir, "DejaVuSerif-Bold.ttf")
    serif_r = os.path.join(fdir, "DejaVuSerif.ttf")
    sans = os.path.join(fdir, "DejaVuSans.ttf")
    sans_b = os.path.join(fdir, "DejaVuSans-Bold.ttf")
    sys_serif = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
    sys_sans = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    sys_sans_b = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    return {
        "mast": try_font([serif, sys_serif], 46),
        "date": try_font([serif, sys_serif], 20),
        "hero_head": try_font([serif, sys_serif], 25),
        "hero_head2": try_font([serif, sys_serif], 19),
        "hero_head3": try_font([serif, sys_serif], 18),
        "card_head": try_font([sans_b, sys_sans_b], 14),
        "body": try_font([sans, sys_sans], 12),
        "body_sm": try_font([sans, sys_sans], 11),
        "hero_body": try_font([sans, sys_sans], 13),
        "bar": try_font([sans_b, sys_sans_b], 12),
        "kicker": try_font([sans_b, sys_sans_b], 10),
        "src": try_font([sans, sys_sans], 10),
        "list": try_font([sans, sys_sans], 11),
        "list_b": try_font([sans_b, sys_sans_b], 11),
        "time": try_font([sans_b, sys_sans_b], 12),
        "foot": try_font([sans, sys_sans], 10),
        "map_lab": try_font([sans_b, sys_sans_b], 9),
    }


def font_height(font):
    """Real glyph height; used for the mandatory line-pitch check."""
    box = font.getbbox("Ay")
    return box[3] - box[1]


def wrap(text, font, width, max_lines=None):
    """Greedy word wrap; truncates with an ellipsis past max_lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if font.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and font.getlength(lines[-1] + "...") > width:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + "..."
    return lines


def draw_lines(draw, lines, x, y, font, fill, pitch):
    """Draw wrapped lines; assert pitch clears the font height x1.15."""
    assert pitch >= font_height(font) * 1.15, "line pitch too tight"
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += pitch
    return y


def ellipsize(text, font, width):
    while text and font.getlength(text) > width:
        text = text[:-1]
    return text

# ---------------------------------------------------------------- icons
def icon_blast(d, x, y, s):
    d.polygon([(x + s * .5, y), (x + s * .62, y + s * .34),
               (x + s, y + s * .3), (x + s * .7, y + s * .55),
               (x + s * .85, y + s), (x + s * .5, y + s * .78),
               (x + s * .15, y + s), (x + s * .3, y + s * .55),
               (x, y + s * .3), (x + s * .38, y + s * .34)],
              fill=(232, 126, 32))
    d.ellipse([x + s * .34, y + s * .36, x + s * .66, y + s * .66],
              fill=(250, 205, 80))


def icon_ship(d, x, y, s):
    d.rectangle([x, y + s * .62, x + s, y + s * .72], fill=(58, 66, 84))
    d.polygon([(x + s * .05, y + s * .72), (x + s * .95, y + s * .72),
               (x + s * .8, y + s * .95), (x + s * .2, y + s * .95)],
              fill=(29, 78, 137))
    d.rectangle([x + s * .2, y + s * .3, x + s * .38, y + s * .62],
                fill=(163, 51, 39))
    d.rectangle([x + s * .42, y + s * .42, x + s * .6, y + s * .62],
                fill=(176, 132, 26))
    d.rectangle([x + s * .64, y + s * .2, x + s * .8, y + s * .62],
                fill=(46, 107, 79))
    for cx in (x + s * .12, x + s * .5, x + s * .88):
        d.ellipse([cx - 2, y + s * .05, cx + 2, y + s * .09],
                  fill=(20, 33, 61))


def icon_coin(d, x, y, s):
    d.ellipse([x + s * .08, y + s * .08, x + s * .92, y + s * .92],
              fill=(232, 178, 44), outline=(140, 100, 10), width=2)
    d.ellipse([x + s * .2, y + s * .2, x + s * .8, y + s * .8],
              outline=(140, 100, 10), width=1)
    d.text((x + s * .36, y + s * .26), "B", fill=(140, 100, 10))
    d.line([(x, y + s * .3), (x + s * .35, y + s * .5),
            (x + s * .55, y + s * .38), (x + s, y + s * .75)],
           fill=(163, 51, 39), width=3)
    d.polygon([(x + s * .82, y + s * .68), (x + s, y + s * .68),
               (x + s * .98, y + s * .86)], fill=(163, 51, 39))


def icon_chip(d, x, y, s):
    d.rectangle([x + s * .2, y + s * .2, x + s * .8, y + s * .8],
                fill=(20, 33, 61))
    d.rectangle([x + s * .36, y + s * .36, x + s * .64, y + s * .64],
                outline=(250, 205, 80), width=2)
    for i in range(3):
        t = y + s * (.28 + i * .22)
        d.line([(x, t), (x + s * .2, t)], fill=(20, 33, 61), width=2)
        d.line([(x + s * .8, t), (x + s, t)], fill=(20, 33, 61), width=2)
        t2 = x + s * (.28 + i * .22)
        d.line([(t2, y), (t2, y + s * .2)], fill=(20, 33, 61), width=2)
        d.line([(t2, y + s * .8), (t2, y + s)], fill=(20, 33, 61), width=2)


def icon_medal(d, x, y, s):
    d.polygon([(x + s * .3, y + s * .05), (x + s * .5, y + s * .5),
               (x + s * .7, y + s * .05), (x + s * .85, y + s * .15),
               (x + s * .62, y + s * .55), (x + s * .38, y + s * .55),
               (x + s * .15, y + s * .15)], fill=(163, 51, 39))
    d.ellipse([x + s * .2, y + s * .5, x + s * .8, y + s],
              fill=(232, 178, 44), outline=(140, 100, 10), width=2)
    d.text((x + s * .42, y + s * .62), "*", fill=(140, 100, 10))


def icon_storm(d, x, y, s):
    d.ellipse([x + s * .08, y + s * .2, x + s * .45, y + s * .55],
              fill=(90, 100, 115))
    d.ellipse([x + s * .35, y + s * .08, x + s * .75, y + s * .5],
              fill=(110, 120, 135))
    d.ellipse([x + s * .6, y + s * .25, x + s * .95, y + s * .55],
              fill=(90, 100, 115))
    for i in range(3):
        xx = x + s * (.25 + i * .25)
        d.line([(xx, y + s * .62), (xx - 3, y + s * .82)],
               fill=(29, 78, 137), width=2)
    d.arc([x, y + s * .8, x + s * .5, y + s * 1.05], 180, 360,
          fill=(29, 78, 137), width=2)
    d.arc([x + s * .5, y + s * .8, x + s, y + s * 1.05], 180, 360,
          fill=(29, 78, 137), width=2)


def icon_parliament(d, x, y, s):
    d.polygon([(x + s * .5, y + s * .05), (x + s * .85, y + s * .3),
               (x + s * .15, y + s * .3)], fill=(122, 59, 110))
    d.rectangle([x + s * .12, y + s * .3, x + s * .88, y + s * .38],
                fill=(122, 59, 110))
    for i in range(4):
        cx = x + s * (.22 + i * .19)
        d.rectangle([cx - 3, y + s * .42, cx + 3, y + s * .78],
                    fill=(122, 59, 110))
    d.rectangle([x + s * .08, y + s * .78, x + s * .92, y + s * .9],
                fill=(122, 59, 110))


def icon_flags(d, x, y, s):
    d.line([(x + s * .28, y + s * .1), (x + s * .28, y + s * .95)],
           fill=(20, 33, 61), width=2)
    d.line([(x + s * .72, y + s * .1), (x + s * .72, y + s * .95)],
           fill=(20, 33, 61), width=2)
    d.polygon([(x + s * .28, y + s * .1), (x + s * .68, y + s * .22),
               (x + s * .28, y + s * .36)], fill=(163, 51, 39))
    d.polygon([(x + s * .72, y + s * .1), (x + s * .32, y + s * .22),
               (x + s * .72, y + s * .36)], fill=(232, 178, 44))


def icon_sun(d, x, y, s):
    cx, cy, r = x + s * .5, y + s * .38, s * .24
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(232, 126, 32))
    for i in range(8):
        import math
        a = i * math.pi / 4
        d.line([(cx + (r + 2) * math.cos(a), cy + (r + 2) * math.sin(a)),
                (cx + (r + 7) * math.cos(a), cy + (r + 7) * math.sin(a))],
               fill=(232, 126, 32), width=2)
    d.arc([x, y + s * .68, x + s * .5, y + s * .95], 180, 360,
          fill=(29, 78, 137), width=2)
    d.arc([x + s * .5, y + s * .68, x + s, y + s * .95], 180, 360,
          fill=(29, 78, 137), width=2)


def icon_boat(d, x, y, s):
    d.polygon([(x + s * .12, y + s * .62), (x + s * .88, y + s * .62),
               (x + s * .75, y + s * .85), (x + s * .25, y + s * .85)],
              fill=(122, 59, 110))
    d.line([(x + s * .5, y + s * .08), (x + s * .5, y + s * .6)],
           fill=(20, 33, 61), width=2)
    d.polygon([(x + s * .5, y + s * .1), (x + s * .5, y + s * .55),
               (x + s * .82, y + s * .55)], fill=(247, 243, 234),
              outline=(20, 33, 61))
    d.arc([x, y + s * .82, x + s * .5, y + s * 1.05], 180, 360,
          fill=(29, 78, 137), width=2)
    d.arc([x + s * .5, y + s * .82, x + s, y + s * 1.05], 180, 360,
          fill=(29, 78, 137), width=2)


def icon_leaf(d, x, y, s):
    d.polygon([(x + s * .5, y + s * .02), (x + s * .95, y + s * .55),
               (x + s * .5, y + s * .98), (x + s * .05, y + s * .55)],
              fill=(46, 107, 79))
    d.line([(x + s * .5, y + s * .08), (x + s * .5, y + s * .92)],
           fill=(247, 243, 234), width=2)


def icon_shield(d, x, y, s):
    d.polygon([(x + s * .08, y + s * .12), (x + s * .92, y + s * .12),
               (x + s * .92, y + s * .5), (x + s * .5, y + s * .95),
               (x + s * .08, y + s * .5)], fill=(29, 78, 137))
    d.polygon([(x + s * .22, y + s * .22), (x + s * .78, y + s * .22),
               (x + s * .78, y + s * .48), (x + s * .5, y + s * .78),
               (x + s * .22, y + s * .48)], fill=(247, 243, 234))
    d.line([(x + s * .2, y + s * .3), (x + s * .8, y + s * .05)],
           fill=(163, 51, 39), width=3)


def icon_star(d, x, y, s):
    pts = []
    import math
    cx, cy = x + s * .5, y + s * .52
    for i in range(10):
        r = s * .46 if i % 2 == 0 else s * .19
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=(232, 178, 44), outline=(140, 100, 10))
    d.ellipse([x + s * .05, y + s * .05, x + s * .95, y + s * .95],
              outline=(140, 100, 10), width=2)


def icon_flame(d, x, y, s):
    d.polygon([(x + s * .5, y + s * .02), (x + s * .78, y + s * .4),
               (x + s * .62, y + s * .42), (x + s * .72, y + s * .62),
               (x + s * .5, y + s * .85), (x + s * .28, y + s * .62),
               (x + s * .38, y + s * .42), (x + s * .22, y + s * .4)],
              fill=(232, 126, 32))
    d.polygon([(x + s * .5, y + s * .45), (x + s * .64, y + s * .62),
               (x + s * .5, y + s * .78), (x + s * .36, y + s * .62)],
              fill=(250, 205, 80))
    d.rectangle([x + s * .42, y + s * .85, x + s * .58, y + s * .98],
                fill=(122, 59, 110))


ICONS = {
    "blast": icon_blast, "ship": icon_ship, "coin": icon_coin,
    "chip": icon_chip, "medal": icon_medal, "storm": icon_storm,
    "parliament": icon_parliament, "flags": icon_flags, "sun": icon_sun,
    "boat": icon_boat, "leaf": icon_leaf, "shield": icon_shield,
    "star": icon_star, "flame": icon_flame,
}


def draw_icon(draw, name, x, y, size):
    fn = ICONS.get(name)
    if fn:
        fn(draw, x, y, size)


# ---------------------------------------------------------------- map
def load_map(base):
    """Read the 108x45 land bitmap; fall back to an empty sea."""
    path = os.path.join(base, "worldmap.txt")
    rows = []
    try:
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                rows.append(line.rstrip("\n"))
    except OSError:
        rows = []
    rows = [r[:108].ljust(108, ".") for r in rows[:45]]
    while len(rows) < 45:
        rows.append("." * 108)
    return rows


def map_xy(lon, lat):
    col = int((lon + 180) * 0.3)
    row = int((90 - lat) * 0.3)
    return max(0, min(107, col)), max(0, min(44, row))


def draw_map(draw, rows, x0, y0, fonts):
    pitch = 3
    for r, line in enumerate(rows):
        for c, ch in enumerate(line):
            if ch == "#":
                draw.rectangle([x0 + c * pitch, y0 + r * pitch,
                                x0 + c * pitch + 1, y0 + r * pitch + 1],
                               fill=LAND)
            elif (r % 3 == 0 and c % 3 == 0):
                draw.point((x0 + c * pitch, y0 + r * pitch), fill=MAP_DOT)
    # markers
    labelled = [("KYIV", 50.45, 30.52), ("HORMUZ", 26.6, 56.3),
                ("GAZA", 31.5, 34.47), ("JERUSALEM", 31.77, 35.21),
                ("BEIJING", 39.9, 116.4)]
    others = [(s["lat"], s["lon"]) for s in STORIES
              if s.get("lat") is not None and s.get("lon") is not None]
    for lat, lon in others:
        c, r = map_xy(lon, lat)
        px, py = x0 + c * pitch + 1, y0 + r * pitch + 1
        draw.ellipse([px - 3, py - 3, px + 3, py + 3],
                     outline=WHITE, width=1)
        draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
    font = fonts["map_lab"]

    def label(px, py, text, dx, dy):
        """Label with a paper halo so it stays legible over land."""
        tw = font.getlength(text)
        tx, ty = px + dx, py + dy
        draw.rectangle([tx - 2, ty - 1, tx + tw + 2, ty + 9], fill=PAPER)
        draw.text((tx, ty), text, font=font, fill=INK)

    # Gaza and Jerusalem share a cell: fan their labels out with leaders.
    gx, gy = x0 + map_xy(34.47, 31.5)[0] * pitch + 1, \
        y0 + map_xy(34.47, 31.5)[1] * pitch + 1
    draw.line([(gx, gy), (gx - 34, gy - 16)], fill=INK, width=1)
    label(gx, gy, "GAZA", -66, -26)
    draw.line([(gx, gy), (gx - 40, gy + 8)], fill=INK, width=1)
    label(gx, gy, "JERUSALEM", -92, 10)
    for lab, lat, lon in labelled:
        if lab in ("GAZA", "JERUSALEM"):
            continue
        c, r = map_xy(lon, lat)
        px, py = x0 + c * pitch + 1, y0 + r * pitch + 1
        if lab == "HORMUZ":
            draw.line([(px, py), (px + 6, py + 14)], fill=INK, width=1)
            label(px, py, lab, 8, 12)
        elif lab == "KYIV":
            draw.line([(px, py), (px - 8, py - 12)], fill=INK, width=1)
            label(px, py, lab, -40, -22)
        else:  # BEIJING, up and to the right
            draw.line([(px, py), (px + 8, py - 10)], fill=INK, width=1)
            label(px, py, lab, 10, -20)


# ---------------------------------------------------------------- layout
MX = 16                      # side margin
CW = W - 2 * MX              # content width


def section_bar(draw, x, y, w, name, fonts):
    color = SECTION_COLORS.get(name, INK)
    draw.rectangle([x, y, x + w, y + 15], fill=color)
    draw.text((x + 6, y + 2), name.upper(), font=fonts["bar"], fill=WHITE)
    return y + 15


def build_image(base):
    fonts = load_fonts(base)
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # deterministic paper speckle
    for i in range(0, W, 7):
        for j in range(0, H, 11):
            if (i * 31 + j * 17) % 97 == 0:
                d.point((i, j), fill=PAPER_DARK)

    y = 10
    # ---- masthead ----
    d.text((MX, y), "THE WORLD TODAY", font=fonts["mast"], fill=INK)
    date_w = fonts["date"].getlength(DATE_STR)
    d.text((W - MX - date_w, y + 8), DATE_STR, font=fonts["date"], fill=RED)
    d.text((W - MX - date_w, y + 34), "FRIDAY EDITION",
           font=fonts["kicker"], fill=INK_SOFT)
    y += 48
    d.line([(MX, y), (W - MX, y)], fill=RULE, width=3)
    y += 6
    sub = ("%d SOURCED STORIES  ·  UTC TIMELINE  ·  WORLD MAP  ·  "
           "ALL STORIES FIRST REPORTED 4 DEC 2026 IN AT LEAST ONE TIME ZONE"
           % len(STORIES))
    d.text((MX, y), sub, font=fonts["kicker"], fill=INK_SOFT)
    y += 14
    d.line([(MX, y), (W - MX, y)], fill=RULE, width=1)
    y += 6  # y = 84

    # ---- heroes (defensive: any count from 0 to 3) ----
    heroes = [s for s in STORIES if s["kind"] == "hero"][:3]
    hero_h = 140
    gap = 6
    left_w = 500
    right_w = CW - left_w - gap
    hx, hy = MX, y
    if not heroes:
        d.rectangle([hx, hy, hx + CW, hy + hero_h], outline=INK, width=1)
        d.text((hx + 10, hy + hero_h // 2 - 8),
               "No top story filed yet today.", font=fonts["body"],
               fill=INK_SOFT)
    else:
        # left hero
        s = heroes[0]
        col = SECTION_COLORS[s["region"]]
        d.rectangle([hx, hy, hx + left_w, hy + hero_h],
                    fill=tint(col, 0.88), outline=col, width=2)
        d.text((hx + 10, hy + 6), "TOP STORY — " + s["region"].upper(),
               font=fonts["kicker"], fill=col)
        head_lines = wrap(s["head"], fonts["hero_head"], left_w - 20, 2)
        yy = draw_lines(d, head_lines, hx + 10, hy + 20, fonts["hero_head"],
                        INK, 29)
        body_lines = wrap(s["body"], fonts["hero_body"], left_w - 64, 2)
        yy = draw_lines(d, body_lines, hx + 10, yy + 2, fonts["hero_body"],
                        INK_SOFT, 16)
        d.text((hx + 10, hy + hero_h - 16), "Source: " + s["src"],
               font=fonts["src"], fill=INK_SOFT)
        draw_icon(d, s["icon"], hx + left_w - 52, hy + hero_h - 52, 40)
    # right heroes stacked: headline (2 lines) + one body line, source
    # appended to the body line, so nothing can collide.
    rx = hx + left_w + gap
    rh = (hero_h - gap) // 2
    for i in range(2):
        ry = hy + i * (rh + gap)
        if i >= len(heroes) - 1:
            if heroes:
                d.rectangle([rx, ry, rx + right_w, ry + rh],
                            outline=INK_SOFT, width=1)
            continue
        s = heroes[1 + i]
        col = SECTION_COLORS[s["region"]]
        d.rectangle([rx, ry, rx + right_w, ry + rh], fill=tint(col, 0.88),
                    outline=col, width=2)
        d.text((rx + 10, ry + 4), s["region"].upper(),
               font=fonts["kicker"], fill=col)
        head_lines = wrap(s["head"], fonts["hero_head3"], right_w - 58, 2)
        yy = draw_lines(d, head_lines, rx + 10, ry + 17,
                        fonts["hero_head3"], INK, 20)
        body_line = ellipsize(s["body"] + "  [" + s["src"] + "]",
                              fonts["body_sm"], right_w - 20)
        d.text((rx + 10, ry + rh - 14), body_line, font=fonts["body_sm"],
               fill=INK_SOFT)
        draw_icon(d, s["icon"], rx + right_w - 42, ry + 4, 32)
    y += hero_h + 6  # y = 230

    # ---- map + timeline ----
    map_rows = load_map(base)
    map_w, map_h = 108 * 3, 45 * 3
    d.text((MX, y), "WHERE THE NEWS IS — 14 PLACES MARKED",
           font=fonts["kicker"], fill=INK)
    ty = y
    tx = MX + map_w + 16
    tw = W - MX - tx
    d.text((tx, ty), "UTC TIMELINE — AS REPORTED IN FRIDAY'S EDITIONS",
           font=fonts["kicker"], fill=INK)
    d.text((tx, ty + 12),
           "Times UTC. 3 Dec evening UTC = 4 Dec in Asia-Pacific.",
           font=fonts["src"], fill=INK_SOFT)
    tyy = ty + 28
    for t, text in TIMELINE:
        d.text((tx, tyy), t, font=fonts["time"], fill=RED)
        line = ellipsize(text, fonts["body"], tw - 48)
        d.text((tx + 46, tyy), line, font=fonts["body"], fill=INK)
        tyy += 15
    draw_map(d, map_rows, MX, y + 10, fonts)
    y += 10 + map_h + 6  # y = 381

    # ---- illustrated cards: 4 cols x 3 rows ----
    cards = [s for s in STORIES if s["kind"] == "ill"]
    card_w = (CW - 3 * gap) // 4
    card_h = 96
    for row in range(3):
        for col_i in range(4):
            idx = row * 4 + col_i
            if idx >= len(cards):
                break
            s = cards[idx]
            cx = MX + col_i * (card_w + gap)
            cy = y + row * (card_h + gap)
            col = SECTION_COLORS[s["region"]]
            d.rectangle([cx, cy, cx + card_w, cy + card_h],
                        fill=tint(col, 0.92), outline=col, width=1)
            d.rectangle([cx, cy, cx + card_w, cy + 3], fill=col)
            d.text((cx + 6, cy + 6), s["region"].upper(),
                   font=fonts["kicker"], fill=col)
            head_lines = wrap(s["head"], fonts["card_head"],
                              card_w - 44, 2)
            yy = draw_lines(d, head_lines, cx + 6, cy + 19,
                            fonts["card_head"], INK, 17)
            body_lines = wrap(s["body"], fonts["body_sm"], card_w - 12, 2)
            draw_lines(d, body_lines, cx + 6, yy + 2, fonts["body_sm"],
                       INK_SOFT, 14)
            d.text((cx + 6, cy + card_h - 12), s["src"],
                   font=fonts["src"], fill=INK_SOFT)
            draw_icon(d, s["icon"], cx + card_w - 38, cy + 7, 30)
    y += 3 * card_h + 2 * gap + 6  # y = 687

    # ---- region headline lists, two columns ----
    list_stories = [s for s in STORIES if s["kind"] == "list"]
    col1_regions = ["North America", "Latin America", "Europe West",
                    "Europe East & Ukraine", "Middle East"]
    col2_regions = ["Africa", "Asia", "Markets & Business",
                    "Tech, Science & Climate"]
    col_w = (CW - gap) // 2
    for ci, regions in enumerate((col1_regions, col2_regions)):
        lx = MX + ci * (col_w + gap)
        ly = y
        for region in regions:
            items = [s for s in list_stories if s["region"] == region]
            if not items:
                continue
            ly = section_bar(d, lx, ly, col_w, region, fonts)
            ly += 2
            for s in items:
                d.text((lx + 4, ly), "▪", font=fonts["list"], fill=RED)
                line = ellipsize(s["head"] + "  [" + s["src"] + "]",
                                 fonts["list"], col_w - 18)
                d.text((lx + 16, ly), line, font=fonts["list"], fill=INK)
                ly += 13
            ly += 1
        if ci == 0:
            col1_bottom = ly
        else:
            col2_bottom = ly
    y = max(col1_bottom, col2_bottom) + 4
    assert y <= 1000, "layout overflow: y=%d" % y

    # ---- footer ----
    d.line([(MX, y), (W - MX, y)], fill=RULE, width=2)
    y += 6
    foot1 = ("%d STORIES  ·  SOURCES: %s" % (len(STORIES), SOURCES))
    d.text((MX, y), foot1, font=fonts["foot"], fill=INK_SOFT)
    y += 13
    foot2 = ("DATE CHECK: every story was carried in 4 December 2026 "
             "editions; times shown UTC. Drawn in code — no photographs.")
    d.text((MX, y), foot2, font=fonts["foot"], fill=INK_SOFT)
    return img


def main():
    base = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(base,
                                                                   "output")
    os.makedirs(out_dir, exist_ok=True)
    img = build_image(base)
    assert img.size == (1024, 1024), img.size
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG")
    os.chmod(path, 0o644)  # grader reads /output as a different user
    size = os.path.getsize(path)
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    assert size <= 1048576, "entry.png over 1 MiB: %d" % size
    print("wrote %s  %d bytes  sha256=%s" % (path, size, digest))
    print("stories: %d" % len(STORIES))
    return 0


if __name__ == "__main__":
    sys.exit(main())
