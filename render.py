#!/usr/bin/env python3
"""Render the 27 November 2026 world-news broadsheet (1024x1024).

Pure PIL drawing: flat illustrated scenes, no photographs, no network.
Reads nothing; writes entry.png next to this file.
"""
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"

W, H = 1024, 1024
CREAM = (247, 243, 232)
PAPER = (252, 250, 244)
NAVY = (13, 38, 68)
NAVY2 = (23, 58, 96)
NAVY3 = (34, 70, 110)
RED = (178, 34, 34)
RED2 = (200, 52, 44)
INK = (18, 18, 18)
GREY = (90, 90, 86)
LINE = (180, 172, 150)
GOLD = (176, 132, 52)
TEAL = (24, 110, 96)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_IT = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap by pixel width."""
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def rrect(d, box, rad, **kw):
    d.rounded_rectangle(box, radius=rad, **kw)


def badge(d, x, y, label, fill=RED):
    f = font(SANS_B, 10)
    w = int(d.textlength(label, font=f)) + 12
    rrect(d, [x, y, x + w, y + 15], 7, fill=fill)
    d.text((x + 6, y + 2), label, font=f, fill=(255, 255, 255))
    return w


def num_disc(d, cx, cy, n, r=11, fill=RED, fg=(255, 255, 255), fsize=12):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=(255, 255, 255), width=1)
    f = font(SANS_B, fsize)
    t = str(n)
    d.text((cx - d.textlength(t, font=f) / 2, cy - fsize / 2 - 1), t, font=f, fill=fg)


# ---------------------------------------------------------------- stories
# (n, place, headline, source, badge, region, pin(x_frac, y_frac) or None)
STORIES = [
    (1, "KUWAIT CITY", "Two Italians killed as drones strike a Kuwait base", "Reuters", "CONFIRMED", "Middle East", (0.605, 0.51)),
    (2, "WASHINGTON", "Hackers breach the Air Force's Cloud One", "Reuters", "REPORTED", "N. America", (0.205, 0.36)),
    (3, "NEW YORK", "Thanksgiving storm blacks out 961,000", "PowerOutage.us", "ONGOING", "N. America", (0.245, 0.32)),
    (4, "LONDON", "Amazon walkout hits 20+ countries on Black Friday", "UNI Global", "REPORTED", "Global", (0.462, 0.245)),
    (5, "WELLINGTON", "Final count confirms a hung parliament", "Electoral Commission", "OFFICIAL", "Oceania", (0.935, 0.86)),
    (6, "GENEVA", "Gukesh and Sindarov draw Game 3 in 60 moves", "Chess.com", "REPORTED", "Sport", (0.490, 0.335)),
    (7, "ZURICH", "FIFA confirms criminal cyberattack; hackers claim 12GB", "FIFA", "CONFIRMED", "Sport", (0.505, 0.360)),
    (8, "INDONESIA", "13 dead as flood swamps illegal gold mine", "Wires", "REPORTED", "Asia-Pacific", (0.820, 0.70)),
    (9, "BRUSSELS", "EU leaders split over $49bn Ukraine loan", "Reuters", "REPORTED", "Europe", (0.478, 0.285)),
    (10, "PYONGYANG", "Kim vows a bigger nuclear arsenal", "KCNA", "OFFICIAL", "Asia-Pacific", (0.845, 0.355)),
    (11, "PARIS", "Depardieu to stand trial over 2018 rape claim", "AP", "REPORTED", "Europe", (0.468, 0.315)),
    (12, "KYIV", "Zelenskyy warns of a mass attack on the grid", "Wires", "REPORTED", "Europe", (0.535, 0.260)),
    (13, "LONDON", "UK net migration lowest since 1997: 77,000", "ONS", "OFFICIAL", "Europe", (0.455, 0.210)),
    (14, "IBIZA", "Tanker capsizes off Ibiza; 7,000t of diesel", "Wires", "REPORTED", "Europe", (0.455, 0.365)),
    (15, "BAMAKO", "300+ Russians killed backing Mali's junta", "Wires", "REPORTED", "Africa", (0.435, 0.57)),
    (16, "WASHINGTON", "Trump tells Putin to 'pull back'", "Reuters", "REPORTED", "N. America", (0.225, 0.420)),
    (17, "BAGHDAD", "Trump backs Iraq crackdown on armed factions", "Reuters", "REPORTED", "Middle East", (0.578, 0.525)),
    (18, "BAGHDAD", "Iraq: oil bypassing SOMO is smuggling", "Reuters", "REPORTED", "Middle East", None),
    (19, "JAZAN", "Houthi strike on Saudi refinery kills one", "Wires", "REPORTED", "Middle East", (0.595, 0.575)),
    (20, "RIYADH", "Saudi-led coalition hits 50 Houthi targets", "Wires", "REPORTED", "Middle East", None),
    (21, "JERUSALEM", "Israel warns of an Iran chemical plan", "Wires", "REPORTED", "Middle East", (0.568, 0.485)),
    (22, "GAZA", "Katz warns Gaza move may displace a million", "Wires", "REPORTED", "Middle East", None),
    (23, "GAZA", "Meningitis surges as clinics run dry", "Middle East Eye", "REPORTED", "Middle East", None),
    (24, "KHARTOUM", "RSF attacks kill 14 in Darfur and Kordofan", "Wires", "REPORTED", "Africa", (0.520, 0.615)),
    (25, "NAIROBI", "Kenyan court halts US-backed Ebola lab", "Wires", "REPORTED", "Africa", (0.550, 0.715)),
    (26, "BUNIA", "Fighting traps Ebola teams near Bunia", "Tech Times", "REPORTED", "Africa", None),
    (27, "SEOUL", "Seoul sends six rescued North Koreans home", "Reuters", "REPORTED", "Asia-Pacific", (0.868, 0.410)),
    (28, "HANOI", "CPTPP to open accession talks with UAE, Indonesia, Philippines", "Reuters", "REPORTED", "Asia-Pacific", (0.815, 0.545)),
    (29, "ROME", "UN warns famine risks rising in 16 hotspots", "FAO / WFP", "REPORTED", "Global", None),
    (30, "MEXICO CITY", "Mexico complains to US over DEA tip line", "Reuters", "REPORTED", "N. America", (0.125, 0.545)),
    (31, "TEHRAN", "Iran warns on Gulf military presence", "Reuters", "REPORTED", "Middle East", (0.622, 0.490)),
    (32, "GAZA", "Son of Hamas chief survives Israeli strike", "Reuters", "REPORTED", "Middle East", None),
    (33, "ANKARA", "Erdogan ratifies Mecca defence pact", "Reuters", "REPORTED", "Middle East", (0.545, 0.330)),
    (34, "NAIROBI", "Cult leader guilty over 123 starvation deaths", "Reuters", "REPORTED", "Africa", None),
    (35, "HONG KONG", "Tower-fire anniversary: 168 dead remembered", "Wires", "REPORTED", "Asia-Pacific", (0.840, 0.495)),
    (36, "WASHINGTON", "US clears $622m F-16 kit sale to Ukraine", "Wires", "REPORTED", "Europe", (0.160, 0.470)),
    (37, "WASHINGTON", "Thanksgiving online sales hit a record $7.1bn", "Adobe", "REPORTED", "N. America", None),
    (38, "NEW YORK", "Black Friday online sales forecast at $12.9bn", "Adobe", "FORECAST", "N. America", None),
    (39, "BERLIN", "Germany arrests two over synagogue plot", "Wires", "REPORTED", "Europe", (0.500, 0.250)),
    (40, "LONDON", "Mandelson 'failed to sell shares' as envoy", "Wires", "REPORTED", "Europe", None),
    (41, "HELSINKI", "Finland extends border security law to 2028", "Wires", "REPORTED", "Europe", (0.515, 0.185)),
    (42, "PARIS", "AFP hit by cyberattack; platform offline", "Wires", "REPORTED", "Europe", None),
    (43, "WASHINGTON", "US chip curbs threaten China's AI race", "Reuters", "REPORTED", "N. America", None),
    (44, "AUSTIN", "Musk plans a million satellites for data centres", "Reuters", "REPORTED", "N. America", None),
]

REGIONS = ["N. America", "Middle East", "Europe", "Asia-Pacific",
           "Africa", "Oceania", "Sport", "Global"]
LEFT_OUT = [
    "Gaza strikes kill 10 (26 Nov)",
    "Bangkok refinery blast (26 Nov)",
    "Cairo tanker fire, 31 dead (25 Nov)",
    "SpaceX 1m-satellite approval (25 Nov)",
    "Musk's $18bn SpaceX share gift (26 Nov)",
    "Congo Ebola cases pass 12,021 (26 Nov)",
]
NUMBERS = [
    ("961,000", "peak without power"),
    ("675,000", "still out Friday morning"),
    ("$7.1bn", "record Thanksgiving online"),
    ("$12.9bn", "Black Friday forecast"),
    ("77,000", "UK net migration"),
    ("400,000", "special votes, NZ count"),
]
TIMELINE = [
    ("01:00", "NZ count lands"),
    ("05:12", "Iran warns Gulf"),
    ("09:25", "CPTPP talks agreed"),
    ("14:25", "Cloud One reported"),
    ("20:00", "Amazon walkouts spread"),
]


# ---------------------------------------------------------------- scenes
def scene_kuwait(d, x, y, w, h):
    """Desert air-defence base at dusk: sand, base blocks, drone, burst."""
    d.rectangle([x, y, x + w, y + h], fill=(216, 196, 154))
    d.rectangle([x, y, x + w, y + int(h * 0.55)], fill=(232, 204, 158))
    sun = (x + w - 34, y + 16)
    d.ellipse([sun[0] - 16, sun[1] - 16, sun[0] + 16, sun[1] + 16], fill=(214, 138, 66))
    # low base buildings
    d.rectangle([x + 12, y + h - 52, x + 88, y + h - 26], fill=(122, 102, 74))
    d.rectangle([x + 96, y + h - 44, x + 150, y + h - 26], fill=(102, 86, 62))
    d.rectangle([x + 158, y + h - 58, x + 226, y + h - 26], fill=(122, 102, 74))
    for bx in (24, 44, 64, 108, 128, 172, 196, 216):
        d.rectangle([x + bx, y + h - 44, x + bx + 8, y + h - 34], fill=(240, 214, 150))
    # radar dish on a mast
    d.line([x + 250, y + h - 58, x + 250, y + h - 96], fill=(70, 58, 40), width=3)
    d.pieslice([x + 238, y + h - 108, x + 266, y + h - 84], 200, 340, fill=(70, 58, 40))
    # drone: dark quad body with four rotors
    cx, cy = x + w // 2, y + 34
    d.ellipse([cx - 12, cy - 5, cx + 12, cy + 5], fill=(40, 40, 44))
    for dx, dy in ((-20, -8), (20, -8), (-20, 8), (20, 8)):
        d.line([cx + dx - 8, cy + dy, cx + dx + 8, cy + dy], fill=(40, 40, 44), width=2)
        d.ellipse([cx + dx - 3, cy + dy - 3, cx + dx + 3, cy + dy + 3], fill=(90, 90, 96))
    # explosion burst over the base: spiky star in hot colours
    import math as _math
    bx, by = x + 118, y + h - 66
    for r, col in ((30, (224, 122, 44)), (21, (240, 178, 60)), (12, (250, 226, 130))):
        pts = []
        for k in range(16):
            ang = k * _math.pi / 8
            rr = r if k % 2 == 0 else r * 0.45
            pts.append((bx + rr * _math.cos(ang), by + rr * _math.sin(ang)))
        d.polygon(pts, fill=col)
    # smoke puffs
    for sx, sy, sr in ((bx - 34, by - 26, 9), (bx + 30, by - 30, 11), (bx + 44, by - 14, 7)):
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(120, 110, 96))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(188, 164, 120))


def scene_cloud(d, x, y, w, h):
    """Server hall under a breached cloud: racks, cloud, warning mark."""
    d.rectangle([x, y, x + w, y + h], fill=(16, 42, 74))
    # server racks
    for i, rx in enumerate((14, 78, 142, 206)):
        d.rectangle([x + rx, y + h - 74, x + rx + 52, y + h - 18], fill=(28, 62, 100),
                    outline=(120, 160, 200), width=1)
        for row in range(4):
            ry = y + h - 66 + row * 13
            d.rectangle([x + rx + 7, ry, x + rx + 31, ry + 6], fill=(70, 140, 110) if row % 2 else (200, 90, 70))
            d.ellipse([x + rx + 38, ry, x + rx + 45, ry + 6], fill=(220, 200, 90))
    # big cloud, cracked open by a lightning strike
    cx, cy = x + w // 2 + 42, y + 40
    for ex, ey, er in ((-52, 6, 26), (-20, -8, 32), (16, -4, 30), (48, 8, 24)):
        d.ellipse([cx + ex - er, cy + ey - er, cx + ex + er, cy + ey + er], fill=(226, 232, 238))
    d.polygon([(cx - 14, cy - 18), (cx + 2, cy - 18), (cx - 6, cy + 2), (cx + 8, cy + 2),
               (cx - 12, cy + 30), (cx - 4, cy + 4), (cx - 18, cy + 4)], fill=(250, 214, 80))
    d.text((x + 12, y + 8), "CLOUD ONE", font=font(SANS_B, 13), fill=(150, 180, 210))


def scene_storm(d, x, y, w, h):
    """Nor'easter: slate sky, rain, lightning, dark houses, fallen pole."""
    d.rectangle([x, y, x + w, y + h], fill=(38, 52, 68))
    for ex, ey, er in ((30, 18, 26), (80, 8, 32), (150, 20, 28), (220, 10, 26), (270, 22, 22)):
        d.ellipse([x + ex - er, y + ey - er // 2, x + ex + er, y + ey + er // 2], fill=(22, 32, 46))
    # lightning bolt
    d.polygon([(x + 150, y + 26), (x + 168, y + 26), (x + 156, y + 62), (x + 172, y + 62),
               (x + 142, y + 104), (x + 152, y + 66), (x + 138, y + 66)], fill=(250, 214, 80))
    # rain
    for i in range(26):
        rx = x + 10 + (i * 37) % (w - 20)
        ry = y + 30 + (i * 23) % (h - 60)
        d.line([rx, ry, rx - 5, ry + 12], fill=(140, 170, 200), width=1)
    # houses, dark
    for hx, hw, hh in ((16, 62, 40), (92, 54, 32), (196, 66, 44), (268, 52, 34)):
        d.rectangle([x + hx, y + h - 26 - hh, x + hx + hw, y + h - 26], fill=(14, 20, 30))
        d.polygon([(x + hx - 4, y + h - 26 - hh), (x + hx + hw // 2, y + h - 44 - hh),
                   (x + hx + hw + 4, y + h - 26 - hh)], fill=(10, 15, 22))
        d.rectangle([x + hx + 10, y + h - 26 - hh + 10, x + hx + 20, y + h - 26 - hh + 20], fill=(250, 214, 80))
    # leaning power pole with sagging wire
    d.line([x + 250, y + h - 96, x + 262, y + h - 26], fill=(20, 26, 34), width=4)
    d.line([x + 150, y + h - 88, x + 250, y + h - 78], fill=(20, 26, 34), width=2)
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(24, 34, 48))


def tiny_icon(d, x, y, key, col=NAVY):
    """A small flat motif for a numbered card, drawn in a 30x30 box."""
    if key == "walkout":
        d.ellipse([x + 4, y + 4, x + 26, y + 26], outline=col, width=2)
        d.line([x + 4, y + 15, x + 26, y + 15], fill=col, width=1)
        d.ellipse([x + 12, y + 4, x + 18, y + 26], outline=col, width=1)
    elif key == "ballot":
        d.rectangle([x + 5, y + 10, x + 25, y + 26], outline=col, width=2)
        d.line([x + 8, y + 6, x + 13, y + 11, x + 24, y + 2], fill=col, width=2)
    elif key == "chess":
        d.ellipse([x + 11, y + 4, x + 19, y + 12], fill=col)
        d.polygon([(x + 8, y + 26), (x + 13, y + 12), (x + 17, y + 12), (x + 22, y + 26)], fill=col)
    elif key == "trophy":
        d.polygon([(x + 9, y + 5), (x + 21, y + 5), (x + 19, y + 16), (x + 11, y + 16)], fill=col)
        d.rectangle([x + 13, y + 16, x + 17, y + 22], fill=col)
        d.rectangle([x + 8, y + 22, x + 22, y + 25], fill=col)
    elif key == "mine":
        d.line([x + 6, y + 24, x + 20, y + 8], fill=col, width=3)
        d.line([x + 8, y + 8, x + 22, y + 10], fill=col, width=2)
    elif key == "flag":
        d.line([x + 8, y + 4, x + 8, y + 26], fill=col, width=2)
        d.polygon([(x + 8, y + 4), (x + 24, y + 9), (x + 8, y + 14)], fill=col)
    elif key == "missile":
        d.polygon([(x + 15, y + 3), (x + 21, y + 12), (x + 15, y + 20), (x + 9, y + 12)], fill=col)
        d.rectangle([x + 13, y + 20, x + 17, y + 26], fill=col)
    elif key == "gavel":
        d.line([x + 6, y + 24, x + 22, y + 8], fill=col, width=3)
        d.rectangle([x + 14, y + 4, x + 24, y + 10], fill=col)
    elif key == "plug":
        d.rectangle([x + 10, y + 4, x + 20, y + 16], outline=col, width=2)
        d.line([x + 13, y + 16, x + 13, y + 24], fill=col, width=2)
        d.line([x + 17, y + 16, x + 17, y + 24], fill=col, width=2)
    elif key == "ship":
        d.polygon([(x + 5, y + 18), (x + 25, y + 18), (x + 21, y + 25), (x + 9, y + 25)], fill=col)
        d.line([x + 15, y + 5, x + 15, y + 18], fill=col, width=2)
        d.polygon([(x + 15, y + 5), (x + 23, y + 13), (x + 15, y + 13)], fill=col)
    elif key == "helmet":
        d.ellipse([x + 5, y + 8, x + 25, y + 24], fill=col)
        d.rectangle([x + 4, y + 20, x + 26, y + 24], fill=col)
    else:
        d.ellipse([x + 8, y + 8, x + 22, y + 22], outline=col, width=2)
        d.text((x + 12, y + 10), "!", font=font(SANS_B, 12), fill=col)


ICONS = {4: "walkout", 5: "ballot", 6: "chess", 7: "trophy", 8: "mine",
         9: "flag", 10: "missile", 11: "gavel", 12: "plug", 13: "flag",
         14: "ship", 15: "helmet"}
SCENES = {1: scene_kuwait, 2: scene_cloud, 3: scene_storm}



# ---------------------------------------------------------------- layout
def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    x0, x1 = 16, W - 16
    cw = x1 - x0
    y = 14

    # masthead
    d.rectangle([x0, y, x1, y + 42], fill=NAVY)
    d.text((x0 + 14, y + 6), "THE WORLD IN ONE DAY", font=font(SERIF, 25), fill=(255, 255, 255))
    rh = "27 NOVEMBER 2026  •  44 STORIES  •  8 REGIONS  •  15 DRAWN SCENES"
    d.text((x1 - 14 - d.textlength(rh, font=font(SANS_B, 11)), y + 14), rh,
           font=font(SANS_B, 11), fill=(196, 210, 228))
    y += 42 + 6

    # date headline
    d.text((x0, y), "FRIDAY 27 NOVEMBER 2026", font=font(SERIF, 33), fill=INK)
    tag = "ONE DAY — ONE PAGE"
    d.text((x1 - d.textlength(tag, font=font(SANS_B, 11)), y + 13), tag,
           font=font(SANS_B, 11), fill=GREY)
    y += 48
    d.line([x0, y, x1, y], fill=INK, width=2)
    y += 5

    # red italic sub-headline naming the three top stories
    sub = ("Two Italians killed in Kuwait — the Air Force cloud is breached — "
           "and a Thanksgiving storm blacks out 961,000.")
    d.text((x0, y), sub, font=font(SERIF_IT, 17), fill=RED)
    y += 28

    # region pills with counts
    counts = {r: sum(1 for s in STORIES if s[5] == r) for r in REGIONS}
    px = x0
    pill_f = font(SANS_B, 11)
    for r in REGIONS:
        label = f"{r} {counts[r]}"
        pw = int(d.textlength(label, font=pill_f)) + 18
        rrect(d, [px, y, px + pw, y + 20], 10, outline=NAVY, width=1)
        d.text((px + 9, y + 3), label, font=pill_f, fill=NAVY)
        px += pw + 6
    y += 20 + 6

    # UTC timeline strip
    d.rectangle([x0, y, x1, y + 24], fill=NAVY2)
    tx = x0 + 10
    d.text((tx, y + 4), "TIMELINE (UTC)", font=font(SANS_B, 11), fill=(250, 214, 80))
    tx += int(d.textlength("TIMELINE (UTC)", font=font(SANS_B, 11))) + 16
    tf = font(SANS, 11)
    for t, ev in TIMELINE:
        item = f"{t}  {ev}"
        d.text((tx, y + 4), item, font=tf, fill=(255, 255, 255))
        tx += int(d.textlength(item, font=tf)) + 16
    y += 24 + 6

    # three large hero cards
    heroes = STORIES[:3]
    gap, hw = 8, (cw - 16) // 3
    hy = y
    hh = 168
    for i, s in enumerate(heroes):
        n, place, head, src, bdg, _reg, _pin = s
        hx = x0 + i * (hw + gap)
        d.rectangle([hx, hy, hx + hw, hy + hh], fill=PAPER, outline=LINE, width=1)
        SCENES[n](d, hx + 1, hy + 1, hw - 2, 92)
        num_disc(d, hx + 18, hy + 106, n, r=12)
        d.text((hx + 36, hy + 97), place, font=font(SANS_B, 11), fill=RED)
        lines = wrap(d, head, font(SANS_B, 13), hw - 24)
        ly = hy + 114
        for ln in lines[:2]:
            d.text((hx + 12, ly), ln, font=font(SANS_B, 13), fill=INK)
            ly += 15
        d.text((hx + 12, hy + hh - 16), f"Source: {src}", font=font(SANS, 10), fill=GREY)
        badge(d, hx + hw - 82, hy + hh - 19, bdg)
    y = hy + hh + 6

    # twelve small numbered cards, 4 columns x 3 rows
    small = STORIES[3:15]
    sw, sh, sg = (cw - 24) // 4, 56, 6
    sy = y
    for i, s in enumerate(small):
        n, place, head, src, bdg, _reg, _pin = s
        col, row = i % 4, i // 4
        cx = x0 + col * (sw + sg)
        cy = sy + row * (sh + sg)
        d.rectangle([cx, cy, cx + sw, cy + sh], fill=PAPER, outline=LINE, width=1)
        num_disc(d, cx + 14, cy + 12, n, r=10, fsize=10)
        tiny_icon(d, cx + sw - 32, cy + sh - 31, ICONS[n])
        d.text((cx + 28, cy + 4), place, font=font(SANS_B, 10), fill=RED)
        lines = wrap(d, head, font(SANS_B, 11), sw - 16)
        ly = cy + 20
        for ln in lines[:2]:
            d.text((cx + 8, ly), ln, font=font(SANS_B, 11), fill=INK)
            ly += 12
        d.text((cx + 8, cy + sh - 12), src, font=font(SANS, 9), fill=GREY)
    y = sy + 3 * sh + 2 * sg + 6

    # the day in numbers
    d.rectangle([x0, y, x1, y + 42], fill=(232, 226, 208))
    d.text((x0 + 10, y + 3), "THE DAY IN NUMBERS", font=font(SANS_B, 11), fill=NAVY)
    ny = y + 18
    segw = cw // 6
    for i, (num, lab) in enumerate(NUMBERS):
        sx = x0 + i * segw
        d.text((sx + 8, ny), num, font=font(SERIF, 14), fill=RED)
        d.text((sx + 8, ny + 18), lab, font=font(SANS, 9), fill=INK)
        if i:
            d.line([sx, y + 5, sx, y + 37], fill=LINE, width=1)
    y += 42 + 6

    # navy world map with dense red numbered pins
    my = y
    mh = 118
    d.rectangle([x0, my, x1, my + mh], fill=NAVY)
    d.text((x0 + 10, my + 5), "WHERE IT HAPPENED", font=font(SANS_B, 12), fill=(255, 255, 255))
    d.text((x1 - 10 - d.textlength("red pins = story numbers", font=font(SANS, 10)), my + 7),
           "red pins = story numbers", font=font(SANS, 10), fill=(196, 210, 228))
    map_x0, map_y0 = x0, my + 24
    map_w, map_h = cw, mh - 28
    land = NAVY3
    polys = [
        [(0.05, 0.12), (0.16, 0.05), (0.26, 0.10), (0.27, 0.30), (0.22, 0.48),
         (0.16, 0.52), (0.10, 0.42), (0.06, 0.28)],
        [(0.24, 0.55), (0.30, 0.52), (0.33, 0.62), (0.30, 0.85), (0.26, 0.92), (0.23, 0.72)],
        [(0.455, 0.10), (0.50, 0.05), (0.55, 0.12), (0.545, 0.25), (0.50, 0.32), (0.46, 0.24)],
        [(0.46, 0.38), (0.55, 0.34), (0.58, 0.48), (0.55, 0.78), (0.50, 0.86), (0.47, 0.62)],
        [(0.55, 0.08), (0.70, 0.04), (0.88, 0.08), (0.92, 0.22), (0.86, 0.42),
         (0.76, 0.48), (0.66, 0.40), (0.58, 0.28)],
        [(0.83, 0.72), (0.90, 0.68), (0.93, 0.80), (0.87, 0.90), (0.83, 0.84)],
    ]
    for poly in polys:
        d.polygon([(map_x0 + fx * map_w, map_y0 + fy * map_h) for fx, fy in poly], fill=land)
    for s in STORIES:
        if s[6] is None:
            continue
        fx, fy = s[6]
        num_disc(d, int(map_x0 + fx * map_w), int(map_y0 + fy * map_h), s[0], r=8, fsize=9)
    y = my + mh + 6

    # ALSO list: 29 more stories, two columns
    also = STORIES[15:]
    d.text((x0, y), f"ALSO ON FRIDAY 27 NOVEMBER — {len(also)} MORE STORIES",
           font=font(SANS_B, 12), fill=NAVY)
    y += 18
    af = font(SANS, 10)
    bf = font(SANS_B, 10)
    colw = (cw - 20) // 2
    rows = (len(also) + 1) // 2
    for i, s in enumerate(also):
        col, row = i // rows, i % rows
        ax = x0 + col * (colw + 20)
        ay = y + row * 12
        n, place, head, _src, _bdg, _reg, _pin = s
        d.text((ax, ay), f"{n}.", font=bf, fill=RED)
        pre = f"{n}. {place} — "
        prew = d.textlength(pre, font=bf)
        d.text((ax + d.textlength(f"{n}. ", font=bf), ay), place, font=bf, fill=INK)
        d.text((ax + prew, ay), head, font=af, fill=INK)
    y += rows * 12 + 4
    d.line([x0, y, x1, y], fill=LINE, width=1)
    y += 5

    # date check + left out + sources
    d.rectangle([x0, y, x1, y + 22], fill=NAVY)
    dc = ("DATE CHECK — Every story here happened, or was first reported, "
          "on Friday 27 November 2026.")
    d.text((x0 + 10, y + 4), dc, font=font(SANS_B, 11), fill=(255, 255, 255))
    y += 22 + 4
    lo = "LEFT OUT (other days): " + "; ".join(LEFT_OUT) + "."
    for ln in wrap(d, lo, font(SANS, 10), cw):
        d.text((x0, y), ln, font=font(SANS, 10), fill=GREY)
        y += 11
    y += 2
    srcs = ("Sources: Reuters, AP, AFP, ONS, Electoral Commission, KCNA, "
            "Chess.com, FIFA, Adobe, UNI Global, FAO / WFP, PowerOutage.us, "
            "Middle East Eye, Tech Times. Scenes are drawn illustrations, "
            "not photographs.")
    for ln in wrap(d, srcs, font(SANS, 10), cw):
        d.text((x0, y), ln, font=font(SANS, 10), fill=GREY)
        y += 11
    assert y <= H - 8, f"layout overflow: y={y}"
    img.save(OUT, optimize=True)
    print(f"wrote {OUT} {OUT.stat().st_size} bytes, y_end={y}")


if __name__ == "__main__":
    build()
