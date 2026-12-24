#!/usr/bin/env python3
"""
One Image: Grandpa Napping Through His Own Birthday Surprise
==============================================================

Three original concepts considered:

1. "The Frozen Shout" -- Grandpa dead-centre in a big wingback armchair,
   head tipped sideways, droopy party hat sliding off, blanket over his
   lap, sleep-bubbles rising from his nose. The whole family rings him in
   a frozen half-shout: daughter advancing with a lit birthday cake,
   son with both arms thrown up mid-cheer, one grandchild clutching her
   cheeks in a whisper-scream, another blowing a party horn straight at
   him. Balloons, bunting and confetti burst around the calm centre.
   Reads in one glance: noise everywhere, sleep in the middle.

2. "Overhead Rug View" -- Top-down shot of the living-room rug: grandpa
   asleep in his chair seen from above, family as a ring of heads and
   party hats around a cake, confetti scattered like a halo. Clever
   geometry, but faces (the joke) disappear from overhead.

3. "Doorway Reveal" -- Viewed from the hallway door: silhouetted family
   in the foreground with cake and balloons, grandpa small and asleep
   in a pool of lamplight at the far end. Cinematic, but the sleeper
   shrinks and the surprise reads as a movie still, not a gag.

Concept 1 is drawn: biggest sleeper, biggest expressions, the contrast
between the bursting celebration and the peaceful centre is instant.

Deterministic, standard-library-only drawing. The scene is rendered at
2x supersampling with hand-rolled span-fill primitives, box-downsampled
to 1024x1024, and written as a PNG via struct + zlib.

Output: $MAKEFUN_OUTPUT_DIR/entry.png, else /output/entry.png when that
directory exists, else ./entry.png next to the working directory.
"""

import math
import os
import random
import struct
import zlib

SS = 2                 # supersampling factor
SIZE = 1024            # final image is SIZE x SIZE
W = H = SIZE * SS      # internal canvas

# ---------------------------------------------------------------- palette
INK       = (74, 44, 36)      # warm dark-brown outline
WALL      = (252, 231, 199)
WALL_LOW  = (246, 214, 172)
FLOOR     = (196, 132, 84)
FLOOR_DK  = (172, 110, 66)
RUG       = (178, 62, 66)
RUG_IN    = (216, 110, 96)
CHAIR     = (38, 112, 116)    # deep teal wingback
CHAIR_DK  = (28, 88, 94)
CHAIR_LT  = (58, 138, 140)
SKIN      = (250, 199, 156)
SKIN_DK   = (238, 172, 124)
SKIN2     = (232, 164, 116)
HAIR_W    = (245, 242, 235)   # grandpa white hair
SWEATER   = (232, 158, 44)    # mustard
SWEATER_D = (204, 132, 32)
BLANKET   = (150, 64, 92)
BLANKET_L = (196, 104, 132)
TROUSER   = (92, 96, 128)
SLIPPER   = (128, 72, 52)
DRESS     = (238, 96, 92)     # daughter coral
HAIR_B    = (96, 56, 36)
SHIRT     = (64, 118, 196)    # son blue
HAIR_D    = (52, 40, 36)
KID1      = (84, 176, 96)
KID2      = (150, 96, 200)
CAKE1     = (255, 244, 224)
CAKE2     = (248, 150, 178)
CAKE3     = (196, 92, 120)
FLAME     = (255, 176, 40)
FLAME_IN  = (255, 232, 140)
WHITE     = (255, 252, 246)
RED       = (226, 58, 64)
TEAL      = (40, 178, 178)
YELLOW    = (250, 196, 48)
PINK      = (248, 128, 178)
PURPLE    = (140, 92, 208)
GREEN     = (92, 196, 110)
BLUE      = (84, 150, 240)
ORANGE    = (248, 140, 56)
BUBBLE    = (196, 228, 248)
MOUTH     = (120, 48, 44)


class Canvas:
    """RGB bytearray canvas with span-fill primitives (coords in 1024 space)."""

    def __init__(self):
        self.px = bytearray(W * H * 3)

    def _span(self, y, x0, x1, color):
        if y < 0 or y >= H:
            return
        x0 = max(0, x0)
        x1 = min(W - 1, x1)
        if x1 < x0:
            return
        i = (y * W + x0) * 3
        n = x1 - x0 + 1
        self.px[i:i + n * 3] = bytes(color) * n

    def fill(self, color):
        self.px[:] = bytes(color) * (W * H)

    def rect(self, x, y, w, h, color):
        x0, y0 = int(x * SS), int(y * SS)
        x1, y1 = int((x + w) * SS) - 1, int((y + h) * SS) - 1
        for yy in range(y0, y1 + 1):
            self._span(yy, x0, x1, color)

    def rrect(self, x, y, w, h, r, color):
        """Rounded rectangle."""
        x0, y0 = x * SS, y * SS
        x1, y1 = (x + w) * SS, (y + h) * SS
        rr = r * SS
        for yy in range(int(y0), int(y1)):
            cy = yy + 0.5
            inset = 0.0
            if cy < y0 + rr:
                d = (y0 + rr) - cy
                inset = rr - math.sqrt(max(0.0, rr * rr - d * d))
            elif cy > y1 - rr:
                d = cy - (y1 - rr)
                inset = rr - math.sqrt(max(0.0, rr * rr - d * d))
            self._span(yy, int(x0 + inset), int(x1 - inset) - 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            t = (yy + 0.5 - cy) / ry
            if abs(t) >= 1.0:
                continue
            dx = rx * math.sqrt(1.0 - t * t)
            self._span(yy, int(cx - dx), int(cx + dx) - 1, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def polygon(self, pts, color):
        p = [(x * SS, y * SS) for x, y in pts]
        ys = [q[1] for q in p]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            cy = yy + 0.5
            xs = []
            n = len(p)
            for i in range(n):
                x0, y0 = p[i]
                x1, y1 = p[(i + 1) % n]
                if (y0 <= cy < y1) or (y1 <= cy < y0):
                    xs.append(x0 + (cy - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._span(yy, int(xs[i]), int(xs[i + 1]) - 1, color)

    def capsule(self, x0, y0, x1, y1, r, color):
        """Thick line segment with round caps."""
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / length * r, dx / length * r
        self.polygon([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                      (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], color)
        self.circle(x0, y0, r, color)
        self.circle(x1, y1, r, color)

    def polyline(self, pts, r, color):
        for i in range(len(pts) - 1):
            self.capsule(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                         r, color)

    def arc(self, cx, cy, rx, ry, a0, a1, r, color, steps=24):
        pts = []
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        self.polyline(pts, r, color)

    # -- outlined variants: ink silhouette first, colour inset on top -------
    def o_ellipse(self, cx, cy, rx, ry, color, ow=4):
        self.ellipse(cx, cy, rx + ow, ry + ow, INK)
        self.ellipse(cx, cy, rx, ry, color)

    def o_circle(self, cx, cy, r, color, ow=4):
        self.o_ellipse(cx, cy, r, r, color, ow)

    def o_rrect(self, x, y, w, h, r, color, ow=4):
        self.rrect(x - ow, y - ow, w + 2 * ow, h + 2 * ow, r + ow, INK)
        self.rrect(x, y, w, h, r, color)

    def o_capsule(self, x0, y0, x1, y1, r, color, ow=4):
        self.capsule(x0, y0, x1, y1, r + ow, INK)
        self.capsule(x0, y0, x1, y1, r, color)

    def o_polygon(self, pts, color, ow=4):
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        grown = []
        for x, y in pts:
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy) or 1.0
            grown.append((x + dx / d * ow * 1.6, y + dy / d * ow * 1.6))
        self.polygon(grown, INK)
        self.polygon(pts, color)


def star(c, cx, cy, r, color, rot=0.0):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = rot + i * math.pi / 5 - math.pi / 2
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    c.polygon(pts, color)


def party_hat(c, cx, cy, w, h, color, stripe, tilt=0.0, droop=False):
    """Cone party hat; base centred at (cx, cy), tip up (optionally drooping)."""
    bx0, bx1 = cx - w / 2, cx + w / 2
    tipx = cx + tilt
    tipy = cy - h
    if droop:  # tip flops over sideways, pompom dangling by his ear
        apex = (cx - w * 0.05, tipy + h * 0.28)
        c.o_polygon([(bx0, cy), (bx1, cy), apex], color)
        flop_end = (cx - w * 0.78, tipy + h * 0.58)
        c.o_capsule(apex[0], apex[1], flop_end[0], flop_end[1],
                    w * 0.15, color)
        c.o_circle(flop_end[0] - 4, flop_end[1] + 6, w * 0.18, stripe)
        return
    c.o_polygon([(bx0, cy), (bx1, cy), (tipx, tipy)], color)
    # two stripes clipped by eye: short capsules across the cone
    for t in (0.32, 0.58):
        y = cy - h * t
        half = w / 2 * (1 - t)
        midx = cx + tilt * t
        c.capsule(midx - half + 3, y, midx + half - 3, y, 5, stripe)
    c.o_circle(tipx, tipy, w * 0.16, stripe)


def balloon(c, cx, cy, rx, ry, color, string_to):
    c.polyline([(cx, cy + ry + 8),
                (cx + 14, (cy + ry + string_to[1]) / 2),
                string_to], 2, INK)
    c.o_ellipse(cx, cy, rx, ry, color)
    c.polygon([(cx - 8, cy + ry), (cx + 8, cy + ry), (cx, cy + ry + 14)], INK)
    c.ellipse(cx - rx * 0.35, cy - ry * 0.4, rx * 0.22, ry * 0.3, WHITE)


def wide_eye(c, cx, cy, r, look_dx=0, look_dy=0):
    c.o_circle(cx, cy, r, WHITE, ow=3)
    c.circle(cx + look_dx, cy + look_dy, r * 0.42, INK)
    c.circle(cx + look_dx + r * 0.15, cy + look_dy - r * 0.15, r * 0.14, WHITE)


def open_mouth(c, cx, cy, rx, ry):
    c.o_ellipse(cx, cy, rx, ry, MOUTH, ow=3)
    c.ellipse(cx, cy + ry * 0.45, rx * 0.6, ry * 0.35, (232, 120, 120))


def draw(c):
    rng = random.Random(20261224)

    # ------------------------------------------------------------ room
    c.fill(WALL)
    c.rect(0, 640, 1024, 92, WALL_LOW)                 # wainscot band
    c.rect(0, 632, 1024, 8, INK)
    c.rect(0, 732, 1024, 292, FLOOR)
    for i in range(6):                                  # floorboards
        y = 732 + i * 52
        c.rect(0, y, 1024, 4, FLOOR_DK)
    for x in (140, 420, 700, 920):
        c.rect(x, 732, 4, 292, FLOOR_DK)
    c.o_ellipse(512, 892, 392, 104, RUG, ow=5)          # rug
    c.ellipse(512, 892, 330, 80, RUG_IN)
    c.ellipse(512, 892, 250, 56, RUG)

    # framed picture on wall (little house) -- home warmth, no text
    c.o_rrect(452, 96, 120, 92, 6, (255, 248, 232))
    c.polygon([(478, 158), (512, 122), (546, 158)], RED)
    c.rect(490, 158, 44, 22, (240, 200, 150))
    c.circle(548, 118, 9, YELLOW)

    # ------------------------------------------------------------ bunting
    bunt_cols = [RED, TEAL, YELLOW, PINK, GREEN, PURPLE, ORANGE, BLUE]
    for swag, (x0, x1, sag) in enumerate([( -20, 512, 96), (512, 1044, 96)]):
        pts = []
        for i in range(41):
            t = i / 40
            x = x0 + (x1 - x0) * t
            y = 26 + sag * 4 * t * (1 - t)
            pts.append((x, y))
        c.polyline(pts, 3, INK)
        for i in range(9):
            t = (i + 0.5) / 9
            x = x0 + (x1 - x0) * t
            y = 26 + sag * 4 * t * (1 - t)
            col = bunt_cols[(i + swag * 3) % len(bunt_cols)]
            c.o_polygon([(x - 26, y), (x + 26, y), (x, y + 52)], col, ow=3)

    # ------------------------------------------------------------ balloons
    balloon(c, 84, 236, 52, 64, RED, (150, 470))
    balloon(c, 168, 178, 46, 58, TEAL, (180, 470))
    balloon(c, 940, 230, 52, 64, PURPLE, (880, 460))
    balloon(c, 856, 172, 46, 58, YELLOW, (850, 460))

    # ------------------------------------------------------------ daughter (left, with cake)
    # dress
    c.o_polygon([(196, 452), (262, 452), (292, 768), (150, 768)], DRESS)
    c.polygon([(196, 452), (262, 452), (272, 560), (182, 560)], (248, 128, 124))
    # legs + shoes
    c.o_capsule(196, 762, 192, 838, 15, SKIN)
    c.o_capsule(252, 762, 258, 838, 15, SKIN)
    c.o_ellipse(188, 848, 26, 12, INK)
    c.o_ellipse(264, 848, 26, 12, INK)
    # head + hair bun
    c.o_circle(168, 330, 30, HAIR_B)                    # bun
    c.o_ellipse(226, 372, 56, 62, SKIN)
    c.ellipse(214, 322, 58, 34, HAIR_B)                 # hair cap
    c.ellipse(176, 372, 18, 44, HAIR_B)                 # side hair
    party_hat(c, 244, 322, 62, 96, TEAL, YELLOW, tilt=16)
    wide_eye(c, 238, 378, 11, look_dx=5)
    wide_eye(c, 268, 376, 11, look_dx=5)
    c.arc(240, 356, 13, 8, math.pi * 1.1, math.pi * 1.9, 3.5, INK)  # raised brow
    c.arc(268, 354, 13, 8, math.pi * 1.1, math.pi * 1.9, 3.5, INK)
    open_mouth(c, 254, 416, 13, 17)                     # frozen shout
    c.ellipse(214, 408, 12, 8, PINK)                    # cheek
    # arms reaching out with the cake tray (sleeves, then forearms)
    c.o_capsule(252, 492, 292, 536, 19, DRESS)
    c.o_capsule(206, 500, 248, 548, 19, DRESS)
    c.o_capsule(292, 536, 336, 578, 14, SKIN)
    c.o_capsule(248, 548, 296, 590, 14, SKIN_DK)
    c.o_circle(340, 582, 15, SKIN)                      # hands under tray
    c.o_circle(298, 594, 15, SKIN_DK)

    # ------------------------------------------------------------ son (right, arms up)
    c.o_capsule(782, 640, 770, 838, 21, TROUSER)        # legs
    c.o_capsule(852, 640, 866, 838, 21, TROUSER)
    c.o_ellipse(762, 850, 30, 13, INK)
    c.o_ellipse(876, 850, 30, 13, INK)
    c.o_rrect(748, 448, 140, 210, 34, SHIRT)            # torso
    c.rect(748, 600, 140, 14, (48, 92, 160))
    # raised arms
    c.o_capsule(766, 486, 688, 372, 19, SHIRT)
    c.o_capsule(872, 486, 946, 360, 19, SHIRT)
    c.o_circle(682, 362, 20, SKIN2)                     # hands
    c.o_circle(952, 350, 20, SKIN2)
    for dx, dy in ((-16, -22), (0, -28), (16, -20)):   # fingers, left hand
        c.capsule(682 + dx * 0.4, 350, 682 + dx, 350 + dy, 5, SKIN2)
    for dx, dy in ((-16, -20), (0, -28), (16, -22)):
        c.capsule(952 + dx * 0.4, 338, 952 + dx, 338 + dy, 5, SKIN2)
    # confetti popper in right hand
    c.o_polygon([(940, 352), (972, 330), (986, 362), (958, 378)], ORANGE)
    # head
    c.o_ellipse(818, 378, 58, 64, SKIN2)
    c.ellipse(818, 330, 58, 30, HAIR_D)
    c.ellipse(764, 378, 12, 30, HAIR_D)
    c.ellipse(872, 378, 12, 30, HAIR_D)
    party_hat(c, 800, 330, 64, 100, YELLOW, RED, tilt=-14)
    wide_eye(c, 796, 384, 12, look_dx=-5)
    wide_eye(c, 828, 384, 12, look_dx=-5)
    c.arc(796, 360, 14, 8, math.pi * 1.1, math.pi * 1.9, 4, INK)
    c.arc(828, 360, 14, 8, math.pi * 1.1, math.pi * 1.9, 4, INK)
    open_mouth(c, 812, 426, 16, 20)
    c.ellipse(776, 414, 12, 8, PINK)
    c.ellipse(850, 414, 12, 8, PINK)

    # ------------------------------------------------------------ armchair (centre)
    c.o_rrect(372, 318, 280, 430, 64, CHAIR)            # tall back
    c.rrect(398, 344, 228, 380, 48, CHAIR_DK)
    for bx in (448, 512, 576):                          # button tufts
        for by in (400, 470, 540):
            c.circle(bx, by, 7, CHAIR_LT)
    c.o_rrect(330, 540, 104, 216, 40, CHAIR)            # armrests
    c.o_rrect(590, 540, 104, 216, 40, CHAIR)
    c.ellipse(382, 556, 46, 24, CHAIR_LT)
    c.ellipse(642, 556, 46, 24, CHAIR_LT)
    c.o_rrect(420, 664, 184, 84, 26, CHAIR_LT)          # seat cushion
    c.o_capsule(392, 756, 384, 812, 13, (96, 60, 40))   # chair legs
    c.o_capsule(632, 756, 640, 812, 13, (96, 60, 40))

    # ------------------------------------------------------------ GRANDPA (calm centre)
    # legs under blanket, slippers poking out
    c.o_capsule(462, 716, 452, 836, 24, TROUSER)
    c.o_capsule(562, 716, 574, 836, 24, TROUSER)
    c.o_ellipse(444, 856, 38, 17, SLIPPER)
    c.o_ellipse(584, 856, 38, 17, SLIPPER)
    c.ellipse(432, 848, 20, 9, (160, 100, 72))
    c.ellipse(596, 848, 20, 9, (160, 100, 72))
    # torso: big mustard sweater belly
    c.o_ellipse(512, 586, 104, 116, SWEATER)
    c.ellipse(512, 616, 78, 82, (240, 176, 72))
    for by in (540, 586, 632):                          # buttons
        c.circle(512, by, 7, SWEATER_D)
    # arms resting on armrests, hands limp
    c.o_capsule(436, 540, 388, 600, 27, SWEATER)
    c.o_capsule(588, 540, 636, 600, 27, SWEATER)
    c.o_ellipse(382, 612, 24, 18, SKIN)                 # limp hands
    c.o_ellipse(642, 612, 24, 18, SKIN)
    for fx in (-12, 0, 12):
        c.capsule(382 + fx, 622, 382 + fx, 640, 5, SKIN)
        c.capsule(642 + fx, 622, 642 + fx, 640, 5, SKIN)
    # plaid blanket over lap
    c.o_rrect(424, 648, 176, 96, 30, BLANKET)
    for bx in (458, 512, 566):
        c.rect(bx, 652, 12, 88, BLANKET_L)
    c.rect(428, 688, 168, 12, BLANKET_L)
    # head, tipped to his left (viewer right-down tilt via offset features)
    c.o_ellipse(518, 408, 80, 88, SKIN)
    c.o_circle(442, 420, 17, SKIN)                      # ears
    c.o_circle(594, 404, 17, SKIN)
    c.ellipse(518, 344, 62, 30, HAIR_W)                 # white hair cap (bald shine)
    c.ellipse(524, 338, 40, 18, SKIN)                   # bald dome
    c.ellipse(450, 392, 20, 52, HAIR_W)                 # side hair puffs
    c.ellipse(588, 378, 20, 48, HAIR_W)
    # droopy party hat sliding off
    party_hat(c, 486, 338, 76, 118, RED, YELLOW, tilt=-34, droop=True)
    # peacefully closed eyes (downward arcs), white brows
    c.arc(482, 408, 20, 12, math.pi * 0.08, math.pi * 0.92, 5, INK)
    c.arc(552, 400, 20, 12, math.pi * 0.08, math.pi * 0.92, 5, INK)
    c.arc(482, 384, 24, 12, math.pi * 1.05, math.pi * 1.95, 8, HAIR_W)
    c.arc(552, 376, 24, 12, math.pi * 1.05, math.pi * 1.95, 8, HAIR_W)
    # glasses askew, slipped down the nose
    c.arc(482, 416, 30, 26, 0, math.pi * 2, 4, (110, 70, 40))
    c.arc(552, 408, 30, 26, 0, math.pi * 2, 4, (110, 70, 40))
    c.capsule(512, 410, 522, 406, 4, (110, 70, 40))
    # big nose, white moustache, tiny sleeping mouth
    c.o_ellipse(520, 440, 17, 21, SKIN_DK)
    c.ellipse(492, 466, 34, 14, HAIR_W)
    c.ellipse(548, 462, 34, 14, HAIR_W)
    c.o_ellipse(520, 486, 10, 13, MOUTH, ow=3)          # small "o" of sleep
    c.ellipse(462, 452, 15, 10, PINK)                   # rosy cheeks
    c.ellipse(578, 444, 15, 10, PINK)
    # sleep bubbles rising (no letters needed)
    for bx, by, br in ((612, 372, 13), (642, 330, 19), (680, 278, 27)):
        c.o_circle(bx, by, br, BUBBLE, ow=3)
        c.circle(bx - br * 0.35, by - br * 0.35, br * 0.28, WHITE)

    # ------------------------------------------------------------ birthday cake (front-left of chair)
    c.o_ellipse(332, 596, 96, 20, (210, 214, 224))      # tray
    c.o_rrect(262, 524, 140, 62, 12, CAKE2)             # bottom tier
    c.o_rrect(282, 478, 100, 52, 12, CAKE1)             # top tier
    for dx in range(0, 132, 22):                        # icing drips
        c.circle(272 + dx, 530, 11, CAKE1)
    for dx in range(0, 92, 23):
        c.circle(292 + dx, 484, 10, CAKE3)
    for i, cx in enumerate((306, 332, 358)):            # candles + flames
        c.o_rrect(cx - 6, 436, 12, 44, 4, [TEAL, YELLOW, PURPLE][i], ow=3)
        c.ellipse(cx, 420, 10, 17, FLAME)
        c.ellipse(cx, 426, 5, 9, FLAME_IN)
    star(c, 332, 556, 17, YELLOW)                       # cake topper star

    # ------------------------------------------------------------ granddaughter (front-left)
    c.o_polygon([(122, 756), (196, 756), (214, 900), (104, 900)], KID1)
    c.o_ellipse(160, 690, 54, 58, SKIN)
    c.ellipse(160, 644, 56, 30, HAIR_D)                 # hair + pigtails
    c.o_circle(102, 676, 22, HAIR_D)
    c.o_circle(218, 676, 22, HAIR_D)
    c.circle(102, 652, 9, RED)
    c.circle(218, 652, 9, RED)
    party_hat(c, 160, 640, 56, 84, PINK, TEAL, tilt=8)
    wide_eye(c, 140, 694, 11, look_dx=4)
    wide_eye(c, 178, 694, 11, look_dx=4)
    open_mouth(c, 159, 732, 12, 15)
    c.o_ellipse(112, 726, 17, 22, SKIN)                 # hands on cheeks!
    c.o_ellipse(208, 726, 17, 22, SKIN)
    c.o_capsule(126, 780, 114, 740, 14, KID1)
    c.o_capsule(194, 780, 206, 740, 14, KID1)

    # ------------------------------------------------------------ grandson (front-right, party horn)
    c.o_polygon([(828, 764), (904, 764), (922, 904), (812, 904)], KID2)
    c.o_ellipse(866, 698, 54, 58, SKIN2)
    c.ellipse(866, 652, 56, 30, HAIR_B)
    party_hat(c, 850, 648, 56, 86, GREEN, YELLOW, tilt=-12)
    wide_eye(c, 846, 700, 11, look_dx=-4)
    wide_eye(c, 884, 700, 11, look_dx=-4)
    c.ellipse(828, 734, 16, 12, PINK)                   # puffed cheeks
    c.ellipse(904, 734, 16, 12, PINK)
    # party horn blowing toward grandpa (to the left), unrolled cone
    c.o_polygon([(838, 738), (742, 706), (742, 762)], ORANGE)
    c.o_ellipse(740, 734, 13, 30, YELLOW)
    c.capsule(812, 728, 786, 724, 5, RED)
    c.capsule(812, 744, 786, 748, 5, RED)
    c.o_capsule(836, 792, 792, 756, 14, KID2)           # arm holding horn
    c.o_circle(788, 752, 14, SKIN2)
    c.o_capsule(900, 792, 946, 726, 14, KID2)           # other arm waving
    c.o_circle(950, 716, 15, SKIN2)

    # ------------------------------------------------------------ confetti + streamers
    conf_cols = [RED, TEAL, YELLOW, PINK, GREEN, PURPLE, BLUE, ORANGE]
    for _ in range(150):
        x = rng.uniform(30, 994)
        y = rng.uniform(120, 700)
        if 420 < x < 620 and 300 < y < 560:             # keep grandpa's face clear
            continue
        col = conf_cols[rng.randrange(len(conf_cols))]
        kind = rng.randrange(3)
        if kind == 0:
            c.circle(x, y, rng.uniform(4, 8), col)
        elif kind == 1:
            a = rng.uniform(0, math.pi)
            c.capsule(x - 9 * math.cos(a), y - 9 * math.sin(a),
                      x + 9 * math.cos(a), y + 9 * math.sin(a), 4, col)
        else:
            star(c, x, y, rng.uniform(8, 13), col, rng.uniform(0, 3))
    # curly streamers from the popper and corners
    for sx, sy, col, phase in ((980, 340, RED, 0.0), (966, 322, TEAL, 1.4),
                               (60, 420, PURPLE, 0.7), (964, 470, GREEN, 2.1)):
        pts = []
        for i in range(25):
            t = i / 24
            pts.append((sx + math.sin(t * 9 + phase) * 22 * (1 - t * 0.4),
                        sy + t * 130))
        c.polyline(pts, 5, col)


def downsample(canvas):
    """Box-downsample the supersampled canvas to SIZE x SIZE RGB bytes."""
    src = canvas.px
    out = bytearray(SIZE * SIZE * 3)
    stride = W * 3
    for y in range(SIZE):
        r0 = (2 * y) * stride
        r1 = r0 + stride
        o = y * SIZE * 3
        for x in range(SIZE):
            i = x * 6
            j = o + x * 3
            out[j]     = (src[r0 + i]     + src[r0 + i + 3] +
                          src[r1 + i]     + src[r1 + i + 3]) >> 2
            out[j + 1] = (src[r0 + i + 1] + src[r0 + i + 4] +
                          src[r1 + i + 1] + src[r1 + i + 4]) >> 2
            out[j + 2] = (src[r0 + i + 2] + src[r0 + i + 5] +
                          src[r1 + i + 2] + src[r1 + i + 5]) >> 2
    return bytes(out)


def write_png(path, rgb):
    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    raw = bytearray()
    row = SIZE * 3
    for y in range(SIZE):
        raw.append(0)                                   # filter: none
        raw += rgb[y * row:(y + 1) * row]
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def output_path():
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        os.makedirs(env, exist_ok=True)
        return os.path.join(env, "entry.png")
    if os.path.isdir("/output"):
        return "/output/entry.png"
    return os.path.join(os.getcwd(), "entry.png")


def main():
    canvas = Canvas()
    draw(canvas)
    rgb = downsample(canvas)
    path = output_path()
    size = write_png(path, rgb)
    print(f"wrote {path} ({SIZE}x{SIZE}, {size} bytes)")


if __name__ == "__main__":
    main()
