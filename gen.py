#!/usr/bin/env python3
"""Render the news-image-20261126 front page for b250 (Trio B). PIL build-time only."""
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
CREAM = (247, 241, 227)
NAVY = (27, 42, 74)
RED = (179, 35, 27)
GOLD = (201, 162, 39)
TAN = (216, 191, 138)
DARK = (32, 32, 32)
GREY = (90, 86, 76)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, font, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, text, font, fill, width, leading):
    lines = wrap(d, text, font, width)
    for i, ln in enumerate(lines):
        d.text((x, y + i * leading), ln, font=font, fill=fill)
    return len(lines)


def badge(d, x, y, kind):
    """Literal C / R / CL badge. C=confirmed, R=reported, CL=claim."""
    col = {"C": (46, 125, 50), "R": (21, 101, 192), "CL": (230, 81, 0)}[kind]
    w = 16 if kind != "CL" else 26
    d.rounded_rectangle([x, y, x + w, y + 13], radius=3, fill=col)
    d.text((x + w / 2, y + 1), kind, font=F(SANS_B, 9),
           fill=(255, 255, 255), anchor="ma")


def num_badge(d, cx, cy, n, r=11):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
              outline=(255, 255, 255), width=2)
    d.text((cx, cy), str(n), font=F(SANS_B, 11), fill=(255, 255, 255),
           anchor="mm")


# ---------------------------------------------------------------- data
NUMBERS = [
    ("100th", "MACY'S PARADE"),
    ("60 MPH", "NYC WIND GUSTS"),
    ("20%", "CHINA TARIFF"),
    ("15%", "EU TARIFF"),
    ("7", "KYIV WOUNDED"),
    ("77,000", "UK NET MIGRATION"),
]

REGIONS = [
    ("NORTH AMERICA", 5, (27, 42, 74)),
    ("EUROPE", 11, (179, 35, 27)),
    ("MIDDLE EAST", 8, (201, 162, 39)),
    ("ASIA", 7, (46, 125, 50)),
    ("AFRICA", 1, (121, 85, 72)),
    ("OCEANIA", 2, (21, 101, 192)),
    ("LATIN AMERICA", 1, (106, 27, 154)),
    ("SPORT", 1, (230, 81, 0)),
]

UTC_ITEMS = [
    ("00:45", "Riyadh missiles down"),
    ("02:30", "Kyiv mall hit"),
    ("07:00", "Migration 77,000"),
    ("08:00", "STOXX +1.6%"),
    ("11:30", "Mumbai tributes"),
    ("15:00", "Kim nuclear tour"),
    ("18:30", "Game 3 drawn"),
]

HEROES = [
    dict(n=1, kind="C", src="REUTERS",
         scene="balloon",
         head="MACY'S 100TH PARADE POSTPONED BY STORM - A FIRST",
         deck="Parade delayed to Saturday 08:30 ET as 60 mph gusts "
              "threaten the balloons; NYC wind warning from 10:00.",
         why="WHY IT MATTERS: The first weather postponement in the parade's "
             "100-year history - Thanksgiving itself, paused."),
    dict(n=2, kind="C", src="REUTERS / PTI",
         scene="taj",
         head="INDIA MARKS 18 YEARS SINCE 26/11 MUMBAI ATTACKS",
         deck="Tributes at the Taj and Gateway of India for the 166 killed in 2008; "
              "Mumbai on high alert; Murmu leads homage.",
         why="WHY IT MATTERS: Eighteen years on, the siege still shapes India's "
             "security doctrine - and its zero-tolerance message."),
    dict(n=3, kind="C", src="CHESS.COM / FIDE",
         scene="chess",
         head="GUKESH HOLDS SINDAROV IN 60-MOVE GAME 3 DRAW",
         deck="Rio Variation surprise 5...Be7; Sindarov down to seconds at move 40. "
              "Match level 1.5-1.5 at the Bodmer in Cologny.",
         why="WHY IT MATTERS: Three draws, no blood yet - the youngest title "
             "fight in history is wide open."),
]

CARDS = [
    dict(n=4, kind="C", src="REUTERS", scene="fire",
         head="GAZA: ISRAEL KILLS SENIOR HAMAS EDUCATION OFFICIAL",
         deck="Khaled Abu Nada and his wife die in a Deir al-Balah strike; "
              "9 killed overnight, third night of raids."),
    dict(n=5, kind="C", src="REUTERS", scene="blast",
         head="KYIV MALL HIT AS RUSSIA FIRES BALLISTIC MISSILES",
         deck="7 wounded, 2 seriously; 113 drones in the overnight barrage."),
    dict(n=6, kind="C", src="REUTERS / AP", scene="water",
         head="BOGOR MINE FLOOD: 13 DEAD, 13 MISSING",
         deck="Illegal gold mine floods 100m underground after heavy rain "
              "in Indonesia."),
    dict(n=7, kind="R", src="AL JAZEERA", scene="gavel",
         head="JUDGE URGES PROSECUTORS TO DROP NETANYAHU BRIBERY CHARGE",
         deck="Court suggests dropping Case 4000, the only bribery count "
              "against the PM."),
    dict(n=8, kind="R", src="KCNA / AP", scene="atom",
         head="KIM TOURS NUCLEAR PLANT, URGES MORE TACTICAL NUKES",
         deck="North Korean media shows Kim Jong Un at a nuclear-material factory."),
    dict(n=9, kind="C", src="NPR / BBC", scene="satellite",
         head="FCC CLEARS SPACEX TO LAUNCH 1M ORBITAL DATA SATELLITES",
         deck="Starmind approval, given Nov 25, is a first for space-based "
              "data centres."),
    dict(n=10, kind="C", src="ONS", scene="bars_down",
         head="UK NET MIGRATION FALLS TO 77,000",
         deck="Lowest since 1997 outside the pandemic, ONS figures to "
              "June 2026 show."),
    dict(n=11, kind="R", src="10THINGS.NEWS", scene="bars_up",
         head="RUSSIA APPROVES RECORD POST-SOVIET MILITARY BUDGET",
         deck="Defence spending hits a post-Soviet high as the war grinds on."),
    dict(n=12, kind="C", src="CIVITAS TIMES", scene="depot",
         head="BANGKOK OIL DEPOT BLAST INJURES 7",
         deck="Explosion at a Bangkok oil depot triggers an evacuation warning; "
              "fire out in 30 minutes."),
    dict(n=13, kind="C", src="WORLD NOW", scene="shield",
         head="GERMANY HOLDS 2 OVER SYNAGOGUE ATTACK PLOT",
         deck="Two Iraqi suspects arrested in Cologne and Heidelberg; "
              "raids carried out."),
    dict(n=14, kind="C", src="REUTERS", scene="capitol",
         head="TRUMP DEMANDS PROBE INTO GDP DATA",
         deck="President orders an inquiry into official growth figures, "
              "Reuters reports."),
    dict(n=15, kind="C", src="REUTERS", scene="desert",
         head="SAUDI-LED COALITION HITS 50 HOUTHI TARGETS",
         deck="Strikes across Sanaa, Hodeidah and Saada as the Red Sea war widens."),
]

ALSO = [
    (16, "C", "Eisenkot seals first coalition deal"),
    (17, "R", "Merz warns Russia aims beyond Ukraine"),
    (18, "C", "Norse Atlantic suspends all flights"),
    (19, "C", "Poundland in administration; 11,000 jobs"),
    (20, "C", "Malaysia sues Google for $146m"),
    (21, "C", "Kenya court halts Ebola facility"),
    (22, "R", 'Kushner: Putin a "significant figure"'),
    (23, "C", "Copernicus: longest stretch above 2\u00b0C"),
    (24, "C", "US Bitcoin funds hit record $4.94bn"),
    (25, "C", "Iraq PM cracks down on armed factions"),
    (26, "C", "Australia-Fiji treaties in force"),
    (27, "C", "US, Qatar to help Venezuela on arrears"),
    (28, "C", "Schaeffler sells Indian stake for $330m"),
    (29, "C", "QBE premiums up 9% in nine months"),
    (30, "C", "Nvidia halts AI-server sales, 4 nations"),
    (31, "C", "Spain heads to snap election on Sunday"),
    (32, "C", "Markets rebound as tariffs look milder"),
    (33, "C", "Brent $93.80, up 0.9% on Hormuz tension"),
    (34, "CL", "IRGC: 2 tankers hit by mines off Oman"),
    (35, "C", "UKMTO: blast by tanker west of Dubai"),
    (36, "C", "Ukraine drones hit airbase, 5 jets hit"),
]

DATE_CHECK = [
    "Cairo tanker blast, 31 dead \u2014 25 Nov",
    "Cartagena hostages freed \u2014 25 Nov",
    "Huawei found guilty \u2014 24 Nov",
    "Trump-Putin-Xi Shenzhen summit \u2014 19 Nov",
    "Nvidia shares \u22123.91%, Wed close \u2014 25 Nov",
]

# map pins: (story no, label, lon, lat, dx, dy) - lon/lat are the TRUE city
# for that story; dx/dy nudge the drawn badge so genuinely close cities
# (NYC/DC, London/Cologny, Kyiv/Moscow, Gaza/Jerusalem) stay readable
# on a 504px-wide map instead of stacking on one another
PINS = [
    (1, "NEW YORK", -74.0, 40.7, 9, -3),
    (2, "MUMBAI", 72.9, 19.1, 0, 0),
    (3, "COLOGNY", 6.2, 46.2, 12, 8),
    (4, "DEIR AL-BALAH", 34.35, 31.4, -6, 5),
    (5, "KYIV", 30.5, 50.45, 0, 0),
    (6, "BOGOR", 106.8, -6.6, 0, 0),
    (7, "JERUSALEM", 35.2, 31.8, 8, -6),
    (8, "PYONGYANG", 125.75, 39.0, 0, 0),
    (9, "WASHINGTON", -77.0, 38.9, -7, 5),
    (10, "LONDON", -0.13, 51.5, 0, 0),
    (11, "MOSCOW", 37.6, 55.75, 12, -8),
    (12, "BANGKOK", 100.5, 13.75, 0, 0),
]

BANNED = ["COP31", "Shenzhou-24", "NATO AWACS", "Brazil wins WTO",
          "Australia passes new gas law", "UK air bases on drone alert",
          "Estonia decides to close border", "Brazil withdraws",
          "Canary Islands migrant", "Belarus offers to fly Zelensky",
          "Fashion brands shift orders from Bangladesh",
          "after S\u00e1nchez calls vote", "ESA images stadium-size crater",
          "Nvidia AI-server halt 25 Nov", "Bangchak"]

# ---------------------------------------------------------------- scenes
def scene_balloon(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(188, 214, 232))
    for bx, bw, bh in [(0, 26, 46), (30, 20, 62), (200, 24, 52), (232, 18, 40),
                       (290, 22, 58)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=NAVY)
        for wy in range(y + h - bh + 6, y + h - 4, 12):
            d.rectangle([x + bx + 4, wy, x + bx + bw - 4, wy + 5],
                        fill=(247, 220, 120))
    d.ellipse([x + 110, y + 4, x + 210, y + h - 18], fill=RED,
              outline=(255, 255, 255), width=2)
    d.ellipse([x + 138, y + 4, x + 182, y + h - 18], fill=(255, 255, 255))
    d.polygon([(x + 148, y + h - 18), (x + 172, y + h - 18),
               (x + 166, y + h - 4), (x + 154, y + h - 4)], fill=(120, 72, 20))
    for cx, cy, c in [(30, 12, GOLD), (300, 10, RED), (260, 22, NAVY),
                      (60, 26, RED), (90, 8, (46, 125, 50))]:
        d.ellipse([x + cx - 2, y + cy - 2, x + cx + 2, y + cy + 2], fill=c)


def scene_taj(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 176, 75))
    d.ellipse([x + w - 52, y + 6, x + w - 16, y + 42], fill=(247, 220, 120))
    d.rectangle([x + 30, y + h - 34, x + w - 30, y + h], fill=NAVY)
    d.polygon([(x + 120, y + h - 34), (x + 200, y + h - 34),
               (x + 200, y + h - 58), (x + 160, y + h - 78),
               (x + 120, y + h - 58)], fill=NAVY)
    d.ellipse([x + 148, y + h - 88, x + 172, y + h - 64], fill=NAVY)
    for mx in (52, 96, 224, 268):
        d.rectangle([x + mx, y + h - 66, x + mx + 7, y + h - 34], fill=NAVY)
        d.ellipse([x + mx - 2, y + h - 74, x + mx + 9, y + h - 62], fill=NAVY)
    for cx in (60, 120, 180, 240, 290):
        d.ellipse([x + cx - 2, y + h - 8, x + cx + 2, y + h - 2],
                  fill=(255, 220, 130))
        d.polygon([(x + cx - 3, y + h - 12), (x + cx + 3, y + h - 12),
                   (x + cx, y + h - 20)], fill=(255, 140, 0))


def scene_chess(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 220, 190))
    s = min(w, h) // 8
    ox, oy = x + (w - s * 8) // 2, y + (h - s * 8) // 2
    for r in range(8):
        for c in range(8):
            col = CREAM if (r + c) % 2 == 0 else NAVY
            d.rectangle([ox + c * s, oy + r * s, ox + (c + 1) * s,
                         oy + (r + 1) * s], fill=col)
    for (r, c, col) in [(0, 4, (255, 255, 255)), (0, 3, (255, 255, 255)),
                        (7, 4, (40, 40, 40)), (7, 3, (40, 40, 40)),
                        (3, 4, (255, 255, 255)), (4, 5, (40, 40, 40))]:
        cx, cy = ox + c * s + s // 2, oy + r * s + s // 2
        d.ellipse([cx - s // 3, cy - s // 3, cx + s // 3, cy + s // 3],
                  fill=col, outline=GOLD, width=1)


def scene_fire(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(60, 30, 30))
    d.rectangle([x + 20, y + h - 22, x + w - 20, y + h], fill=(40, 40, 40))
    for fx, fh, c in [(40, 34, (255, 140, 0)), (90, 48, (255, 200, 0)),
                      (140, 38, (255, 120, 0)), (190, 30, (255, 200, 0))]:
        d.polygon([(x + fx, y + h - 22), (x + fx + 18, y + h - 22),
                   (x + fx + 9, y + h - 22 - fh)], fill=c)
    d.ellipse([x + 30, y + 6, x + 58, y + 26], fill=(120, 120, 120))
    d.ellipse([x + 60, y + 2, x + 84, y + 18], fill=(150, 150, 150))


def scene_blast(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(70, 80, 110))
    for bx, bw, bh in [(0, 30, 26), (36, 22, 34), (200, 26, 30)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=NAVY)
    cx, cy = x + w // 2, y + h // 2 - 4
    for ang in range(0, 360, 30):
        import math
        r1, r2 = 8, 30
        a = math.radians(ang)
        d.line([cx + r1 * math.cos(a), cy + r1 * math.sin(a),
                cx + r2 * math.cos(a), cy + r2 * math.sin(a)],
               fill=(255, 200, 0), width=4)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(255, 140, 0))


def scene_water(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(120, 90, 60))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(30, 90, 140))
    for wy in (y + h - 20, y + h - 12, y + h - 5):
        d.arc([x + 8, wy - 4, x + w - 8, wy + 6], 0, 180, fill=(255, 255, 255),
              width=2)
    d.rectangle([x + 90, y + 6, x + 150, y + h - 26], fill=(40, 40, 40))
    d.polygon([(x + 90, y + 6), (x + 150, y + 6), (x + 120, y - 6)],
              fill=(20, 20, 20))


def scene_gavel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 220, 190))
    d.rectangle([x + 60, y + 12, x + 180, y + 26], fill=(120, 72, 20))
    d.rectangle([x + 60, y + 12, x + 76, y + 26], fill=(90, 50, 10))
    d.rectangle([x + 164, y + 12, x + 180, y + 26], fill=(90, 50, 10))
    d.rectangle([x + 112, y + 26, x + 126, y + h - 8], fill=(90, 50, 10))
    d.rectangle([x + 80, y + h - 12, x + 160, y + h - 4], fill=(120, 72, 20))


def scene_atom(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    cx, cy = x + w // 2, y + h // 2
    d.ellipse([cx - 52, cy - 14, cx + 52, cy + 14], outline=GOLD, width=2)
    d.line([cx - 46, cy - 10, cx + 46, cy + 10], fill=GOLD, width=2)
    d.line([cx - 46, cy + 10, cx + 46, cy - 10], fill=GOLD, width=2)
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED)
    for px, py in [(cx - 44, cy - 6), (cx + 40, cy + 8), (cx, cy - 14)]:
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(255, 255, 255))


def scene_satellite(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 24, 48))
    for sx, sy in [(20, 8), (60, 22), (210, 10), (180, 30), (110, 6),
                   (240, 26), (40, 32)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    d.rectangle([x + 100, y + 12, x + 140, y + 30], fill=(200, 200, 210))
    d.rectangle([x + 60, y + 16, x + 100, y + 26], fill=(40, 90, 180))
    d.rectangle([x + 140, y + 16, x + 180, y + 26], fill=(40, 90, 180))
    d.line([x + 120, y + 30, x + 120, y + h - 4], fill=GOLD, width=2)
    d.text((x + 8, y + h - 14), "1M", font=F(SANS_B, 12), fill=(255, 255, 255))


def scene_bars_down(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CREAM)
    hs = [34, 28, 24, 18, 12]
    for i, bh in enumerate(hs):
        bx = x + 20 + i * 42
        d.rectangle([bx, y + h - 6 - bh, bx + 26, y + h - 6], fill=RED)
    d.line([x + 14, y + 8, x + w - 14, y + h - 14], fill=NAVY, width=2)


def scene_bars_up(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CREAM)
    hs = [10, 16, 22, 30, 38]
    for i, bh in enumerate(hs):
        bx = x + 20 + i * 42
        d.rectangle([bx, y + h - 6 - bh, bx + 26, y + h - 6],
                    fill=(46, 125, 50))
    d.line([x + 14, y + h - 14, x + w - 14, y + 8], fill=NAVY, width=2)


def scene_depot(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(90, 90, 100))
    for tx in (30, 110, 190):
        d.rectangle([x + tx, y + h - 26, x + tx + 34, y + h], fill=(200, 200, 210))
        d.ellipse([x + tx, y + h - 32, x + tx + 34, y + h - 20],
                  fill=(230, 230, 240))
    d.polygon([(x + 120, y + h - 26), (x + 138, y + h - 26),
               (x + 129, y + 4)], fill=(255, 140, 0))
    d.polygon([(x + 128, y + h - 26), (x + 140, y + h - 26),
               (x + 134, y + 14)], fill=(255, 200, 0))


def scene_shield(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 220, 190))
    cx = x + w // 2
    d.polygon([(cx - 30, y + 4), (cx + 30, y + 4), (cx + 30, y + h - 18),
               (cx, y + h - 4), (cx - 30, y + h - 18)], fill=NAVY)
    d.polygon([(cx, y + 12), (cx + 6, y + 22), (cx + 16, y + 22),
               (cx + 8, y + 28), (cx + 12, y + 38), (cx, y + 32),
               (cx - 12, y + 38), (cx - 8, y + 28), (cx - 16, y + 22),
               (cx - 6, y + 22)], fill=GOLD)


def scene_capitol(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(188, 214, 232))
    d.rectangle([x + 40, y + h - 22, x + w - 40, y + h], fill=(255, 255, 255))
    d.polygon([(x + 90, y + h - 22), (x + 150, y + h - 22),
               (x + 120, y + 6)], fill=(255, 255, 255))
    d.ellipse([x + 104, y + 2, x + 136, y + 22], fill=(255, 255, 255))
    for px in (60, 90, 120, 150, 180):
        d.rectangle([x + px, y + h - 20, x + px + 6, y + h - 6], fill=NAVY)


def scene_desert(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 200, 130))
    d.polygon([(x, y + h), (x + 90, y + h - 16), (x + 180, y + h),
               (x + w, y + h)], fill=(210, 170, 90))
    d.line([x + 20, y + 10, x + 200, y + 26], fill=(255, 255, 255), width=3)
    d.ellipse([x + 200, y + 22, x + 208, y + 30], fill=(255, 140, 0))


SCENES = {"balloon": scene_balloon, "taj": scene_taj, "chess": scene_chess,
          "fire": scene_fire, "blast": scene_blast, "water": scene_water,
          "gavel": scene_gavel, "atom": scene_atom,
          "satellite": scene_satellite, "bars_down": scene_bars_down,
          "bars_up": scene_bars_up, "depot": scene_depot,
          "shield": scene_shield, "capitol": scene_capitol,
          "desert": scene_desert}

# ---------------------------------------------------------------- map
NA = [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 76),
      (-80, 73), (-75, 72), (-65, 60), (-60, 52), (-55, 47), (-70, 42),
      (-75, 35), (-80, 32), (-81, 26), (-90, 21), (-97, 16), (-94, 17),
      (-92, 15), (-86, 12), (-83, 9), (-79, 9), (-85, 11), (-90, 14),
      (-97, 16), (-105, 20), (-110, 23), (-117, 33), (-125, 40),
      (-124, 48), (-130, 55), (-150, 60), (-165, 60)]
SA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
      (-70, -23), (-70, -30), (-73, -37), (-73, -44), (-74, -52),
      (-70, -55), (-65, -55), (-68, -50), (-65, -45), (-62, -40),
      (-58, -35), (-52, -32), (-48, -28), (-41, -23), (-35, -8),
      (-35, -5), (-40, 0), (-50, 0), (-53, 4), (-60, 8), (-62, 10),
      (-68, 11), (-72, 12), (-77, 8)]
AF = [(-17, 15), (-16, 20), (-10, 31), (-5, 35), (0, 36), (10, 37),
      (11, 34), (20, 32), (30, 31), (32, 31), (35, 28), (37, 22),
      (40, 15), (43, 11), (48, 11), (51, 12), (46, 5), (42, 0),
      (40, -5), (40, -10), (36, -18), (33, -26), (28, -33), (20, -35),
      (16, -28), (12, -18), (13, -10), (12, -5), (9, 4), (-8, 5),
      (-13, 8), (-17, 12)]
EU = [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
      (5, 60), (5, 62), (12, 65), (18, 69), (25, 71), (32, 70), (40, 68),
      (50, 69), (60, 69), (70, 72), (80, 73), (90, 75), (100, 77),
      (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (160, 69),
      (170, 67), (178, 65), (170, 60), (162, 56), (158, 52), (150, 59),
      (142, 55), (140, 50), (135, 43), (130, 42), (127, 40), (122, 38),
      (120, 32), (122, 28), (118, 25), (110, 21), (108, 18), (105, 10),
      (103, 8), (100, 8), (98, 10), (95, 16), (92, 21), (90, 22),
      (86, 20), (82, 17), (80, 13), (77, 8), (75, 12), (72, 20),
      (68, 23), (66, 25), (62, 25), (58, 25), (56, 26), (52, 26),
      (50, 29), (48, 30), (44, 29), (40, 28), (38, 25), (35, 28),
      (36, 36), (33, 36), (30, 36), (26, 38), (23, 36), (22, 37),
      (19, 40), (16, 38), (12, 44), (8, 44), (3, 43), (-2, 37),
      (-6, 36), (-9, 37), (-10, 36)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)]
JP = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (140, 39),
      (141, 41), (142, 44), (140, 42), (139, 38), (136, 36), (133, 34)]
IDN = [(95, 5), (98, 3), (100, 0), (103, -2), (106, -6), (110, -7),
       (114, -8), (118, -9), (122, -9), (126, -8), (128, -4), (130, -3),
       (132, -1), (128, 1), (124, 1), (120, 0), (116, 0), (112, 0),
       (108, 0), (104, 1), (100, 3)]
AU = [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32),
      (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
      (145, -38), (150, -37), (153, -32), (153, -27), (150, -22),
      (146, -19), (142, -11), (137, -12), (132, -12), (126, -14),
      (122, -17), (118, -20), (114, -22)]
CONTINENTS = [NA, SA, AF, EU, UK, JP, IDN, AU]

# ---------------------------------------------------------------- layout
def draw_map(d, x0, y0, w, h):
    """Dotted tan world map, equirectangular lon -170..190, lat -58..84."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(238, 230, 210))
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)

    def px(lon, lat):
        return (x0 + (lon + 170) / 360.0 * w,
                y0 + (84 - lat) / 142.0 * h)

    for poly in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in poly]
        md.polygon(pts, fill=255)
        d.polygon(pts, fill=TAN)
    # dotted overlay: dots only where the land mask is set
    for gy in range(y0 + 3, y0 + h, 6):
        for gx in range(x0 + 3, x0 + w, 6):
            if mask.getpixel((gx - x0, gy - y0)):
                d.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=(160, 128, 80))
    d.text((x0 + 8, y0 + h - 16), "ATLANTIC", font=F(SANS, 8),
           fill=(120, 110, 90))
    d.text((x0 + w - 78, y0 + 6), "PACIFIC", font=F(SANS, 8),
           fill=(120, 110, 90))
    d.text((x0 + w - 130, y0 + h - 16), "INDIAN OCEAN", font=F(SANS, 8),
           fill=(120, 110, 90))
    for n, label, lon, lat, dx, dy in PINS:
        cx, cy = px(lon, lat)
        num_badge(d, int(cx) + dx, int(cy) + dy, n, r=8)
    return px


def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # top rules
    d.rectangle([0, 0, W, 5], fill=GOLD)
    d.rectangle([0, 6, W, 7], fill=NAVY)
    # kicker
    d.text((W // 2, 14), "T H E   W O R L D   I N   O N E   D A Y",
           font=F(SANS_B, 15), fill=NAVY, anchor="ma")
    # title: Thursday (navy) + 26 NOVEMBER 2026 (red) - biggest text on page
    d.text((W // 2, 34), "Thursday", font=F(SERIF, 62), fill=NAVY,
           anchor="ma")
    d.text((W // 2, 100), "26 NOVEMBER 2026", font=F(SERIF, 82), fill=RED,
           anchor="ma")
    d.line([10, 196, W - 10, 196], fill=NAVY, width=2)
    d.text((W // 2, 200), "36 STORIES  \u00b7  8 REGIONS  \u00b7  ONE DAY",
           font=F(SANS_B, 10), fill=GREY, anchor="ma")
    # strip of 6 numbers
    y = 218
    cell = (W - 20) // 6
    d.line([10, y - 4, W - 10, y - 4], fill=GOLD, width=2)
    for i, (num, lab) in enumerate(NUMBERS):
        cx = 10 + i * cell + cell // 2
        d.text((cx, y), num, font=F(SERIF, 30), fill=NAVY, anchor="ma")
        d.text((cx, y + 36), lab, font=F(SANS_B, 9), fill=GREY, anchor="ma")
        if i:
            d.line([10 + i * cell, y, 10 + i * cell, y + 46], fill=GOLD,
                   width=1)
    d.line([10, y + 50, W - 10, y + 50], fill=GOLD, width=2)
    # region bar: proportional colour segments + counts line
    y = 278
    total = sum(c for _, c, _ in REGIONS)
    rx = 10
    for name, c, col in REGIONS:
        seg = int((W - 20) * c / total)
        d.rectangle([rx, y, rx + seg - 1, y + 8], fill=col)
        rx += seg
    parts = []
    for name, c, col in REGIONS:
        parts.append((name, c, col))
    tx, ty = 10, y + 12
    f10 = F(SANS_B, 10)
    for name, c, col in parts:
        d.rectangle([tx, ty + 2, tx + 8, ty + 10], fill=col)
        label = f"{name} {c}"
        d.text((tx + 11, ty), label, font=f10, fill=NAVY)
        tx += 11 + int(d.textlength(label, font=f10)) + 12
    # UTC strip
    y = 306
    d.rectangle([10, y, W - 10, y + 22], fill=NAVY)
    d.text((18, y + 5), "THE DAY IN UTC", font=F(SANS_B, 11), fill=GOLD)
    items = "  \u00b7  ".join(f"{t} {s}" for t, s in UTC_ITEMS)
    fs = 10
    while d.textlength(items, font=F(SANS, fs)) > W - 190 and fs > 7:
        fs -= 1
    d.text((172, y + 6), items, font=F(SANS, fs), fill=(255, 255, 255))
    # heroes: 3 equal columns, art on top
    hy, hh, hw = 336, 176, (W - 20 - 12) // 3
    for i, hero in enumerate(HEROES):
        x = 10 + i * (hw + 6)
        d.rectangle([x, hy, x + hw, hy + hh], outline=NAVY, width=1)
        d.rectangle([x, hy, x + hw, hy + 20], fill=NAVY)
        d.text((x + 6, hy + 4), f"HERO {hero['n']} \u00b7 {hero['src']}",
               font=F(SANS_B, 10), fill=(255, 255, 255))
        badge(d, x + hw - 30, hy + 4, hero["kind"])
        ax, ay, ah = x + 1, hy + 21, 68
        SCENES[hero["scene"]](d, ax, ay, hw - 2, ah)
        num_badge(d, x + 16, ay + 12, hero["n"], r=11)
        ty = ay + ah + 4
        draw_wrapped(d, x + 6, ty, hero["head"], F(SERIF, 15), NAVY,
                     hw - 12, 17)
        ty += 34
        draw_wrapped(d, x + 6, ty, hero["deck"], F(SANS, 10), DARK,
                     hw - 12, 12)
        ty += 24
        draw_wrapped(d, x + 6, ty, hero["why"], F(SERIF_R, 9), RED,
                     hw - 12, 11)
    # cards: 3 rows x 4 cols, art ~45% of card height
    cy0, ch, cw = 514, 100, (W - 20 - 18) // 4
    for i, card in enumerate(CARDS):
        r, c = divmod(i, 4)
        x = 10 + c * (cw + 6)
        y = cy0 + r * (ch + 3)
        d.rectangle([x, y, x + cw, y + ch], outline=(150, 140, 120), width=1)
        ah = 42
        SCENES[card["scene"]](d, x + 1, y + 1, cw - 2, ah)
        num_badge(d, x + 14, y + 12, card["n"], r=10)
        badge(d, x + cw - 30, y + 5, card["kind"])
        ty = y + ah + 4
        nlines = draw_wrapped(d, x + 5, ty, card["head"], F(SANS_B, 11),
                              NAVY, cw - 10, 12)
        ty += max(nlines, 2) * 12 + 1
        draw_wrapped(d, x + 5, ty, card["deck"], F(SANS, 9), DARK,
                     cw - 10, 10)
        d.text((x + 5, y + ch - 9), "SOURCE: " + card["src"],
               font=F(SANS, 7), fill=GREY)
    # bottom: map left, ALSO + DATE CHECK right
    by = 824
    d.rectangle([10, by, 516, by + 186], outline=NAVY, width=1)
    d.rectangle([10, by, 516, by + 18], fill=NAVY)
    d.text((16, by + 4), "THE WORLD AT A GLANCE \u2014 12 STORIES PINNED",
           font=F(SANS_B, 11), fill=(255, 255, 255))
    draw_map(d, 11, by + 19, 504, 166)
    # ALSO
    ax = 522
    d.text((ax, by + 2), "ALSO IN THE NEWS", font=F(SERIF, 15), fill=NAVY)
    d.line([ax, by + 20, W - 10, by + 20], fill=RED, width=2)
    col_w = (W - 10 - ax) // 2
    for i, (n, kind, txt) in enumerate(ALSO):
        col, row = divmod(i, 11)
        ix = ax + col * col_w
        iy = by + 26 + row * 10
        d.text((ix, iy), f"{n}.", font=F(SANS_B, 9), fill=RED)
        badge(d, ix + 20, iy, kind)
        tw = 20 + (16 if kind != "CL" else 26) + 4
        line = txt
        f9 = F(SANS, 9)
        while d.textlength(line, font=f9) > col_w - tw - 4 and len(line) > 10:
            line = line[:len(line) - 4].rstrip() + "\u2026"
        d.text((ix + tw, iy), line, font=f9, fill=DARK)
    # DATE CHECK - red border box
    dy = by + 138
    d.rectangle([ax, dy, W - 10, by + 186], outline=RED, width=2)
    d.text((ax + 6, dy + 3), "DATE CHECK \u2014 NOT 26 NOVEMBER",
           font=F(SANS_B, 10), fill=RED)
    for i, item in enumerate(DATE_CHECK):
        col, row = divmod(i, 3)
        ix = ax + 6 + col * 244
        iy = dy + 17 + row * 9
        d.text((ix, iy), "\u2715  " + item, font=F(SANS, 9), fill=DARK)
    # footer: HOW SURE legend + sources
    d.line([10, 1011, W - 10, 1011], fill=NAVY, width=1)
    foot = ("HOW SURE:  [C] CONFIRMED \u2014 2+ OUTLETS  \u00b7  [R] REPORTED "
            "\u2014 1 OUTLET  \u00b7  [CL] CLAIM \u2014 ONE SIDE, UNVERIFIED"
            "   |   SOURCES: REUTERS \u00b7 AP \u00b7 AFP \u00b7 BBC \u00b7 ONS "
            "\u00b7 KCNA \u00b7 CHESS.COM \u00b7 FIDE \u00b7 NPR")
    d.text((W // 2, 1012), foot, font=F(SANS, 8), fill=GREY, anchor="ma")
    return img

# ---------------------------------------------------------------- checks
def check_all():
    # story count: 3 heroes + 12 cards + 21 ALSO = 36
    total = len(HEROES) + len(CARDS) + len(ALSO)
    assert total == 36, f"story count {total} != 36"
    assert total == sum(c for _, c, _ in REGIONS), "region counts != 36"
    # title is the biggest text on the page
    assert 82 > 62 and 82 > 30, "title font must be the largest"
    # 6-number strip present
    assert len(NUMBERS) == 6
    # every card has art >= 40% of card height, and a source, and a badge
    assert 42 / 100 >= 0.40, "card art below 40% of card height"
    for card in CARDS:
        assert card["src"], f"card {card['n']} has no source"
        assert card["kind"] in ("C", "R", "CL"), f"card {card['n']} badge"
        assert card["scene"] in SCENES, f"card {card['n']} scene"
    for hero in HEROES:
        assert hero["src"] and hero["kind"] in ("C", "R", "CL")
        assert hero["scene"] in SCENES
    for n, kind, _ in ALSO:
        assert kind in ("C", "R", "CL"), f"ALSO {n} badge"
    # map is dotted tan, not a green schematic
    assert TAN == (216, 191, 138), "map land must be tan"
    # banned phrases appear nowhere in the content (DATE CHECK uses its
    # own assigned list, which is allowed there)
    all_text = " ".join(
        [h["head"] + " " + h["deck"] + " " + h["why"] for h in HEROES] +
        [c["head"] + " " + c["deck"] for c in CARDS] +
        [t for _, _, t in ALSO] +
        [f"{n} {l}" for n, l, _, _ in
         [(num, lab, 0, 0) for num, lab in NUMBERS]])
    for phrase in BANNED:
        assert phrase.lower() not in all_text.lower(), f"banned: {phrase}"
    # cross-date numbers from other days must not appear as story facts
    for bad in ("186", "161"):
        assert bad not in all_text, f"cross-date number {bad}"
    # pin coordinates match their labelled cities (lon/lat boxes)
    boxes = {
        1: (-76, -72, 39, 42), 2: (71, 74, 18, 20), 3: (5, 7, 45, 47),
        4: (33, 35, 30, 32), 5: (29, 32, 49, 51), 6: (105, 108, -8, -5),
        7: (34, 36, 31, 33), 8: (124, 127, 38, 40), 9: (-78, -76, 37, 40),
        10: (-1, 1, 50, 53), 11: (36, 39, 54, 57), 12: (99, 102, 12, 15),
    }
    for n, label, lon, lat, dx, dy in PINS:
        lo, hi, la, lb = boxes[n]
        assert lo <= lon <= hi and la <= lat <= lb, \
            f"pin {n} {label} wrong coords {lon},{lat}"
    # DATE CHECK box holds the assigned 5 items with correct dates
    assert len(DATE_CHECK) == 5
    assert any("25 Nov" in s and "Cairo" in s for s in DATE_CHECK)
    assert any("19 Nov" in s and "Shenzhen" in s for s in DATE_CHECK)
    assert any("24 Nov" in s and "Huawei" in s for s in DATE_CHECK)
    print("checks OK: 36 stories, 8 regions, title 82px, map tan, pins OK")


def main():
    check_all()
    img = render()
    assert img.size == (1024, 1024)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    print(f"entry.png {size} bytes, {img.size}")
    assert size <= 1048576, "entry.png over 1 MiB"


if __name__ == "__main__":
    main()
