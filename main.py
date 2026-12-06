#!/usr/bin/env python3
"""Draw the Cutest Puppy — entry program.

Draws ONE cute puppy with code, using only the Python standard library,
and writes it to /output/entry.png. A fluffy white puppy with caramel ears
sits in a sunny meadow, tongue out, watching a butterfly — drawn entirely
from shapes, gradients and a fixed-seed random generator.

No network, no external files, no secrets: everything the picture needs is
computed here, so the grader sandbox reproduces it exactly, byte for byte.

Output: 1024x1024 PNG, well under the 1 MiB gate.
"""

import math
import os
import random
import struct
import zlib

W = 1024
H = 1024
OUT = "/output/entry.png" if os.path.isdir("/output") else "output/entry.png"

# Palette: white fluff, caramel ears, blue collar, sunny meadow.
WHITE = (250, 247, 240)
CREAM = (238, 226, 205)
CREAM_DK = (222, 205, 178)
CARAMEL = (198, 144, 84)
CARAMEL_DK = (168, 116, 60)
CARAMEL_LT = (222, 176, 118)
NOSE = (52, 38, 32)
EYE = (38, 26, 22)
TONGUE = (244, 140, 158)
TONGUE_DK = (214, 96, 116)
COLLAR = (58, 110, 200)
COLLAR_DK = (38, 82, 168)
GOLD = (232, 180, 60)
SKY_TOP = (196, 226, 246)
SKY_BOT = (255, 242, 218)
GRASS = (126, 180, 96)
GRASS_DK = (96, 152, 74)
BLUSH = (255, 150, 150)


def clamp(v, lo=0, hi=255):
    return lo if v < lo else hi if v > hi else v


class Canvas:
    """A plain RGB pixel buffer with tiny shape helpers."""

    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = rgb

    def blend(self, x, y, rgb, alpha):
        """Alpha-blend one pixel (alpha 0..1)."""
        if 0 <= x < self.w and 0 <= y < self.h and 0 < alpha:
            i = (y * self.w + x) * 3
            for c in range(3):
                self.px[i + c] = clamp(
                    int(self.px[i + c] * (1 - alpha) + rgb[c] * alpha))

    def vgrad(self, top, bottom):
        for y in range(self.h):
            t = y / (self.h - 1)
            rgb = tuple(int(top[c] + (bottom[c] - top[c]) * t)
                        for c in range(3))
            row = y * self.w * 3
            self.px[row:row + self.w * 3] = bytes(rgb) * self.w

    def ellipse(self, cx, cy, rx, ry, rgb, alpha=1.0):
        """Filled axis-aligned ellipse (scanline)."""
        for dy in range(-ry, ry + 1):
            t = 1 - (dy * dy) / (ry * ry)
            if t < 0:
                continue
            dx = int(rx * math.sqrt(t))
            y = cy + dy
            if not (0 <= y < self.h):
                continue
            x0 = max(0, cx - dx)
            x1 = min(self.w - 1, cx + dx)
            if alpha >= 1.0:
                i = (y * self.w + x0) * 3
                self.px[i:(y * self.w + x1 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)
            else:
                for x in range(x0, x1 + 1):
                    self.blend(x, y, rgb, alpha)

    def circle(self, cx, cy, r, rgb, alpha=1.0):
        self.ellipse(cx, cy, r, r, rgb, alpha)

    def poly(self, pts, rgb, alpha=1.0):
        """Filled polygon (scanline, even-odd)."""
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h - 1, max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                x0 = max(0, int(math.ceil(xs[k])))
                x1 = min(self.w - 1, int(math.floor(xs[k + 1])))
                if alpha >= 1.0:
                    i = (y * self.w + x0) * 3
                    self.px[i:(y * self.w + x1 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)
                else:
                    for x in range(x0, x1 + 1):
                        self.blend(x, y, rgb, alpha)

    def save_png(self, path):
        raw = b"".join(
            b"\x00" + bytes(self.px[y * self.w * 3:(y + 1) * self.w * 3])
            for y in range(self.h))
        comp = zlib.compress(raw, 6)

        def chunk(kind, data):
            c = struct.pack(">I", len(data)) + kind + data
            return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
               + chunk(b"IDAT", comp) + chunk(b"IEND", b""))
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "wb") as f:
            f.write(png)
        return len(png)


def draw_puppy(cv):
    rng = random.Random(20261206)

    # --- Background: sunny sky gradient + soft sun glow. ---
    cv.vgrad(SKY_TOP, SKY_BOT)
    cv.circle(830, 150, 120, (255, 250, 210), alpha=0.85)
    cv.circle(830, 150, 78, (255, 244, 180), alpha=0.9)
    # A few lazy clouds.
    for (cx, cy, s) in [(180, 150, 60), (300, 110, 44), (700, 260, 38)]:
        cv.circle(cx, cy, s, (255, 255, 255), alpha=0.85)
        cv.circle(cx + s, cy + 8, int(s * 0.7), (255, 255, 255), alpha=0.85)
        cv.circle(cx - s, cy + 10, int(s * 0.6), (255, 255, 255), alpha=0.85)

    # --- Meadow: rolling green hill + soft shadow under the puppy. ---
    cv.ellipse(512, 1180, 900, 320, GRASS)
    cv.ellipse(512, 1180, 900, 300, GRASS_DK, alpha=0.0)
    cv.ellipse(512, 990, 330, 42, (70, 120, 52), alpha=0.35)

    # --- Grass blades + tiny wildflowers, deterministic. ---
    for _ in range(90):
        x = rng.randint(20, 1004)
        y = rng.randint(880, 1010)
        cv.set(x, y, GRASS_DK)
        cv.set(x, y - 1, GRASS_DK)
        cv.set(x, y - 2, GRASS_DK)
    for _ in range(14):
        x = rng.randint(50, 974)
        y = rng.randint(860, 990)
        col = rng.choice([(255, 255, 255), (255, 205, 90), (255, 170, 190)])
        cv.circle(x, y, 6, col)
        cv.circle(x, y, 3, (240, 180, 40))

    # --- Wagging tail, curled up against the right flank. ---
    cv.ellipse(772, 838, 66, 92, WHITE)
    cv.circle(806, 770, 52, WHITE)
    cv.circle(806, 770, 52, CREAM_DK, alpha=0.0)
    cv.circle(828, 736, 34, WHITE)
    cv.circle(828, 736, 34, CARAMEL_LT, alpha=0.55)
    cv.circle(840, 722, 24, CARAMEL)

    # --- Sitting body: big fluffy haunches + chest. ---
    cv.ellipse(512, 880, 300, 260, CREAM_DK)
    cv.ellipse(512, 860, 282, 240, WHITE)
    # Haunch bumps on the sides.
    cv.ellipse(268, 900, 96, 120, WHITE)
    cv.ellipse(756, 900, 96, 120, WHITE)
    # Belly patch, lighter and softer.
    cv.ellipse(512, 900, 170, 190, (255, 252, 246))
    # Caramel spot on the left flank.
    cv.ellipse(330, 830, 74, 60, CARAMEL_LT, alpha=0.75)

    # --- Blue collar with a gold tag, across the neck. ---
    cv.ellipse(512, 668, 232, 62, COLLAR_DK)
    cv.ellipse(512, 660, 232, 58, COLLAR)
    cv.circle(512, 716, 30, GOLD)
    cv.circle(512, 716, 30, (250, 210, 90), alpha=0.0)
    cv.circle(512, 716, 18, (255, 255, 255), alpha=0.35)
    cv.set(512, 716, (180, 130, 20))

    # --- Long floppy caramel ears (behind the head). ---
    cv.ellipse(272, 500, 84, 190, CARAMEL_DK)
    cv.ellipse(752, 500, 84, 190, CARAMEL_DK)
    cv.ellipse(272, 510, 84, 190, CARAMEL)
    cv.ellipse(752, 510, 84, 190, CARAMEL)
    cv.ellipse(280, 530, 50, 150, CARAMEL_LT, alpha=0.7)
    cv.ellipse(744, 530, 50, 150, CARAMEL_LT, alpha=0.7)

    # --- Head: big round white face. ---
    cv.ellipse(512, 430, 262, 248, WHITE)
    # Fluffy tuft on top.
    cv.circle(452, 206, 48, WHITE)
    cv.circle(512, 192, 54, WHITE)
    cv.circle(572, 206, 48, WHITE)
    # Caramel patch over the puppy's left eye (viewer's right).
    cv.ellipse(622, 392, 92, 76, CARAMEL_LT, alpha=0.9)
    cv.ellipse(622, 392, 92, 76, CARAMEL, alpha=0.0)

    # --- Eyebrows + huge glossy eyes. ---
    cv.ellipse(408, 356, 52, 22, CREAM, alpha=0.9)
    cv.ellipse(616, 356, 52, 22, CREAM, alpha=0.9)
    for ex in (408, 616):
        cv.circle(ex, 424, 50, EYE)
        # The "please adopt me" sparkle.
        cv.circle(ex - 17, 406, 16, (255, 255, 255))
        cv.circle(ex + 15, 440, 8, (255, 255, 255), alpha=0.9)

    # --- Muzzle, nose, smile, tongue. ---
    cv.ellipse(512, 560, 158, 108, CREAM)
    cv.ellipse(512, 560, 158, 108, (255, 252, 246), alpha=0.0)
    # Soft rounded-triangle nose.
    cv.poly([(458, 494), (566, 494), (540, 532), (512, 540),
             (484, 532)], NOSE)
    cv.ellipse(512, 512, 52, 20, NOSE)
    cv.circle(490, 504, 11, (255, 255, 255), alpha=0.55)
    # Smile curves: rows of small dots along two arcs.
    for t in range(0, 21):
        a = math.pi * (0.15 + 0.35 * t / 20)
        x = int(512 - 104 * math.cos(a) * 0.9)
        y = int(544 + 46 * math.sin(a))
        cv.circle(x, y, 4, (120, 82, 52))
        x2 = int(512 + 104 * math.cos(a) * 0.9)
        cv.circle(x2, y, 4, (120, 82, 52))
    # Happy pink tongue lolling out.
    cv.ellipse(512, 622, 52, 62, TONGUE)
    cv.ellipse(512, 608, 52, 40, TONGUE)
    for dy in range(-28, 44, 6):
        cv.set(512, 616 + dy, TONGUE_DK)

    # --- Blush cheeks + freckles. ---
    cv.ellipse(322, 540, 42, 26, BLUSH, alpha=0.45)
    cv.ellipse(702, 540, 42, 26, BLUSH, alpha=0.45)
    for fx, fy in [(452, 576), (468, 596), (572, 576), (556, 596)]:
        cv.circle(fx, fy, 3, (150, 105, 60))

    # --- Fur texture: short deterministic speckles on head + body. ---
    for _ in range(800):
        ang = rng.uniform(0, 2 * math.pi)
        rad = rng.uniform(0, 1) ** 0.5
        x = int(512 + math.cos(ang) * 258 * rad)
        y = int(430 + math.sin(ang) * 244 * rad)
        if 240 < y < 660 and abs(x - 512) < 262:
            col = rng.choice([CREAM_DK, (245, 238, 226), (232, 218, 196)])
            cv.set(x, y, col)
            cv.set(x + 1, y, col)

    # --- Front paws planted at the bottom edge. ---
    cv.ellipse(420, 992, 88, 44, CREAM_DK)
    cv.ellipse(604, 992, 88, 44, CREAM_DK)
    cv.ellipse(420, 986, 88, 40, WHITE)
    cv.ellipse(604, 986, 88, 40, WHITE)
    for px in (420, 604):
        for tx in (-30, 0, 30):
            cv.set(px + tx, 968, (150, 105, 60))
            cv.set(px + tx, 969, (150, 105, 60))

    # --- A little orange butterfly the puppy is watching. ---
    bx, by = 806, 300
    cv.ellipse(bx - 26, by - 8, 26, 16, (255, 150, 60))
    cv.ellipse(bx + 26, by - 8, 26, 16, (255, 150, 60))
    cv.ellipse(bx - 20, by + 14, 18, 12, (255, 190, 90))
    cv.ellipse(bx + 20, by + 14, 18, 12, (255, 190, 90))
    cv.circle(bx, by, 7, (60, 40, 30))
    cv.set(bx - 6, by - 14, (60, 40, 30))
    cv.set(bx + 6, by - 14, (60, 40, 30))


def main():
    cv = Canvas(W, H)
    draw_puppy(cv)
    size = cv.save_png(OUT)
    print(f"wrote {OUT} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
