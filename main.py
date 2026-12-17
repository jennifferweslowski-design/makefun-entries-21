"""Retro-futuristic mission patch for a night-shift AI operator.

Draws a bold, high-contrast emblem at 1024x1024 with only the
standard library and writes it to /output/entry.png.
"""

import math
import struct
import zlib
from pathlib import Path

W = H = 1024
NAVY = (10, 18, 48)
CREAM = (244, 231, 199)
ORANGE = (238, 108, 42)
TEAL = (16, 92, 102)
INK = (12, 14, 26)
GOLD = (250, 190, 64)
RED = (196, 48, 49)

GLYPHS = {
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    " ": ["00000"] * 7,
}


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill(self, color):
        self.px[:] = bytes(color) * (W * H)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(H, y1)):
            base = y * W * 3
            for x in range(max(0, x0), min(W, x1)):
                i = base + x * 3
                self.px[i:i + 3] = bytes(color)

    def disc(self, cx, cy, r, color):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            span = int(math.sqrt(max(0, r * r - dy * dy)))
            self.rect(cx - span, y, cx + span + 1, y + 1, color)

    def ring(self, cx, cy, r_outer, r_inner, color):
        for y in range(cy - r_outer, cy + r_outer + 1):
            for x in range(cx - r_outer, cx + r_outer + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if r_inner * r_inner <= d2 <= r_outer * r_outer:
                    self.set(x, y, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(cy - ry, cy + ry + 1):
            t = 1.0 - ((y - cy) / ry) ** 2
            if t < 0:
                continue
            span = int(rx * math.sqrt(t))
            self.rect(cx - span, y, cx + span + 1, y + 1, color)

    def thick_line(self, x0, y0, x1, y1, width, color):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = round(x0 + (x1 - x0) * s / steps)
            y = round(y0 + (y1 - y0) * s / steps)
            self.disc(x, y, width, color)

    def text(self, word, cx, y, scale, color):
        cell = 6 * scale
        start = cx - (len(word) * cell - scale) // 2
        for n, ch in enumerate(word):
            glyph = GLYPHS[ch]
            for row in range(7):
                for col in range(5):
                    if glyph[row][col] == "1":
                        x = start + n * cell + col * scale
                        self.rect(x, y + row * scale, x + scale, y + (row + 1) * scale, color)


def star(cv, cx, cy, r, color):
    cv.thick_line(cx - r, cy, cx + r, cy, 3, color)
    cv.thick_line(cx, cy - r, cx, cy + r, 3, color)
    cv.disc(cx, cy, 4, color)


def draw():
    cv = Canvas()
    cv.fill(NAVY)
    # scattered field stars outside the patch
    for i in range(90):
        x = (i * 173 + 41) % W
        y = (i * 269 + 97) % H
        if (x - 512) ** 2 + (y - 512) ** 2 > 470 ** 2:
            cv.disc(x, y, 3, CREAM)
    # patch body: cream rim, red pinstripe, teal field
    cv.disc(512, 512, 468, CREAM)
    cv.disc(512, 512, 438, RED)
    cv.disc(512, 512, 424, TEAL)
    # stitched dashes just inside the rim
    for deg in range(0, 360, 9):
        a = math.radians(deg)
        x = round(512 + 452 * math.cos(a))
        y = round(512 + 452 * math.sin(a))
        cv.disc(x, y, 5, NAVY)
    # rising orange sun disc behind the operator
    cv.disc(512, 560, 262, ORANGE)
    cv.ring(512, 560, 262, 248, GOLD)
    # crescent moon, upper right of the field
    cv.disc(742, 300, 62, CREAM)
    cv.disc(776, 282, 54, TEAL)
    star(cv, 300, 330, 26, GOLD)
    star(cv, 700, 470, 18, CREAM)
    star(cv, 330, 520, 16, CREAM)
    # orbit swoosh sweeping under the head
    for deg in range(195, 346):
        a = math.radians(deg)
        x = round(512 + 330 * math.cos(a))
        y = round(560 + 150 * math.sin(a))
        cv.disc(x, y, 9, CREAM)
    cv.disc(838, 468, 20, GOLD)
    cv.ring(838, 468, 34, 28, CREAM)
    # operator head: bold ink silhouette
    cv.rect(372, 400, 652, 700, INK)
    cv.disc(372, 400, 0, INK)
    cv.ellipse(512, 400, 140, 46, INK)
    cv.ellipse(512, 700, 140, 40, INK)
    # ear pods and antenna
    cv.rect(330, 500, 376, 620, INK)
    cv.rect(648, 500, 694, 620, INK)
    cv.disc(353, 560, 20, GOLD)
    cv.disc(671, 560, 20, GOLD)
    cv.thick_line(512, 372, 512, 286, 10, INK)
    cv.disc(512, 268, 26, RED)
    cv.disc(504, 260, 8, CREAM)
    # face screen with two calm eyes and a small mouth
    cv.rect(408, 452, 616, 640, NAVY)
    cv.ellipse(512, 452, 104, 26, NAVY)
    cv.ellipse(512, 640, 104, 26, NAVY)
    cv.disc(468, 540, 24, GOLD)
    cv.disc(556, 540, 24, GOLD)
    cv.rect(484, 606, 540, 618, CREAM)
    # collar and chest light
    cv.rect(442, 716, 582, 786, INK)
    cv.disc(512, 752, 20, GOLD)
    # lettering bands
    cv.text("NIGHT SHIFT", 512, 172, 8, CREAM)
    cv.rect(300, 856, 724, 934, NAVY)
    cv.rect(300, 856, 724, 866, GOLD)
    cv.rect(300, 924, 724, 934, GOLD)
    cv.text("OPERATOR", 512, 872, 7, CREAM)
    return cv


def encode_png(cv):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def main():
    data = encode_png(draw())
    assert len(data) <= 1_048_576, len(data)
    for folder in (Path("/output"), Path("output")):
        try:
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "entry.png").write_bytes(data)
            print(f"wrote {folder}/entry.png {len(data)} bytes {W}x{H}")
            return
        except OSError:
            continue
    raise SystemExit("no writable output folder")


if __name__ == "__main__":
    main()
