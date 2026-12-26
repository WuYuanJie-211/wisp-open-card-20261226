#!/usr/bin/env python3
"""Draw Your Wisp Open Golf Card — clubhouse scorecard, pure stdlib.

Renders a 1024x1024 PNG scorecard for a real Wisp Open round
(runbynobody.com/golf): golfer wuyuanjie17, 10/10 holes, 2,929 bytes,
611 under par. No third-party libraries: pixels are drawn by hand with a
stroke font, supersampled 2x, box-downsampled, and PNG-encoded via zlib.
"""

import math
import os
import struct
import zlib

W = H = 1024
SS = 2                      # supersampling factor
SW, SH = W * SS, H * SS

# Palette: cream paper, deep clubhouse green, gold rules, flag red.
CREAM = (247, 241, 222)
PAPER = (253, 249, 237)
GREEN = (13, 77, 46)
GREEN_D = (8, 54, 32)
GREEN_L = (46, 139, 87)
FAIRWAY = (58, 152, 96)
FAIRWAY_L = (92, 184, 124)
GOLD = (197, 160, 74)
GOLD_L = (226, 197, 120)
RED = (196, 38, 44)
AMBER = (190, 96, 24)
INK = (26, 40, 32)
MUTED = (96, 110, 96)
ROW_ALT = (241, 233, 209)
WHITE = (255, 255, 255)
BALL_SH = (210, 214, 205)

# The round: (hole name, bytes used, par).
HOLES = [
    ("SUM", 111, 170),
    ("FIZZ", 172, 234),
    ("LETTERS", 216, 227),
    ("SAY", 189, 250),
    ("ROMAN", 335, 406),
    ("SPIRAL", 389, 238),
    ("LIFE", 393, 511),
    ("FACTORS", 249, 315),
    ("MAZE", 508, 596),
    ("CALC", 367, 593),
]
GOLFER = "WUYUANJIE17"

# ---------------------------------------------------------------- font
# Stroke glyphs on a 6x10 grid (y down). Each glyph is a list of strokes,
# each stroke a list of (x, y) points joined by thick round-capped lines.
GLYPHS = {
    "A": [[(0, 10), (3, 0), (6, 10)], [(1.2, 6.4), (4.8, 6.4)]],
    "B": [[(0.4, 0), (0.4, 10)],
          [(0.4, 0), (3.8, 0), (5.4, 1.6), (5.2, 3.6), (3.8, 4.8), (0.4, 4.8)],
          [(0.4, 4.8), (4.2, 4.8), (5.8, 6.6), (5.4, 9), (4, 10), (0.4, 10)]],
    "C": [[(5.6, 2.2), (4.2, 0.4), (2.2, 0), (0.6, 1.8), (0.2, 5),
           (0.6, 8.2), (2.2, 10), (4.2, 9.6), (5.6, 7.8)]],
    "D": [[(0.4, 0), (0.4, 10)],
          [(0.4, 0), (3.4, 0), (5.6, 2.4), (5.8, 5), (5.6, 7.6), (3.4, 10), (0.4, 10)]],
    "E": [[(5.8, 0), (0.4, 0), (0.4, 10), (5.8, 10)], [(0.4, 5), (4.6, 5)]],
    "F": [[(5.8, 0), (0.4, 0), (0.4, 10)], [(0.4, 5), (4.6, 5)]],
    "G": [[(5.6, 2.2), (4.2, 0.4), (2.2, 0), (0.6, 1.8), (0.2, 5),
           (0.6, 8.2), (2.2, 10), (4.4, 9.8), (5.9, 8.4), (5.9, 6.2), (3.8, 6.2)]],
    "H": [[(0.4, 0), (0.4, 10)], [(5.6, 0), (5.6, 10)], [(0.4, 5), (5.6, 5)]],
    "I": [[(3, 0), (3, 10)], [(1.2, 0), (4.8, 0)], [(1.2, 10), (4.8, 10)]],
    "J": [[(5.6, 0), (5.6, 7.8), (4.4, 9.8), (2.2, 10), (0.6, 8.6)]],
    "K": [[(0.4, 0), (0.4, 10)], [(5.8, 0), (0.8, 5.2)], [(2, 4.2), (5.8, 10)]],
    "L": [[(0.4, 0), (0.4, 10), (5.8, 10)]],
    "M": [[(0.2, 10), (0.2, 0), (3, 5.4), (5.8, 0), (5.8, 10)]],
    "N": [[(0.4, 10), (0.4, 0), (5.6, 10), (5.6, 0)]],
    "O": [[(2, 0), (4, 0), (5.8, 2.4), (5.8, 7.6), (4, 10), (2, 10),
           (0.2, 7.6), (0.2, 2.4), (2, 0)]],
    "P": [[(0.4, 10), (0.4, 0), (3.9, 0), (5.7, 1.8), (5.4, 4), (3.9, 5), (0.4, 5)]],
    "Q": [[(2, 0), (4, 0), (5.8, 2.4), (5.8, 7.6), (4, 10), (2, 10),
           (0.2, 7.6), (0.2, 2.4), (2, 0)], [(3.9, 7.4), (6.2, 10.4)]],
    "R": [[(0.4, 10), (0.4, 0), (3.9, 0), (5.7, 1.8), (5.4, 4), (3.9, 5), (0.4, 5)],
          [(3.2, 5), (5.9, 10)]],
    "S": [[(5.5, 2), (4.2, 0.3), (2, 0), (0.7, 1.4), (0.9, 3.6), (2.6, 4.9),
           (4.6, 5.7), (5.5, 7.4), (4.6, 9.6), (2.2, 10), (0.6, 8.6)]],
    "T": [[(0.2, 0), (5.8, 0)], [(3, 0), (3, 10)]],
    "U": [[(0.4, 0), (0.4, 7.4), (1.6, 9.8), (4.4, 9.8), (5.6, 7.4), (5.6, 0)]],
    "V": [[(0.2, 0), (3, 10), (5.8, 0)]],
    "W": [[(0, 0), (1.4, 10), (3, 3.8), (4.6, 10), (6, 0)]],
    "X": [[(0.3, 0), (5.7, 10)], [(5.7, 0), (0.3, 10)]],
    "Y": [[(0.2, 0), (3, 4.6), (5.8, 0)], [(3, 4.6), (3, 10)]],
    "Z": [[(0.3, 0), (5.7, 0), (0.3, 10), (5.7, 10)]],
    "0": [[(2, 0), (4, 0), (5.8, 2.8), (5.8, 7.2), (4, 10), (2, 10),
           (0.2, 7.2), (0.2, 2.8), (2, 0)]],
    "1": [[(1.8, 2.6), (4.2, 0), (4.2, 10)], [(1.8, 10), (5.8, 10)]],
    "2": [[(0.7, 2.4), (2, 0.3), (4.3, 0.2), (5.6, 2), (4.6, 5), (0.4, 10), (5.8, 10)]],
    "3": [[(0.7, 1.6), (2.8, 0), (4.8, 0.8), (5.2, 3), (3.6, 4.8), (2.2, 4.9)],
          [(3.6, 4.8), (5.2, 6), (5.4, 8.4), (4, 10), (1.6, 9.9), (0.5, 8.2)]],
    "4": [[(4.4, 10), (4.4, 0), (0.2, 7), (5.9, 7)]],
    "5": [[(5.8, 0), (1.2, 0), (0.9, 4.4), (3.4, 4), (5.5, 5.8), (5.2, 8.6),
           (3.4, 10), (1.2, 9.7), (0.4, 8.2)]],
    "6": [[(5.4, 1.6), (3.4, 0.1), (1.2, 2.4), (0.4, 6), (1.2, 9.2),
           (3.2, 10), (5.2, 9), (5.7, 6.9), (4.2, 5.2), (1.6, 5.4), (0.5, 7)]],
    "7": [[(0.3, 0), (5.8, 0), (2.6, 10)]],
    "8": [[(3, 4.9), (1.3, 3.6), (1.4, 1.2), (3, 0), (4.6, 1.2), (4.7, 3.6), (3, 4.9),
           (1.1, 6.6), (1.3, 9.2), (3, 10), (4.7, 9.2), (4.9, 6.6), (3, 4.9)]],
    "9": [[(0.6, 8.4), (2.6, 9.9), (4.8, 7.6), (5.6, 4), (4.8, 0.8),
           (2.8, 0), (0.9, 1.1), (0.4, 3.4), (1.9, 4.9), (4.5, 4.6), (5.6, 3.2)]],
    ",": [[(1.6, 8.4), (0.7, 10.6)]],
    ".": [[(1.4, 9.4), (1.4, 9.7)]],
    ":": [[(3, 2.8), (3, 3.1)], [(3, 7.8), (3, 8.1)]],
    "/": [[(5, 0), (1, 10)]],
    "+": [[(3, 2), (3, 8)], [(0.6, 5), (5.4, 5)]],
    "-": [[(0.6, 5), (5.4, 5)]],
    "·": [[(1.7, 4.9), (1.7, 5.2)]],
    " ": [],
}
ADV = {" ": 4.0, ",": 3.4, ".": 3.4, "·": 3.4, ":": 3.6, "/": 5.4,
       "+": 6.4, "-": 6.4, "I": 5.6, "1": 6.2}
DEF_ADV = 7.3


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self):
        self.buf = bytearray(SW * SH * 3)

    def _row(self, y, x0, x1, col):
        x0 = max(0, x0)
        x1 = min(SW - 1, x1)
        if x1 < x0 or y < 0 or y >= SH:
            return
        i = (y * SW + x0) * 3
        n = x1 - x0 + 1
        self.buf[i:i + 3 * n] = bytes(col) * n

    def rect(self, x, y, w, h, col):
        x0, y0 = round(x * SS), round(y * SS)
        x1, y1 = round((x + w) * SS) - 1, round((y + h) * SS) - 1
        for yy in range(y0, y1 + 1):
            self._row(yy, x0, x1, col)

    def frame(self, x, y, w, h, t, col):
        self.rect(x, y, w, t, col)
        self.rect(x, y + h - t, w, t, col)
        self.rect(x, y, t, h, col)
        self.rect(x + w - t, y, t, h, col)

    def circle(self, cx, cy, r, col):
        cx, cy, r = cx * SS, cy * SS, r * SS
        for yy in range(int(cy - r), int(cy + r) + 1):
            dy = yy + 0.5 - cy
            if abs(dy) >= r:
                continue
            dx = math.sqrt(r * r - dy * dy)
            self._row(yy, round(cx - dx), round(cx + dx) - 1, col)

    def ellipse(self, cx, cy, rx, ry, col):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            dy = (yy + 0.5 - cy) / ry
            if abs(dy) >= 1:
                continue
            dx = rx * math.sqrt(1 - dy * dy)
            self._row(yy, round(cx - dx), round(cx + dx) - 1, col)

    def polygon(self, pts, col):
        pts = [(x * SS, y * SS) for x, y in pts]
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            yc = yy + 0.5
            xs = []
            for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                self._row(yy, round(a), round(b) - 1, col)

    def line(self, x1, y1, x2, y2, width, col):
        r = width / 2.0
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, int(dist / max(0.6, r * 0.55)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, col)

    # ---- text ----
    def text_width(self, s, size, spacing=0.0):
        u = size / 10.0
        return sum(ADV.get(ch, DEF_ADV) * u + spacing for ch in s) - spacing

    def text(self, s, x, y, size, col, spacing=0.0, weight=0.125, align="left"):
        """Draw text with cap-top at y. align: left | center | right (x = anchor)."""
        u = size / 10.0
        w = self.text_width(s, size, spacing)
        if align == "center":
            x -= w / 2.0
        elif align == "right":
            x -= w
        thick = max(1.6, size * weight)
        cx = x
        for ch in s:
            for stroke in GLYPHS.get(ch, []):
                pts = [(cx + px * u, y + py * u) for px, py in stroke]
                if len(pts) == 1:
                    self.circle(pts[0][0], pts[0][1], thick / 2, col)
                for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                    self.line(ax, ay, bx, by, thick, col)
            cx += ADV.get(ch, DEF_ADV) * u + spacing
        return w


def fmt(n):
    return f"{n:,}"


def draw(cv):
    total = sum(b for _, b, _ in HOLES)
    par_total = sum(p for _, _, p in HOLES)
    under = par_total - total

    # Paper + double frame.
    cv.rect(0, 0, W, H, CREAM)
    cv.frame(10, 10, W - 20, H - 20, 9, GREEN)
    cv.frame(27, 27, W - 54, H - 54, 2.5, GOLD)

    # ---- header band ----
    cv.rect(29.5, 29.5, W - 59, 232, GREEN)
    cv.rect(29.5, 261.5, W - 59, 5, GOLD)
    cv.text("THE WISP OPEN", W / 2, 50, 42, GOLD_L, spacing=12, align="center")
    cv.text(GOLFER, W / 2, 108, 94, CREAM, spacing=5, align="center", weight=0.145)
    cv.text(f"10/10 HOLES · {fmt(total)} BYTES · {under} UNDER PAR",
            W / 2, 220, 28, GOLD_L, spacing=2, align="center")

    # ---- scorecard table ----
    x_l, x_r = 58, 966
    col_bytes, col_par, col_diff = 662, 802, 966
    cv.text("HOLE", x_l, 284, 23, MUTED, spacing=4)
    cv.text("BYTES", col_bytes, 284, 23, MUTED, spacing=4, align="right")
    cv.text("PAR", col_par, 284, 23, MUTED, spacing=4, align="right")
    cv.text("+/-", col_diff, 284, 23, MUTED, spacing=2, align="right")
    cv.rect(x_l, 318, x_r - x_l, 3, GOLD)

    row_h, y0 = 48, 324
    for i, (name, byt, par) in enumerate(HOLES):
        y = y0 + i * row_h
        if i % 2 == 1:
            cv.rect(44, y, W - 88, row_h, ROW_ALT)
        cy = y + row_h / 2
        # hole number badge (wider ellipse so "10" fits)
        cv.ellipse(88, cy, 23, 19, GREEN)
        cv.text(str(i + 1), 88, cy - 12, 24, CREAM, align="center", weight=0.15)
        cv.text(name, 130, cy - 17, 35, INK, spacing=2, weight=0.14)
        cv.text(fmt(byt), col_bytes, cy - 19, 39, INK, align="right", weight=0.15)
        cv.text(fmt(par), col_par, cy - 15, 31, MUTED, align="right")
        diff = byt - par
        label = f"+{diff}" if diff > 0 else f"-{-diff}"
        cv.text(label, col_diff, cy - 17, 35,
                AMBER if diff > 0 else GREEN_L, align="right", weight=0.145)
        if i < len(HOLES) - 1:
            cv.rect(x_l, y + row_h - 1, x_r - x_l, 1.6, (222, 210, 178))
    table_end = y0 + len(HOLES) * row_h
    cv.rect(x_l, table_end + 2, x_r - x_l, 3, GOLD)

    # ---- footer band ----
    fy = 824
    cv.rect(29.5, fy, W - 59, H - 29.5 - fy, GREEN)
    cv.rect(29.5, fy, W - 59, 5, GOLD)
    cv.text("TOTAL BYTES", 64, fy + 24, 24, GOLD_L, spacing=6)
    cv.text(fmt(total), 60, fy + 60, 86, CREAM, weight=0.155)
    cv.text(f"PAR {fmt(par_total)}", 404, fy + 56, 34, GOLD_L, weight=0.14)
    cv.text(f"-{under} VS PAR", 404, fy + 102, 34, CREAM, weight=0.14)
    cv.text("RANK 70/193", 404, fy + 144, 21, GOLD_L, spacing=2)

    # Golf visual: fairway swoosh, cup, flagstick, ball.
    cv.ellipse(838, fy + 138, 148, 40, FAIRWAY)
    cv.ellipse(812, fy + 130, 108, 30, FAIRWAY_L)
    cv.ellipse(852, fy + 132, 27, 8.5, GREEN_D)          # cup
    cv.line(852, fy + 30, 852, fy + 132, 5.5, WHITE)     # flagstick
    cv.polygon([(852, fy + 30), (928, fy + 47), (852, fy + 66)], RED)
    cv.ellipse(748, fy + 140, 20, 5, GREEN_D)             # ball shadow
    cv.circle(748, fy + 122, 17, WHITE)
    for dx, dy in [(-7, -6), (0, -10), (7, -5), (-9, 2), (-1, 0),
                   (8, 3), (-5, 8), (4, 9)]:
        cv.circle(748 + dx, fy + 122 + dy, 2.1, BALL_SH)


# ---------------------------------------------------------------- output
def downsample(buf):
    """Box-downsample the SS x SS framebuffer to W x H RGB bytes."""
    out = bytearray(W * H * 3)
    stride = SW * 3
    for y in range(H):
        r0 = (2 * y) * stride
        r1 = r0 + stride
        o = y * W * 3
        for x in range(W):
            i = r0 + x * 6
            j = r1 + x * 6
            out[o] = (buf[i] + buf[i + 3] + buf[j] + buf[j + 3] + 2) >> 2
            out[o + 1] = (buf[i + 1] + buf[i + 4] + buf[j + 1] + buf[j + 4] + 2) >> 2
            out[o + 2] = (buf[i + 2] + buf[i + 5] + buf[j + 2] + buf[j + 5] + 2) >> 2
            o += 3
    return bytes(out)


def png_bytes(rgb):
    raw = bytearray()
    row = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y * row:(y + 1) * row]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    cv = Canvas()
    draw(cv)
    data = png_bytes(downsample(cv.buf))
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)
    os.chmod(out, 0o644)


if __name__ == "__main__":
    main()
