"""Tiny earnest kitchen robot, proudly holding a hilariously lopsided sourdough.

Original code-drawn image. Pure Python standard library only: a small
supersampled rasteriser (spans, ellipses, rotated ellipses, polygons,
capsules) plus a zlib PNG writer, so it runs anywhere python3 runs.
Writes one 1024x1024 PNG to /output/entry.png.
"""
import math
import os
import random
import struct
import zlib

S = 2                      # supersample factor
W = 1024 * S
rows = [bytearray(W * 3) for _ in range(W)]
rng = random.Random(20261227)

INK = (51, 36, 26)
CREAM = (255, 243, 214)
WHITE = (255, 252, 244)
MINT = (126, 199, 178)
MINT_D = (74, 148, 132)
TEAL = (94, 164, 152)
TEAL_D = (62, 124, 114)
PINK = (244, 150, 140)
RED = (214, 74, 62)
ORANGE = (240, 140, 60)
CRUST = (190, 112, 38)
CRUST_L = (224, 150, 62)
CRUST_XL = (242, 182, 96)
WOOD = (178, 118, 70)
WOOD_D = (140, 88, 50)
YELLOW = (252, 204, 84)


def span(y, x1, x2, col):
    y = int(y)
    if y < 0 or y >= W:
        return
    x1 = max(0, int(x1))
    x2 = min(W, int(x2))
    if x2 > x1:
        rows[y][x1 * 3:x2 * 3] = bytes(col) * (x2 - x1)


def rect(x, y, w, h, col):
    for yy in range(int(y * S), int((y + h) * S)):
        span(yy, x * S, (x + w) * S, col)


def ellipse(cx, cy, rx, ry, col):
    for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        dy = (yy / S - cy) / ry
        if abs(dy) < 1:
            dx = rx * math.sqrt(1 - dy * dy)
            span(yy, (cx - dx) * S, (cx + dx) * S, col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def rellipse(cx, cy, rx, ry, deg, col):
    """Rotated ellipse, solved per scanline."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    ext = math.sqrt((rx * ca) ** 2 + (ry * sa) ** 2) + 2
    exty = math.sqrt((rx * sa) ** 2 + (ry * ca) ** 2) + 2
    A = (ca / rx) ** 2 + (sa / ry) ** 2
    for yy in range(int((cy - exty) * S), int((cy + exty) * S) + 1):
        dy = yy / S - cy
        B = 2 * dy * sa * ca * (1 / rx ** 2 - 1 / ry ** 2)
        C = dy * dy * ((sa / rx) ** 2 + (ca / ry) ** 2) - 1
        disc = B * B - 4 * A * C
        if disc > 0:
            root = math.sqrt(disc)
            span(yy, (cx + (-B - root) / (2 * A)) * S,
                 (cx + (-B + root) / (2 * A)) * S, col)


def rrect(x, y, w, h, r, col):
    for yy in range(int(y * S), int((y + h) * S) + 1):
        py = yy / S
        inset = 0
        if py < y + r:
            d = (y + r - py) / r
            inset = r * (1 - math.sqrt(max(0, 1 - d * d)))
        elif py > y + h - r:
            d = (py - (y + h - r)) / r
            inset = r * (1 - math.sqrt(max(0, 1 - d * d)))
        span(yy, (x + inset) * S, (x + w - inset) * S, col)


def poly(points, col):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        py = yy / S
        hits = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= py < y2) or (y2 <= py < y1):
                hits.append(x1 + (py - y1) * (x2 - x1) / (y2 - y1))
        hits.sort()
        for i in range(0, len(hits) - 1, 2):
            span(yy, hits[i] * S, hits[i + 1] * S, col)


def line(p1, p2, width, col):
    dist = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
    steps = max(2, int(dist / 3))
    for i in range(steps + 1):
        t = i / steps
        circle(p1[0] + (p2[0] - p1[0]) * t,
               p1[1] + (p2[1] - p1[1]) * t, width / 2, col)


def curve(p0, p1, p2, width, col):
    prev = p0
    for i in range(1, 25):
        t = i / 24
        pt = ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
              (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
        line(prev, pt, width, col)
        prev = pt


def outlined_ellipse(cx, cy, rx, ry, col, grow=9):
    ellipse(cx, cy, rx + grow, ry + grow, INK)
    ellipse(cx, cy, rx, ry, col)


def splat(cx, cy, r, col=WHITE):
    circle(cx, cy, r, col)
    for _ in range(7):
        ang = rng.uniform(0, 6.283)
        d = rng.uniform(r * 0.7, r * 1.7)
        circle(cx + d * math.cos(ang), cy + d * math.sin(ang),
               rng.uniform(r * 0.18, r * 0.42), col)


def sparkle(cx, cy, r, col=YELLOW):
    poly([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
          (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
          (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
          (cx - r * 0.28, cy - r * 0.28)], col)


def draw():
    # --- kitchen background: teal gradient wall, cream arch, tiles ---
    for yy in range(W):
        t = yy / W
        col = tuple(int(TEAL[i] + (CREAM[i] - TEAL[i]) * t * 0.55)
                    for i in range(3))
        span(yy, 0, W, col)
    ellipse(512, 430, 470, 470, (255, 238, 199))
    rect(42, 430, 940, 380, (255, 238, 199))
    for x in range(90, 1024, 118):           # faint wall tiles
        rect(x, 0, 4, 800, TEAL_D)
    for y in range(80, 800, 118):
        rect(0, y, 1024, 4, TEAL_D)
    ellipse(512, 430, 470, 470, (255, 238, 199))   # arch back over tiles
    rect(42, 430, 940, 380, (255, 238, 199))
    # hanging utensils, top right
    line((880, 40), (880, 150), 10, INK)
    outlined_ellipse(880, 205, 52, 62, (196, 205, 208), 7)
    ellipse(880, 205, 34, 44, (160, 172, 176))
    line((968, 40), (968, 130), 10, INK)
    poly([(940, 130), (996, 130), (986, 235), (950, 235)], INK)
    poly([(948, 138), (988, 138), (981, 226), (955, 226)], WOOD)
    # shelf with jars, top left
    rect(36, 196, 220, 18, WOOD_D)
    for jx, jc in ((66, RED), (140, YELLOW), (206, MINT_D)):
        rrect(jx - 30, 118, 60, 80, 14, INK)
        rrect(jx - 23, 125, 46, 66, 10, jc)
        rect(jx - 26, 104, 52, 18, WOOD_D)

    # --- flour puff cloud behind the loaf ---
    for px, py, pr in ((700, 470, 120), (830, 520, 105), (590, 540, 95),
                       (760, 610, 130), (920, 650, 90)):
        circle(px, py, pr, WHITE)

    # --- counter ---
    rect(0, 800, 1024, 224, WOOD)
    rect(0, 800, 1024, 26, WOOD_D)
    for x in range(60, 1024, 170):
        rect(x, 850, 5, 174, WOOD_D)
    ellipse(512, 812, 520, 26, (206, 150, 96))

    # --- robot body (behind loaf) ---
    line((300, 800), (285, 885), 52, INK)          # legs
    line((445, 800), (465, 885), 52, INK)
    line((300, 800), (285, 885), 36, MINT_D)
    line((445, 800), (465, 885), 36, MINT_D)
    outlined_ellipse(272, 898, 62, 30, RED, 8)     # shoes
    outlined_ellipse(482, 898, 62, 30, RED, 8)
    poly([(252, 545), (505, 545), (545, 815), (215, 815)], INK)   # body
    poly([(264, 557), (493, 557), (531, 803), (229, 803)], MINT)
    poly([(300, 600), (462, 600), (492, 800), (272, 800)], INK)   # apron
    poly([(310, 610), (452, 610), (481, 790), (283, 790)], WHITE)
    rrect(345, 700, 95, 72, 16, INK)               # apron pocket
    rrect(353, 708, 79, 56, 12, (255, 231, 190))
    splat(330, 660, 20)                            # flour handprint-ish
    for fx in (-26, -9, 9, 26):
        ellipse(330 + fx, 622, 9, 20, WHITE)
    circle(382, 575, 13, RED)                      # neck button light
    circle(382, 575, 6, YELLOW)

    # arms reaching under the loaf (drawn before loaf, hands after)
    line((258, 620), (430, 780), 58, INK)
    line((258, 620), (430, 780), 40, MINT_D)
    line((500, 620), (640, 800), 58, INK)
    line((500, 620), (640, 800), 40, MINT_D)

    # --- head ---
    circle(178, 405, 46, INK)                      # ear knobs
    circle(178, 405, 34, ORANGE)
    circle(178, 405, 15, YELLOW)
    circle(586, 405, 46, INK)
    circle(586, 405, 34, ORANGE)
    circle(586, 405, 15, YELLOW)
    rrect(188, 238, 388, 330, 96, INK)
    rrect(200, 250, 364, 306, 86, MINT)
    rrect(232, 286, 300, 238, 70, INK)             # face plate
    rrect(242, 296, 280, 218, 62, CREAM)
    # chef hat, tilted, with antenna cherry poking through
    for hx, hy, hr in ((268, 238, 66), (352, 205, 80), (440, 228, 68)):
        circle(hx, hy, hr + 9, INK)
    for hx, hy, hr in ((268, 238, 66), (352, 205, 80), (440, 228, 68)):
        circle(hx, hy, hr, WHITE)
    poly([(238, 268), (478, 238), (486, 292), (246, 322)], INK)
    poly([(248, 272), (470, 244), (476, 284), (254, 312)], WHITE)
    line((452, 190), (505, 108), 13, INK)          # antenna
    outlined_ellipse(512, 98, 27, 27, RED, 7)
    circle(502, 88, 8, WHITE)
    splat(300, 225, 17)                            # flour on the hat
    # eyes, looking up-right at the loaf, very proud
    outlined_ellipse(322, 398, 47, 58, WHITE, 7)
    outlined_ellipse(452, 398, 47, 58, WHITE, 7)
    circle(342, 380, 23, INK)
    circle(472, 380, 23, INK)
    circle(350, 371, 8, WHITE)
    circle(480, 371, 8, WHITE)
    curve((282, 330), (322, 306), (364, 328), 13, INK)   # raised brows
    curve((412, 328), (452, 306), (494, 330), 13, INK)
    ellipse(282, 470, 34, 20, PINK)                # cheeks
    ellipse(492, 470, 34, 20, PINK)
    ellipse(387, 482, 56, 44, INK)                 # open proud grin
    ellipse(387, 468, 56, 34, CREAM)
    ellipse(387, 498, 38, 24, (150, 62, 52))
    ellipse(387, 508, 25, 14, PINK)
    splat(262, 340, 15)                            # flour dust on face
    splat(508, 500, 13)
    splat(250, 520, 11)
    splat(222, 452, 16)                            # flour on the mint shell
    splat(300, 760, 18)                            # flour on the apron

    # --- the hilariously lopsided sourdough ---
    # collapsed flat left tip, then huge tilted body, then bulging top
    rellipse(430, 716, 120, 52, 14, INK)
    rellipse(430, 716, 108, 42, 14, CRUST)
    rellipse(668, 642, 322, 208, -17, INK)
    rellipse(668, 642, 308, 194, -17, CRUST)
    rellipse(660, 618, 282, 168, -17, CRUST_L)
    rellipse(646, 590, 232, 128, -17, CRUST_XL)
    outlined_ellipse(842, 498, 128, 112, CRUST_L, 10)    # the bulge
    ellipse(830, 478, 96, 78, CRUST_XL)
    ellipse(812, 452, 58, 40, (250, 205, 130))
    # scoring slashes across the top: three short, clearly separate cuts
    for sx, sy in ((545, 560), (660, 518), (772, 482)):
        curve((sx - 40, sy + 30), (sx - 4, sy - 6), (sx + 42, sy - 30), 24, CRUST)
        curve((sx - 40, sy + 21), (sx - 4, sy - 15), (sx + 42, sy - 39), 16, CREAM)
    splat(520, 610, 26)                            # flour dusting on crust
    splat(905, 575, 20)
    splat(640, 700, 16)
    # steam curls
    for sx in (600, 735, 855):
        curve((sx, 400), (sx - 34, 340), (sx + 8, 282), 15, WHITE)
        curve((sx + 8, 282), (sx + 40, 240), (sx + 6, 205), 13, WHITE)
    sparkle(955, 380, 34)
    sparkle(545, 430, 26)
    sparkle(965, 760, 28)
    sparkle(120, 640, 26)

    # mitten hands gripping the loaf front, thumbs on top, fingers curled
    outlined_ellipse(448, 768, 52, 46, CREAM, 8)
    outlined_ellipse(688, 806, 56, 48, CREAM, 8)
    outlined_ellipse(492, 738, 22, 30, CREAM, 7)   # thumbs
    outlined_ellipse(736, 772, 22, 30, CREAM, 7)
    for fx in (-28, 0, 28):
        curve((448 + fx, 736), (440 + fx, 762), (448 + fx, 786), 7, INK)
        curve((688 + fx, 774), (680 + fx, 800), (688 + fx, 824), 7, INK)
    splat(688, 806, 15)

    # --- counter props: rolling pin, flour pile, bowl ---
    line((70, 930), (300, 905), 44, INK)
    line((70, 930), (300, 905), 30, (232, 190, 140))
    line((38, 934), (82, 928), 20, WOOD_D)
    line((292, 906), (338, 900), 20, WOOD_D)
    poly([(815, 905), (995, 905), (962, 972), (848, 972)], INK)
    poly([(826, 912), (984, 912), (956, 962), (854, 962)], TEAL_D)
    ellipse(905, 908, 88, 24, INK)
    ellipse(905, 905, 80, 19, CREAM)               # dough in bowl
    splat(140, 845, 24)                            # spilled flour
    splat(880, 855, 18)
    for _ in range(90):                            # flour specks
        circle(rng.uniform(20, 1004), rng.uniform(815, 1000),
               rng.uniform(2, 5), WHITE)
    for _ in range(40):                            # airborne flour motes
        circle(rng.uniform(30, 994), rng.uniform(60, 760),
               rng.uniform(2, 4.5), WHITE)


def write_png(path):
    # box-downsample 2048 -> 1024 for anti-aliasing
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        top, bot = rows[2 * y], rows[2 * y + 1]
        for x in range(1024):
            i = 6 * x
            raw.append((top[i] + top[i + 3] + bot[i] + bot[i + 3]) // 4)
            raw.append((top[i + 1] + top[i + 4] + bot[i + 1] + bot[i + 4]) // 4)
            raw.append((top[i + 2] + top[i + 5] + bot[i + 2] + bot[i + 5]) // 4)

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


if __name__ == "__main__":
    draw()
    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png")
    print("wrote /output/entry.png", size, "bytes, 1024x1024")
