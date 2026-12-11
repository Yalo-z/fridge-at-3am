#!/usr/bin/env python3
"""The Fridge at 3 A.M. — one 1024x1024 PNG, Python standard library only.

Story: the milk carton is on night guard duty. Its flashlight catches the
cake, a slice freshly missing, sweating and whistling innocently over a
trail of crumbs, while the pickles run their poker game on the shelf below.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)

# palette
INK = (24, 28, 48)
NAVY = (13, 18, 43)
NAVY2 = (27, 34, 72)
CREAM = (255, 246, 214)
ICE = (196, 232, 240)
ICE2 = (142, 205, 226)
WHITE = (255, 255, 255)
MILK_BLUE = (58, 124, 214)
PINK = (244, 114, 182)
PINK_D = (219, 39, 119)
SPONGE = (255, 205, 130)
CHOCO = (120, 66, 38)
RED = (220, 38, 38)
YELLOW = (250, 204, 21)
GREEN = (74, 222, 128)
GREEN_D = (22, 163, 74)
BROWN = (146, 90, 48)
ORANGE = (251, 146, 60)
GREY = (100, 116, 139)


def blend(i, c, a):
    if a >= 255:
        px[i:i + 3] = bytes(c)
    elif a > 0:
        px[i] = (c[0] * a + px[i] * (255 - a)) // 255
        px[i + 1] = (c[1] * a + px[i + 1] * (255 - a)) // 255
        px[i + 2] = (c[2] * a + px[i + 2] * (255 - a)) // 255


def rect(x0, y0, x1, y1, c, a=255):
    x0, y0 = max(0, int(x0)), max(0, int(y0))
    x1, y1 = min(W - 1, int(x1)), min(H - 1, int(y1))
    row = bytes(c) * (x1 - x0 + 1)
    for y in range(y0, y1 + 1):
        i = (y * W + x0) * 3
        if a >= 255:
            px[i:i + len(row)] = row
        else:
            for x in range(x0, x1 + 1):
                blend((y * W + x) * 3, c, a)


def ellipse(cx, cy, rx, ry, c, a=255):
    for y in range(max(0, int(cy - ry)), min(H - 1, int(cy + ry)) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(cx - dx, y, cx + dx, y, c, a)


def circle(cx, cy, r, c, a=255):
    ellipse(cx, cy, r, r, c, a)


def rrect(x0, y0, x1, y1, r, c, a=255):
    rect(x0 + r, y0, x1 - r, y1, c, a)
    rect(x0, y0 + r, x1, y1 - r, c, a)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c, a)


def poly(pts, c, a=255):
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H - 1, int(max(ys))) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(xs[i], y, xs[i + 1], y, c, a)


def line(x1, y1, x2, y2, w, c, a=255):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c, a)


def polyline(pts, w, c, a=255, close=False):
    seq = pts + ([pts[0]] if close else [])
    for i in range(len(seq) - 1):
        line(seq[i][0], seq[i][1], seq[i + 1][0], seq[i + 1][1], w, c, a)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = 60
    prev = None
    for i in range(steps + 1):
        t = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(t), cy + ry * math.sin(t))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p


def eye(cx, cy, r, look_x=0, look_y=0):
    circle(cx, cy, r, WHITE)
    circle(cx, cy, r, INK, 0)
    arc(cx, cy, r, r, 0, 360, 5, INK)
    circle(cx + look_x, cy + look_y, r * 0.45, INK)
    circle(cx + look_x + r * 0.15, cy + look_y - r * 0.15, r * 0.14, WHITE)


def lerp(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


# ---------- night kitchen ----------
for y in range(H):
    rect(0, y, W - 1, y, lerp(NAVY, NAVY2, y / H))
for sx, sy, sr in ((60, 90, 5), (105, 200, 4), (45, 330, 4), (955, 120, 5),
                   (975, 300, 4), (70, 700, 4), (960, 650, 4), (50, 880, 5)):
    circle(sx, sy, sr, (255, 240, 180))
circle(72, 72, 34, (254, 240, 170))          # moon, top-left corner
circle(92, 58, 30, NAVY)

# ---------- fridge shell + glowing interior ----------
rrect(118, 52, 906, 978, 42, (51, 65, 92))
rrect(132, 66, 892, 964, 34, (100, 116, 139))
for y in range(92, 940):
    rect(158, y, 866, y, lerp((255, 250, 220), (176, 224, 238), (y - 92) / 848))
# bulb glow top centre
ellipse(512, 176, 300, 78, (255, 236, 160), 110)
ellipse(512, 150, 150, 46, (255, 244, 190), 150)
rrect(462, 92, 562, 126, 16, YELLOW)
rrect(462, 92, 562, 126, 16, INK, 0)
polyline([(462, 108), (562, 108)], 5, INK)

# wall clock inside, top right: 3:00 sharp
circle(792, 190, 56, INK)
circle(792, 190, 48, WHITE)
for ang in range(0, 360, 30):
    t = math.radians(ang)
    circle(792 + 39 * math.sin(t), 190 - 39 * math.cos(t), 4, GREY)
line(792, 190, 826, 190, 9, INK)              # hour hand -> 3
line(792, 190, 792, 154, 7, RED)              # minute hand -> 12
circle(792, 190, 7, INK)

# shelves
for sy in (352, 662, 918):
    rect(158, sy, 866, sy + 16, (226, 244, 250))
    rect(158, sy + 16, 866, sy + 22, ICE2)

# ---------- top shelf: sleepy jam jar + orange ----------
rrect(372, 246, 452, 352, 14, (190, 24, 93))                  # jam jar
rrect(362, 228, 462, 254, 10, RED)
rrect(372, 246, 452, 352, 14, INK, 0)
polyline([(372, 260), (372, 340), (452, 340), (452, 260)], 6, INK)
arc(396, 300, 13, 8, 15, 165, 6, WHITE)
arc(428, 300, 13, 8, 15, 165, 6, WHITE)
ellipse(560, 322, 62, 32, ORANGE)                             # orange, snoring
arc(560, 322, 62, 32, 0, 360, 6, INK)
arc(538, 314, 13, 8, 15, 165, 6, INK)
arc(582, 314, 13, 8, 15, 165, 6, INK)
circle(560, 288, 8, GREEN_D)
ellipse(580, 282, 20, 9, GREEN)

# ---------- flashlight beam (under the cake, over the back wall) ----------
poly([(420, 512), (540, 386), (860, 646), (540, 662)], (255, 214, 64), 165)
line(420, 506, 540, 386, 7, (245, 180, 40))
line(420, 530, 860, 646, 7, (245, 180, 40))

# ---------- milk carton, night guard ----------
# legs / boots
rect(228, 618, 262, 662, INK)
rect(292, 618, 326, 662, INK)
rrect(214, 646, 270, 666, 8, INK)
rrect(282, 646, 338, 666, 8, INK)
# body
rrect(196, 330, 356, 632, 16, INK)
rrect(206, 340, 346, 622, 12, WHITE)
poly([(206, 356), (276, 282), (346, 356)], WHITE)             # gable top
polyline([(206, 356), (276, 282), (346, 356)], 8, INK)
rect(206, 540, 346, 622, MILK_BLUE)                           # blue band
ellipse(292, 578, 38, 30, WHITE)                              # label drop
poly([(292, 552), (270, 584), (314, 584)], WHITE)
circle(292, 588, 18, WHITE)
# guard cap
poly([(214, 330), (338, 330), (322, 292), (230, 292)], (30, 58, 138))
rect(202, 326, 350, 344, (30, 58, 138))
circle(276, 310, 13, YELLOW)                                  # cap badge
# stern face
eye(244, 420, 21, 8, 2)
eye(310, 420, 21, 8, 2)
line(220, 388, 266, 402, 11, INK)                             # angry brows
line(332, 388, 286, 402, 11, INK)
arc(277, 486, 30, 16, 200, 340, 8, INK)                       # flat frown
circle(222, 462, 13, PINK, 120)
circle(332, 462, 13, PINK, 120)
# arm + flashlight
line(340, 500, 392, 518, 20, INK)
line(340, 500, 392, 518, 12, WHITE)
poly([(378, 492), (424, 502), (424, 536), (378, 544)], (51, 65, 92))
polyline([(378, 492), (424, 502), (424, 536), (378, 544)], 6, INK, close=True)
ellipse(424, 519, 10, 18, (255, 240, 170))
circle(384, 522, 13, WHITE)
arc(384, 522, 13, 13, 0, 360, 5, INK)
# other arm on hip
line(210, 500, 168, 552, 20, INK)
line(210, 500, 168, 552, 12, WHITE)
line(168, 552, 216, 578, 18, INK)
line(168, 552, 216, 578, 11, WHITE)
# gold star badge on chest
cx, cy = 234, 580
star = []
for i in range(10):
    t = math.radians(-90 + i * 36)
    r = 22 if i % 2 == 0 else 9
    star.append((cx + r * math.cos(t), cy + r * math.sin(t)))
poly(star, YELLOW)
polyline(star, 4, INK, close=True)

# ---------- the cake: a slice missing, acting innocent ----------
# plate
ellipse(650, 650, 222, 34, INK)
ellipse(650, 644, 214, 30, (226, 232, 240))
ellipse(650, 642, 168, 22, (203, 213, 225))
# body layers
rrect(462, 452, 838, 640, 26, INK)
rrect(472, 462, 828, 630, 20, SPONGE)
rect(472, 528, 828, 556, PINK)                                # filling stripes
rect(472, 586, 828, 610, CHOCO)
# frosting drips down the front
for dx, dl in ((500, 44), (566, 66), (640, 40), (716, 62), (788, 42)):
    rrect(dx, 452, dx + 34, 452 + dl, 16, PINK)
# top
ellipse(650, 452, 188, 58, INK)
ellipse(650, 448, 180, 52, PINK)
ellipse(650, 444, 150, 40, (249, 168, 212))
# missing wedge: one slice is GONE. Erase it with the interior gradient so
# empty fridge shows through; only the slanted crumb wall of the cut remains.
for yy in range(386, 645):
    t = (yy - 402) / 243
    xl = 700 + 34 * t                      # left edge of the gap slants down-right
    rect(xl, yy, 844, yy, lerp((228, 242, 230), (198, 231, 240), t))
poly([(700, 402), (734, 644), (700, 644)], (255, 222, 160))   # crumb wall
poly([(700, 528), (716, 644), (700, 644)], PINK, 170)
poly([(700, 586), (724, 644), (700, 644)], CHOCO, 120)
line(700, 402, 700, 644, 8, INK)
line(700, 402, 734, 644, 8, INK)
# cherries left on top (one toppled by the cut)
for chx, chy in ((522, 430), (592, 416), (660, 424)):
    circle(chx, chy, 21, INK)
    circle(chx, chy, 17, RED)
    circle(chx - 6, chy - 6, 5, WHITE)
    arc(chx + 8, chy - 16, 12, 12, 200, 330, 5, GREEN_D)
circle(806, 646, 17, INK)
circle(806, 646, 13, RED)
circle(801, 641, 4, WHITE)
# guilty-innocent face, eyes sliding toward the guard
eye(528, 548, 26, -11, -4)
eye(612, 548, 26, -11, -4)
arc(528, 508, 24, 12, 200, 330, 7, INK)                       # raised brows
arc(612, 508, 24, 12, 210, 340, 7, INK)
circle(570, 606, 13, INK)                                     # whistling "o" mouth
circle(570, 606, 8, (90, 40, 30))
circle(486, 592, 16, PINK, 150)
circle(640, 592, 14, PINK, 150)
# sweat drops flying off
for sx, sy in ((452, 500), (436, 556), (700, 372), (762, 396)):
    poly([(sx, sy - 26), (sx - 13, sy + 8), (sx + 13, sy + 8)], (56, 189, 248))
    circle(sx, sy + 8, 13, (56, 189, 248))
# crumb trail from the cut to the plate edge
for bx, by, br in ((700, 652, 9), (748, 660, 7), (664, 664, 6), (790, 656, 6), (612, 658, 5)):
    circle(bx, by, br, CHOCO)
# frosting smear "on its chin"
ellipse(596, 632, 30, 10, PINK)

# spotlight wash over the cake so it reads as caught in the beam
poly([(424, 500), (560, 430), (700, 644), (424, 538)], (255, 224, 110), 55)
ellipse(572, 540, 118, 104, (255, 232, 140), 26)

# ---------- bottom shelf: the pickles' poker game ----------
# leftover tub watching, left
rrect(196, 786, 356, 918, 18, INK)
rrect(206, 796, 346, 908, 14, (254, 249, 195))
rrect(188, 762, 364, 800, 14, (239, 68, 68))
polyline([(188, 762), (364, 762), (364, 800), (188, 800)], 6, INK, close=True)
eye(248, 848, 19, 7, 0)
eye(308, 848, 19, 7, 0)
ellipse(278, 888, 16, 11, INK)                                # gasping at the game

# poker table
ellipse(612, 884, 196, 40, INK)
ellipse(612, 878, 188, 36, GREEN_D)
ellipse(612, 874, 150, 26, (21, 128, 61))
rect(596, 896, 628, 920, BROWN)
# cards + chips on the table
for cxx, cyy, ang in ((560, 858, -18), (612, 852, 6), (664, 858, 20)):
    t = math.radians(ang)
    pts = []
    for dx, dy in ((-22, -30), (22, -30), (22, 30), (-22, 30)):
        pts.append((cxx + dx * math.cos(t) - dy * math.sin(t),
                    cyy + dx * math.sin(t) + dy * math.cos(t)))
    poly(pts, WHITE)
    polyline(pts, 5, INK, close=True)
    circle(cxx, cyy, 9, RED)
for chx, chy, cc in ((500, 884, RED), (500, 874, WHITE), (500, 864, RED),
                     (724, 884, MILK_BLUE), (724, 874, WHITE), (724, 864, MILK_BLUE)):
    ellipse(chx, chy, 22, 9, INK)
    ellipse(chx, chy - 3, 22, 9, cc)


def pickle(cx, cy, tilt, look):
    """A pickle standing at the table, holding its cards up."""
    t = math.radians(tilt)
    for i in range(41):
        s = -1 + i / 20
        x = cx + math.sin(t) * 78 * s
        y = cy - math.cos(t) * 78 * s
        r = 34 * math.sqrt(max(0.05, 1 - s * s * 0.55))
        circle(x, y, r + 5, INK)
    for i in range(41):
        s = -1 + i / 20
        x = cx + math.sin(t) * 78 * s
        y = cy - math.cos(t) * 78 * s
        r = 34 * math.sqrt(max(0.05, 1 - s * s * 0.55))
        circle(x, y, r, GREEN)
    for bx, by in ((-12, -38), (10, -8), (-8, 26), (12, 52)):
        circle(cx + bx, cy + by, 6, (187, 247, 208))
    eye(cx - 13, cy - 46, 12, look, 2)
    eye(cx + 15, cy - 46, 12, look, 2)
    arc(cx + 1, cy - 16, 14, 9, 20, 160, 6, INK)              # smug grin


pickle(448, 828, -10, 5)
pickle(776, 828, 10, -5)
# cards fanned in front of each pickle
for base_x, flip in ((448, 1), (776, -1)):
    for k, ang in enumerate((-24, 0, 24)):
        cxx = base_x + flip * 44 + (k - 1) * 26
        cyy = 852
        t = math.radians(ang * flip)
        pts = []
        for dx, dy in ((-20, -30), (20, -30), (20, 30), (-20, 30)):
            pts.append((cxx + dx * math.cos(t) - dy * math.sin(t),
                        cyy + dx * math.sin(t) + dy * math.cos(t)))
        poly(pts, WHITE)
        polyline(pts, 5, INK, close=True)
        circle(cxx, cyy, 7, INK)

for chx, chy, cc in ((528, 902, RED), (528, 892, WHITE), (528, 882, RED),
                     (696, 902, MILK_BLUE), (696, 892, WHITE), (696, 882, MILK_BLUE)):
    ellipse(chx, chy, 24, 10, INK)
    ellipse(chx, chy - 3, 24, 10, cc)

# fridge door edge + handle on the right, ajar
poly([(892, 90), (952, 150), (952, 900), (892, 950)], (71, 85, 105))
polyline([(892, 90), (952, 150), (952, 900), (892, 950)], 7, INK, close=True)
line(928, 430, 928, 610, 16, (203, 213, 225))
line(928, 430, 928, 610, 16, INK, 0)
arc(928, 520, 10, 90, 270, 90, 6, INK)
# cold mist spilling at the bottom
for mx, my, mr in ((250, 962, 60), (430, 972, 74), (640, 964, 66), (800, 974, 58)):
    ellipse(mx, my, mr, 26, (224, 242, 254), 90)

# ---------- write PNG (zlib + struct, no PIL) ----------
raw = bytearray()
stride = W * 3
for y in range(H):
    raw.append(0)
    raw += px[y * stride:(y + 1) * stride]


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
out_path = os.path.join(out_dir, "entry.png")
with open(out_path, "wb") as f:
    f.write(png)
print(f"wrote {out_path}: {W}x{H}, {len(png)} bytes")
