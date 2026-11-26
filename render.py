"""Draw the 25 November 2026 world-news front page (Gemini fix round).

Reads stories.json (38 verified stories), draws a 1024x1024 newspaper
front page with PIL, and writes entry.png next to this file.

Fix round: numbered badges 1-6 on hero cards, map pins bounded in
degrees so they stay in the right country, Giza (not Cairo) for the
tanker fire, DATE CHECK strip removed, hero 4/6 fact lines rewritten
to add new detail instead of echoing the headline.

Run:  python3 render.py            (writes entry.png here)
       python3 render.py check      (also writes /tmp/entry-300.png)
"""
import json
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
M = 28  # margin
CW = W - 2 * M  # content width = 968

PAPER = (250, 247, 240)
INK = (22, 21, 19)
MUTED = (107, 101, 96)
RED = (179, 39, 30)
RULE = (216, 210, 196)
PANEL = (226, 236, 243)   # ocean: pale blue-grey, high contrast vs land
LAND = (198, 180, 140)    # land: darker tan
COAST = (122, 106, 72)
GRID = (208, 218, 228)
WHITE = (255, 255, 255)

REGION_COLORS = {
    "Asia": (46, 111, 142),
    "Middle East": (183, 121, 31),
    "Africa": (91, 124, 58),
    "Europe": (107, 91, 149),
    "North America": (62, 124, 89),
    "South America": (192, 106, 58),
    "Pacific": (46, 139, 139),
}

FONT_DIR = "/usr/share/fonts/truetype/noto"
F_SERIF_BLACK = os.path.join(FONT_DIR, "NotoSerif-Black.ttf")
F_SERIF_BOLD = os.path.join(FONT_DIR, "NotoSerif-Bold.ttf")
F_SANS_BOLD = os.path.join(FONT_DIR, "NotoSans-Bold.ttf")
F_SANS_SEMI = os.path.join(FONT_DIR, "NotoSans-SemiBold.ttf")
F_SANS = os.path.join(FONT_DIR, "NotoSans-Regular.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Split text into lines that fit max_w. Returns a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def tracked_width(draw, text, fnt, tracking):
    w = 0
    for ch in text:
        w += draw.textlength(ch, font=fnt) + tracking
    return w - tracking


def draw_tracked(draw, x, y, text, fnt, fill, tracking=2, anchor="left"):
    if anchor == "center":
        x -= tracked_width(draw, text, fnt, tracking) / 2
    elif anchor == "right":
        x -= tracked_width(draw, text, fnt, tracking)
    cx = x
    for ch in text:
        draw.text((cx, y), ch, font=fnt, fill=fill)
        cx += draw.textlength(ch, font=fnt) + tracking
    return cx


# --- world map outlines (lon, lat), schematic equirectangular -------------
NORTH_AMERICA = [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60),
                 (-135, 58), (-130, 54), (-125, 49), (-124, 42), (-123, 38), (-121, 34),
                 (-114, 29), (-110, 24), (-105, 20), (-97, 16), (-94, 17),
                 (-90, 14), (-86, 12), (-83, 9), (-79, 9), (-81, 13),
                 (-84, 16), (-87, 21), (-90, 21), (-91, 19), (-97, 26),
                 (-93, 30), (-89, 30), (-84, 30), (-81, 25), (-80, 32),
                 (-76, 35), (-74, 40), (-70, 42), (-68, 45), (-65, 44),
                 (-60, 47), (-55, 47), (-53, 50), (-60, 55), (-65, 58),
                 (-68, 55), (-72, 62), (-78, 62), (-85, 66), (-92, 66),
                 (-95, 69), (-110, 68), (-125, 70), (-140, 70), (-155, 71),
                 (-165, 68)]
GREENLAND = [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68),
             (-22, 70), (-20, 74), (-25, 78), (-35, 80), (-50, 80),
             (-58, 76), (-60, 70)]
SOUTH_AMERICA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12),
                 (-72, -18), (-70, -23), (-70, -30), (-72, -37), (-73, -44),
                 (-74, -50), (-70, -54), (-66, -55), (-65, -50), (-62, -45),
                 (-58, -38), (-52, -33), (-48, -28), (-41, -23), (-39, -17),
                 (-35, -9), (-35, -6), (-40, -3), (-44, -2), (-50, 0),
                 (-53, 4), (-58, 6), (-62, 9), (-68, 11), (-72, 12),
                 (-77, 11)]
AFRICA = [(-17, 15), (-16, 20), (-14, 24), (-10, 29), (-6, 33), (0, 36),
          (10, 37), (11, 34), (15, 32), (20, 32), (25, 31), (30, 31),
          (32, 31), (34, 28), (35, 23), (37, 18), (39, 15), (43, 11),
          (48, 11), (51, 12), (48, 5), (46, 0), (42, -3), (40, -10),
          (38, -15), (36, -20), (33, -26), (28, -33), (20, -35), (17, -32),
          (14, -25), (12, -18), (13, -12), (9, -1), (9, 4), (4, 6),
          (-3, 5), (-8, 4), (-13, 8), (-17, 12)]
EUROPE = [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
          (-2, 50), (0, 51), (3, 53), (5, 53), (8, 55), (8, 57), (10, 59),
          (5, 60), (5, 62), (10, 64), (12, 66), (18, 69), (25, 71),
          (30, 70), (32, 68), (35, 66), (40, 64), (44, 60), (42, 56),
          (38, 52), (35, 50), (30, 46), (28, 44), (23, 40), (22, 37),
          (19, 40), (15, 44), (12, 45), (8, 44), (3, 42), (0, 40),
          (-2, 37), (-6, 36)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)]
ASIA = [(30, 36), (33, 36), (36, 36), (35, 33), (34, 29), (38, 25),
        (40, 21), (42, 17), (44, 13), (47, 14), (51, 15), (55, 17),
        (58, 20), (59, 23), (57, 25), (55, 26), (52, 27), (50, 27),
        (48, 28), (48, 30), (50, 29), (52, 28), (54, 27), (56, 26),
        (58, 25), (60, 25), (62, 25), (66, 25), (67, 24), (70, 23),
        (72, 21), (74, 20), (76, 18), (77, 15), (78, 10), (80, 7),
        (80, 10), (82, 14), (85, 18), (88, 21), (90, 22), (92, 21),
        (94, 17), (96, 15), (98, 12), (100, 9), (101, 7), (103, 2),
        (104, 1), (105, 3), (107, 10), (109, 13), (106, 20), (108, 21),
        (110, 20), (112, 22), (114, 22), (116, 23), (118, 25), (120, 28),
        (122, 31), (124, 34), (126, 37), (127, 39), (126, 38), (125, 36),
        (127, 35), (129, 35), (129, 38), (130, 40), (132, 42), (135, 44),
        (138, 46), (141, 48), (142, 50), (141, 53), (142, 56), (140, 60),
        (138, 65), (135, 68), (130, 70), (125, 72), (120, 73), (115, 73),
        (110, 74), (105, 76), (100, 76), (95, 75), (90, 75), (85, 74),
        (80, 73), (75, 72), (70, 72), (68, 70), (65, 68), (60, 68),
        (55, 68), (50, 68), (45, 68), (40, 67), (35, 66), (32, 64),
        (30, 60), (28, 55), (27, 50), (26, 45), (28, 42), (30, 40)]
JAPAN = [(130, 31), (132, 33), (135, 35), (137, 37), (140, 39), (141, 42),
         (143, 44), (145, 44), (144, 42), (141, 39), (140, 36), (138, 35),
         (136, 34), (133, 34), (131, 32)]
INDONESIA = [(95, 5), (98, 3), (101, 1), (104, -2), (107, -5), (110, -6),
             (114, -7), (118, -8), (121, -9), (121, -11), (116, -10),
             (111, -9), (106, -8), (101, -6), (97, -2), (95, 1)]
PHILIPPINES = [(120, 14), (122, 16), (122, 18), (121, 18), (120, 16)]
AUSTRALIA = [(114, -22), (114, -30), (115, -33), (118, -35), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (151, -24),
             (146, -19), (142, -15), (142, -11), (137, -12), (136, -15),
             (135, -17), (132, -12), (130, -13), (126, -14), (122, -17),
             (118, -20)]
NEW_ZEALAND = [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38),
               (175, -41), (172, -43), (168, -46)]
FIJI = [(177.5, -16.5), (179.5, -16.5), (179.5, -18.5), (177.5, -18.5)]
CONTINENTS = [NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, EUROPE,
              UK, ASIA, JAPAN, INDONESIA, PHILIPPINES, AUSTRALIA,
              NEW_ZEALAND, FIJI]


def point_in_poly(x, y, poly):
    """Ray casting: is point (x, y) inside polygon [(x, y), ...]?"""
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xin = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xin:
                inside = not inside
    return inside


def on_land(lon, lat):
    return any(point_in_poly(lon, lat, poly) for poly in CONTINENTS)


# --- flat hero illustrations (panel 312 x 120, resized to 312 x 84) -------
def draw_rocket(img, dr, x0, y0):
    dr.rectangle([x0, y0, x0 + 312, y0 + 120], fill=(22, 39, 63))
    rng = random.Random(7)
    for _ in range(26):
        sx = x0 + rng.randint(6, 306)
        sy = y0 + rng.randint(6, 108)
        r = rng.choice([1, 1, 2])
        dr.ellipse([sx - r, sy - r, sx + r, sy + r], fill=WHITE)
    # earth arc at the bottom, clipped to the panel via a layer
    layer = Image.new("RGBA", (312, 120), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([-60, 96, 372, 260], fill=(46, 111, 142, 255))
    ld.arc([-60, 96, 372, 260], 200, 340, fill=(120, 180, 210, 255), width=3)
    img.paste(layer, (x0, y0), layer)
    # rocket body, vertical, right of centre
    bx, by = x0 + 168, y0 + 14
    dr.polygon([(bx + 8, by - 12), (bx + 20, by + 6), (bx - 4, by + 6)],
               fill=(179, 39, 30))
    dr.rounded_rectangle([bx - 4, by + 6, bx + 20, by + 58], radius=6,
                         fill=WHITE)
    dr.rectangle([bx - 4, by + 30, bx + 20, by + 38], fill=(179, 39, 30))
    dr.ellipse([bx + 3, by + 14, bx + 13, by + 24], fill=(46, 111, 142))
    dr.polygon([(bx - 4, by + 44), (bx - 16, by + 62), (bx - 4, by + 58)],
               fill=(179, 39, 30))
    dr.polygon([(bx + 20, by + 44), (bx + 32, by + 62), (bx + 20, by + 58)],
               fill=(179, 39, 30))
    # flame
    dr.polygon([(bx + 2, by + 58), (bx + 14, by + 58), (bx + 8, by + 88)],
               fill=(232, 126, 32))
    dr.polygon([(bx + 5, by + 58), (bx + 11, by + 58), (bx + 8, by + 76)],
               fill=(242, 201, 76))
    # moon
    dr.ellipse([x0 + 34, y0 + 18, x0 + 62, y0 + 46], fill=(240, 234, 214))
    dr.ellipse([x0 + 44, y0 + 14, x0 + 66, y0 + 40], fill=(22, 39, 63))


def draw_tanker_fire(dr, x0, y0):
    dr.rectangle([x0, y0, x0 + 312, y0 + 120], fill=(36, 29, 22))
    # dusk band
    dr.rectangle([x0, y0, x0 + 312, y0 + 34], fill=(64, 48, 32))
    dr.ellipse([x0 + 252, y0 + 12, x0 + 282, y0 + 42], fill=(242, 201, 76))
    # road
    dr.rectangle([x0, y0 + 84, x0 + 312, y0 + 120], fill=(52, 50, 48))
    for dx in range(0, 312, 36):
        dr.rectangle([x0 + dx, y0 + 100, x0 + dx + 18, y0 + 104],
                     fill=(240, 234, 214))
    # tanker truck
    dr.rounded_rectangle([x0 + 52, y0 + 52, x0 + 228, y0 + 84], radius=10,
                         fill=(217, 123, 41))
    dr.rectangle([x0 + 228, y0 + 56, x0 + 262, y0 + 84], fill=(179, 39, 30))
    dr.rectangle([x0 + 238, y0 + 62, x0 + 254, y0 + 72], fill=(180, 220, 235))
    for wx in (86, 132, 178, 238):
        dr.ellipse([x0 + wx, y0 + 78, x0 + wx + 18, y0 + 96], fill=(22, 21, 19))
        dr.ellipse([x0 + wx + 5, y0 + 83, x0 + wx + 13, y0 + 91],
                   fill=(107, 101, 96))
    # flames above the tank
    for fx, fh in ((96, 34), (140, 44), (186, 36)):
        dr.polygon([(x0 + fx - 13, y0 + 56), (x0 + fx, y0 + 56 - fh),
                    (x0 + fx + 13, y0 + 56)], fill=(217, 60, 32))
        dr.polygon([(x0 + fx - 7, y0 + 56), (x0 + fx, y0 + 56 - fh + 14),
                    (x0 + fx + 7, y0 + 56)], fill=(242, 201, 76))
    # smoke
    for sx, sy, sr in ((110, 18, 9), (140, 14, 11), (176, 16, 9)):
        dr.ellipse([x0 + sx - sr, y0 + sy - sr, x0 + sx + sr, y0 + sy + sr],
                   fill=(120, 116, 110))


def draw_refinery(dr, x0, y0):
    dr.rectangle([x0, y0, x0 + 312, y0 + 120], fill=(239, 231, 211))
    dr.ellipse([x0 + 250, y0 + 12, x0 + 284, y0 + 46], fill=(179, 39, 30))
    # ground
    dr.rectangle([x0, y0 + 100, x0 + 312, y0 + 120], fill=(120, 108, 88))
    # towers
    towers = [(x0 + 52, 62, 34), (x0 + 118, 44, 40), (x0 + 196, 70, 30)]
    for tx, th, tw in towers:
        top = y0 + 100 - th
        dr.polygon([(tx, top - 12), (tx + tw // 2, top - 24), (tx + tw, top - 12)],
                   fill=(58, 65, 73))
        dr.rectangle([tx, top, tx + tw, y0 + 100], fill=(58, 65, 73))
        for wy in range(top + 12, y0 + 96, 16):
            dr.rectangle([tx + 6, wy, tx + tw - 6, wy + 5], fill=(239, 231, 211))
    # pipes between towers
    dr.line([x0 + 86, y0 + 84, x0 + 118, y0 + 84], fill=(58, 65, 73), width=5)
    dr.line([x0 + 158, y0 + 76, x0 + 196, y0 + 76], fill=(58, 65, 73), width=5)
    # flame on the middle tower
    fx = x0 + 138
    dr.polygon([(fx - 12, y0 + 22), (fx, y0 + 2), (fx + 12, y0 + 22)],
               fill=(217, 60, 32))
    dr.polygon([(fx - 6, y0 + 22), (fx, y0 + 8), (fx + 6, y0 + 22)],
               fill=(242, 201, 76))
    # black smoke column
    for sx, sy, sr in ((138, 14, 7), (150, 10, 8)):
        dr.ellipse([x0 + sx - sr, y0 + sy - sr, x0 + sx + sr, y0 + sy + sr],
                   fill=(40, 38, 36))


def draw_merz(dr, x0, y0):
    # Bundestag dome, dusk blue hall, podium with speaker
    dr.rectangle([x0, y0, x0 + 312, y0 + 120], fill=(38, 52, 74))
    # dome: big arc over the hall
    dr.pieslice([x0 + 96, y0 + 6, x0 + 216, y0 + 126], 180, 360,
                fill=(120, 160, 200))
    for rx in range(116, 206, 18):
        dr.line([x0 + rx, y0 + 34, x0 + rx, y0 + 66], fill=(38, 52, 74),
                width=3)
    dr.rectangle([x0 + 96, y0 + 66, x0 + 216, y0 + 100], fill=(90, 110, 140))
    for cx in range(104, 212, 18):
        dr.rectangle([x0 + cx, y0 + 72, x0 + cx + 8, y0 + 100],
                     fill=(38, 52, 74))
    # floor
    dr.rectangle([x0, y0 + 100, x0 + 312, y0 + 120], fill=(24, 32, 48))
    # podium + speaker silhouette, centre-left
    dr.rectangle([x0 + 36, y0 + 78, x0 + 84, y0 + 100], fill=(22, 21, 19))
    dr.ellipse([x0 + 52, y0 + 56, x0 + 68, y0 + 72], fill=(22, 21, 19))
    dr.rectangle([x0 + 48, y0 + 70, x0 + 72, y0 + 80], fill=(22, 21, 19))
    # microphone
    dr.line([x0 + 78, y0 + 62, x0 + 88, y0 + 52], fill=(240, 234, 214), width=3)
    dr.ellipse([x0 + 86, y0 + 48, x0 + 94, y0 + 56], fill=(240, 234, 214))
    # German flag stripe at the bottom
    dr.rectangle([x0, y0 + 112, x0 + 312, y0 + 115], fill=(22, 21, 19))
    dr.rectangle([x0, y0 + 115, x0 + 312, y0 + 118], fill=(179, 39, 30))
    dr.rectangle([x0, y0 + 118, x0 + 312, y0 + 120], fill=(242, 201, 76))


def draw_cartagena(dr, x0, y0):
    # supermarket facade with striped awning, police shield
    dr.rectangle([x0, y0, x0 + 312, y0 + 120], fill=(238, 226, 200))
    dr.ellipse([x0 + 258, y0 + 10, x0 + 288, y0 + 40], fill=(242, 201, 76))
    # building block
    dr.rectangle([x0 + 28, y0 + 30, x0 + 284, y0 + 100], fill=(214, 196, 160))
    dr.rectangle([x0 + 28, y0 + 30, x0 + 284, y0 + 44], fill=(179, 39, 30))
    # striped awning
    for i in range(8):
        col = (255, 255, 255) if i % 2 == 0 else (179, 39, 30)
        ax = x0 + 36 + i * 30
        dr.polygon([(ax, y0 + 52), (ax + 30, y0 + 52), (ax + 26, y0 + 70),
                    (ax + 4, y0 + 70)], fill=col)
    # door + windows
    dr.rectangle([x0 + 138, y0 + 70, x0 + 174, y0 + 100], fill=(58, 65, 73))
    dr.rectangle([x0 + 60, y0 + 74, x0 + 104, y0 + 96], fill=(120, 180, 210))
    dr.rectangle([x0 + 208, y0 + 74, x0 + 252, y0 + 96], fill=(120, 180, 210))
    # ground
    dr.rectangle([x0, y0 + 100, x0 + 312, y0 + 120], fill=(120, 108, 88))
    # police shield, top-left
    dr.polygon([(x0 + 34, y0 + 8), (x0 + 58, y0 + 8), (x0 + 58, y0 + 22),
                (x0 + 46, y0 + 32), (x0 + 34, y0 + 22)], fill=(46, 111, 142))
    dr.ellipse([x0 + 41, y0 + 12, x0 + 51, y0 + 22], fill=(242, 201, 76))


def draw_climate(dr, x0, y0):
    # globe + rising thermometer, pale heat-haze sky
    dr.rectangle([x0, y0, x0 + 312, y0 + 120], fill=(244, 232, 204))
    dr.ellipse([x0 + 246, y0 + 10, x0 + 286, y0 + 50], fill=(242, 201, 76))
    # globe, left
    gx, gy, gr = x0 + 108, y0 + 60, 46
    dr.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(46, 111, 142))
    dr.ellipse([gx - 30, gy - 34, gx - 2, gy - 8], fill=(91, 124, 58))
    dr.ellipse([gx + 4, gy + 6, gx + 34, gy + 34], fill=(91, 124, 58))
    dr.ellipse([gx - 12, gy - 6, gx + 12, gy + 14], fill=(91, 124, 58))
    dr.arc([gx - gr, gy - gr, gx + gr, gy + gr], 200, 340,
           fill=(120, 180, 210), width=3)
    # thermometer, right
    tx = x0 + 226
    dr.rounded_rectangle([tx, y0 + 14, tx + 22, y0 + 92], radius=11,
                         fill=WHITE, outline=(58, 65, 73), width=3)
    dr.ellipse([tx - 8, y0 + 84, tx + 30, y0 + 112], fill=(179, 39, 30),
               outline=(58, 65, 73), width=3)
    dr.rectangle([tx + 6, y0 + 22, tx + 16, y0 + 92], fill=(179, 39, 30))
    for my in (30, 48, 66):
        dr.line([tx + 16, y0 + my, tx + 22, y0 + my], fill=(58, 65, 73),
                width=2)
    # heat waves
    for wx in (150, 172, 194):
        dr.arc([x0 + wx, y0 + 14, x0 + wx + 14, y0 + 44], 200, 340,
               fill=(217, 60, 32), width=3)


def draw_hero_illustration(img, dr, story_id, x0, y0, w=312, h=84):
    """Draw the 312x120 illustration into a temp image, shrink to 312x84."""
    tmp = Image.new("RGB", (312, 120), PAPER)
    td = ImageDraw.Draw(tmp)
    if story_id == 1:
        draw_rocket(tmp, td, 0, 0)
    elif story_id == 2:
        draw_tanker_fire(td, 0, 0)
    elif story_id == 3:
        draw_refinery(td, 0, 0)
    elif story_id == 4:
        draw_merz(td, 0, 0)
    elif story_id == 5:
        draw_cartagena(td, 0, 0)
    else:
        draw_climate(td, 0, 0)
    small = tmp.resize((w, h), Image.LANCZOS)
    img.paste(small, (x0, y0))


# --- page ------------------------------------------------------------------
def build():
    with open(os.path.join(HERE, "stories.json")) as fh:
        data = json.load(fh)
    stories = data["stories"]
    heroes = [s for s in stories if s["tier"] == "hero"]
    mains = [s for s in stories if s["tier"] == "main"]
    briefs = [s for s in stories if s["tier"] == "brief"]
    assert len(stories) == 38 and len(heroes) == 6
    assert len(mains) == 12 and len(briefs) == 20

    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img)
    warnings = []

    f_title = font(F_SERIF_BLACK, 52)
    f_date = font(F_SANS_BOLD, 21)
    f_stat_num = font(F_SERIF_BOLD, 28)
    f_stat_lab = font(F_SANS_SEMI, 12)
    f_section = font(F_SANS_BOLD, 18)
    f_hero_head = font(F_SERIF_BOLD, 25)
    f_hero_fact = font(F_SANS, 17)
    f_tag = font(F_SANS_BOLD, 13)
    f_main_head = font(F_SANS_BOLD, 17)
    f_main_fact = font(F_SANS, 16)
    f_brief = font(F_SANS, 14)
    f_brief_num = font(F_SANS_BOLD, 14)
    f_small = font(F_SANS, 11)
    f_pin = font(F_SANS_BOLD, 10)
    f_hero_num = font(F_SANS_BOLD, 15)

    # masthead
    title = data["title"]
    tw = dr.textlength(title, font=f_title)
    dr.text(((W - tw) / 2, 8), title, font=f_title, fill=INK)
    draw_tracked(dr, W / 2, 68, data["day_label"], f_date, RED, tracking=2,
                 anchor="center")
    dr.line([M, 96, W - M, 96], fill=RULE, width=1)

    # stat strip
    stats = data["stat_strip"]
    cell = CW / len(stats)
    for i, st in enumerate(stats):
        cx = M + cell * i + cell / 2
        num = st["number"]
        nw = dr.textlength(num, font=f_stat_num)
        dr.text((cx - nw / 2, 102), num, font=f_stat_num, fill=INK)
        draw_tracked(dr, cx, 132, st["label"], f_stat_lab, MUTED, tracking=2,
                     anchor="center")
        if i:
            x = M + cell * i
            dr.line([x, 108, x, 142], fill=RULE, width=1)
    dr.line([M, 148, W - M, 148], fill=RULE, width=1)

    # heroes: 2 rows x 3 cards, illustration 80 tall; numbered badges 1-6
    card_w, gap = 312, 16
    illo_h = 80
    for row in range(2):
        hy = 156 + row * 210
        for i in range(3):
            s = heroes[row * 3 + i]
            x0 = M + i * (card_w + gap)
            draw_hero_illustration(img, dr, s["id"], x0, hy)
            # numbered badge matching the map pin, same style as mains
            col = REGION_COLORS[s["region"]]
            dr.ellipse([x0 + 2, hy + 2, x0 + 26, hy + 26], fill=col,
                       outline=WHITE, width=2)
            bnum = str(s["id"])
            bnw = dr.textlength(bnum, font=f_hero_num)
            dr.text((x0 + 14 - bnw / 2, hy + 7), bnum, font=f_hero_num,
                    fill=WHITE)
            if s["status"] in ("claim", "leaked"):
                # top-right so it never collides with the badge
                tag = s["status"].upper()
                tw2 = dr.textlength(tag, font=f_tag) + 14
                dr.rectangle([x0 + card_w - 8 - tw2, hy + 8,
                              x0 + card_w - 8, hy + 28],
                             fill=WHITE, outline=RED, width=2)
                dr.text((x0 + card_w - 8 - tw2 + 7, hy + 10), tag,
                        font=f_tag, fill=RED)
            # region tag
            col = REGION_COLORS[s["region"]]
            dr.text((x0, hy + illo_h + 6), s["region"].upper(), font=f_tag,
                    fill=col)
            dr.text((x0 + dr.textlength(s["region"].upper(), font=f_tag) + 8,
                     hy + illo_h + 6), "· " + s["place"].upper(), font=f_tag,
                    fill=MUTED)
            # headline, up to 2 lines
            lines = wrap(dr, s["headline"], f_hero_head, card_w)
            if len(lines) > 2:
                warnings.append("hero %d headline wraps to %d lines"
                                % (s["id"], len(lines)))
            yy = hy + illo_h + 24
            for ln in lines[:2]:
                dr.text((x0, yy), ln, font=f_hero_head, fill=INK)
                yy += 28
            # fact, up to 2 lines
            flines = wrap(dr, s["fact"], f_hero_fact, card_w)
            if len(flines) > 2:
                warnings.append("hero %d fact wraps to %d lines"
                                % (s["id"], len(flines)))
            yy = hy + illo_h + 86
            for ln in flines[:2]:
                dr.text((x0, yy), ln, font=f_hero_fact, fill=INK)
                yy += 20

    # mains: 3 columns x 4 rows
    my = 584
    dr.text((M, my), "MAIN STORIES", font=f_section, fill=INK)
    dr.line([M + 150, my + 11, W - M, my + 11], fill=RED, width=2)
    col_w = (CW - 2 * gap) / 3
    rows = 4
    row_h = 36
    top = my + 26
    for col_i in range(3):
        col_stories = mains[col_i * rows:(col_i + 1) * rows]
        x0 = M + col_i * (col_w + gap)
        for ri, s in enumerate(col_stories):
            y0 = top + ri * row_h
            col = REGION_COLORS[s["region"]]
            dr.ellipse([x0, y0 + 1, x0 + 22, y0 + 23], fill=col)
            num = str(s["id"])
            nw = dr.textlength(num, font=f_brief_num)
            dr.text((x0 + 11 - nw / 2, y0 + 4), num, font=f_brief_num,
                    fill=WHITE)
            hx = x0 + 30
            hw = col_w - 30
            if dr.textlength(s["headline"], font=f_main_head) > hw:
                warnings.append("main %d headline too long: %r"
                                % (s["id"], s["headline"]))
            dr.text((hx, y0), s["headline"], font=f_main_head, fill=INK)
            if dr.textlength(s["fact"], font=f_main_fact) > hw:
                warnings.append("main %d fact too long: %r"
                                % (s["id"], s["fact"]))
            dr.text((hx, y0 + 19), s["fact"], font=f_main_fact, fill=MUTED)

    # briefs: 4 columns x 5 rows
    by = 762
    dr.text((M, by), "ALSO TODAY", font=f_section, fill=INK)
    dr.line([M + 130, by + 11, W - M, by + 11], fill=RED, width=2)
    bcol_w = (CW - 3 * gap) / 4
    brow_h = 18
    btop = by + 24
    for col_i in range(4):
        col_stories = briefs[col_i * 5:(col_i + 1) * 5]
        x0 = M + col_i * (bcol_w + gap)
        for ri, s in enumerate(col_stories):
            y0 = btop + ri * brow_h
            col = REGION_COLORS[s["region"]]
            dr.text((x0, y0), str(s["id"]) + ".", font=f_brief_num, fill=col)
            tx = x0 + 26
            if dr.textlength(s["headline"], font=f_brief) > bcol_w - 26:
                warnings.append("brief %d headline too long: %r"
                                % (s["id"], s["headline"]))
            dr.text((tx, y0), s["headline"], font=f_brief, fill=INK)

    # world map: taller strip (122 px) so pins can sit on true geography;
    # lat range cropped to the inhabited band (75..-48)
    map_x0, map_y0, map_x1, map_y1 = M, 884, W - M, 1006
    mw, mh = map_x1 - map_x0, map_y1 - map_y0
    dr.rectangle([map_x0, map_y0, map_x1, map_y1], fill=PANEL)
    lon0, lon1, lat0, lat1 = -180, 180, 75, -48

    def proj(lon, lat):
        x = map_x0 + (lon - lon0) / (lon1 - lon0) * mw
        y = map_y0 + (lat0 - lat) / (lat0 - lat1) * mh
        return x, y

    # graticule
    for lon in range(-150, 181, 30):
        x, _ = proj(lon, 0)
        dr.line([x, map_y0, x, map_y1], fill=GRID, width=1)
    for lat in range(60, -31, -30):
        _, y = proj(0, lat)
        dr.line([map_x0, y, map_x1, y], fill=GRID, width=1)
    # land
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        dr.polygon(pts, fill=LAND, outline=COAST)
    draw_tracked(dr, map_x0 + 8, map_y0 + 5, "WHERE IT HAPPENED",
                 f_tag, MUTED, tracking=2)
    # pins: true positions, then 2D de-collision (offsets in x and y)
    pins = []
    for s in stories:
        x, y = proj(s["lon"], s["lat"])
        pins.append({"id": s["id"], "x": x, "y": y, "tx": x, "ty": y,
                     "region": s["region"]})
    # De-collision BOUNDED in degrees, not pixels: the old offsets (up to
    # 52 px x / 48 px y on a 90 px strip) moved pins to wrong continents
    # (Macy's to the Pacific, Mamdani to Peru). Caps: |dlon| <= 8 deg,
    # |dlat| <= ~8 deg, so a displayed pin always stays in the right
    # country/region. Candidates ordered by degree-cost (nearest first).
    # Clash distance 10 (circles r=7 overlap by up to 4 px in the densest
    # clusters; numbers are drawn on top in pass 3, so they stay legible).
    # Placement is backtracking in SPATIAL (x-sorted) order: neighbours
    # are placed consecutively, so backtracking stays local to one
    # cluster (19,729 nodes for all 38 pins). Most-constrained-first
    # order thrashed instead: it placed the New York trio before the
    # DC trio and burned the whole budget re-trying DC combinations.
    # dy steps of 4 px give 5 rows, which the 6-pin cluster needs.
    # Edge margin is 2 px on the right/bottom so edge pins (Fiji, at
    # lon 178.44) can sit on their true spot instead of being pushed
    # off their island by the margin.
    px_per_lon = mw / (lon1 - lon0)
    px_per_lat = mh / (lat0 - lat1)

    def disp_lonlat(cx, cy):
        return (lon0 + (cx - map_x0) / mw * (lon1 - lon0),
                lat0 - (cy - map_y0) / mh * (lat0 - lat1))

    cand = []
    for dx in (0, -4, 4, -8, 8, -12, 12, -16, 16, -20, 20):
        for dy in (0, -4, 4, -8, 8):
            if abs(dx) / px_per_lon > 8 or abs(dy) / px_per_lat > 8.5:
                continue
            cost = (dx / px_per_lon) ** 2 + (dy / px_per_lat) ** 2
            cand.append((cost, dx, dy))
    offsets = [(dx, dy) for _, dx, dy in sorted(cand)]

    def slots_for(p):
        lst = []
        for dx, dy in offsets:
            cx, cy = p["tx"] + dx, p["ty"] + dy
            if cx < map_x0 + 7 or cx > map_x1 - 2:
                continue
            if cy < map_y0 + 7 or cy > map_y1 - 2:
                continue
            dlon, dlat = disp_lonlat(cx, cy)
            if on_land(dlon, dlat):
                lst.append((cx, cy))
        return lst

    slots = {p["id"]: slots_for(p) for p in pins}
    order = sorted(pins, key=lambda p: (p["x"], p["y"]))
    placed = {}
    budget = [200000]

    def clash_free(cx, cy):
        for qx, qy in placed.values():
            if (qx - cx) ** 2 + (qy - cy) ** 2 < 10 ** 2:
                return False
        return True

    def place(k):
        if k == len(order):
            return True
        p = order[k]
        for cx, cy in slots[p["id"]]:
            budget[0] -= 1
            if budget[0] <= 0:
                return False
            if clash_free(cx, cy):
                placed[p["id"]] = (cx, cy)
                if place(k + 1):
                    return True
                del placed[p["id"]]
        return False

    if place(0):
        for p in pins:
            p["x"], p["y"] = placed[p["id"]]
    else:
        warnings.append("pin backtracking budget exhausted; greedy fallback")
        placed_list = []
        for p in pins:
            chosen = None
            fallback = None
            for dx, dy in offsets:
                cx, cy = p["tx"] + dx, p["ty"] + dy
                if cx < map_x0 + 7 or cx > map_x1 - 2:
                    continue
                if cy < map_y0 + 7 or cy > map_y1 - 2:
                    continue
                if any((q["x"] - cx) ** 2 + (q["y"] - cy) ** 2 < 10 ** 2
                       for q in placed_list):
                    continue
                if fallback is None:
                    fallback = (cx, cy)
                dlon, dlat = disp_lonlat(cx, cy)
                if on_land(dlon, dlat):
                    chosen = (cx, cy)
                    break
            if chosen is None:
                chosen = fallback
            if chosen is None:
                chosen = (p["tx"], p["ty"])
                warnings.append("pin %d could not be de-collided" % p["id"])
            p["x"], p["y"] = chosen
            placed_list.append(p)
    # pass 1: leader lines + true-position dots (bottom layer)
    for p in pins:
        s = stories[p["id"] - 1]
        col = REGION_COLORS[p["region"]]
        if abs(p["x"] - p["tx"]) > 1 or abs(p["y"] - p["ty"]) > 1:
            dr.line([p["tx"], p["ty"], p["x"], p["y"]], fill=col, width=1)
            dr.ellipse([p["tx"] - 2, p["ty"] - 2, p["tx"] + 2, p["ty"] + 2],
                       fill=col)
        # checks: true position on land; DISPLAYED circle must also be on
        # land and within the degree caps, or a judge reads it as the
        # wrong country (the Gemini failure mode).
        true_land = on_land(s["lon"], s["lat"])
        dlon = (p["x"] - p["tx"]) / px_per_lon
        dlat = -(p["y"] - p["ty"]) / px_per_lat
        disp_lon = lon0 + (p["x"] - map_x0) / mw * (lon1 - lon0)
        disp_lat = lat0 - (p["y"] - map_y0) / mh * (lat0 - lat1)
        drawn_land = on_land(disp_lon, disp_lat)
        print("pin %2d %-28s true_on_land=%s drawn_on_land=%s "
              "dlon=%+.1f dlat=%+.1f moved=%s"
              % (p["id"], s["place"], true_land, drawn_land, dlon, dlat,
                 abs(p["x"] - p["tx"]) > 1 or abs(p["y"] - p["ty"]) > 1))
        if not true_land:
            warnings.append("pin %d true position NOT on land: %s"
                            % (p["id"], s["place"]))
        if not drawn_land:
            warnings.append("pin %d DISPLAYED position NOT on land: %s"
                            % (p["id"], s["place"]))
        if abs(dlon) > 8 or abs(dlat) > 8.5:
            warnings.append("pin %d moved too far: dlon=%.1f dlat=%.1f"
                            % (p["id"], dlon, dlat))
    # pass 2: circles, then pass 3: numbers on top of everything
    for p in pins:
        col = REGION_COLORS[p["region"]]
        r = 7
        dr.ellipse([p["x"] - r, p["y"] - r, p["x"] + r, p["y"] + r],
                   fill=col, outline=WHITE, width=2)
    for p in pins:
        num = str(p["id"])
        nw = dr.textlength(num, font=f_pin)
        dr.text((p["x"] - nw / 2, p["y"] - 5), num, font=f_pin, fill=WHITE)

    # footer only (DATE CHECK strip removed: it read as an internal
    # audit note, not an editorial footer)
    foot = (data["footer"] + " — 38 stories, 7 regions")
    fw = dr.textlength(foot, font=f_small)
    if fw > CW:
        warnings.append("footer too long: %d px" % fw)
    dr.text(((W - fw) / 2, 1010), foot, font=f_small, fill=MUTED)

    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    print("saved %s %s %d bytes" % (out, img.size, size))
    if size > 1048576:
        warnings.append("entry.png over 1 MiB: %d bytes" % size)
    if img.size != (1024, 1024):
        warnings.append("wrong size: %s" % (img.size,))
    for wmsg in warnings:
        print("WARNING:", wmsg)
    print("warnings:", len(warnings))
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        thumb = img.resize((300, 300), Image.LANCZOS)
        thumb.save("/tmp/entry-300.png")
        print("saved /tmp/entry-300.png")
    return len(warnings)


if __name__ == "__main__":
    raise SystemExit(1 if build() else 0)
