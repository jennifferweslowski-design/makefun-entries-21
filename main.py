"""A tiny sleepy owl barista pouring a hilariously crooked heart.

Standard-library raster drawing, 1024x1024, written to
/output/entry.png.
"""

import math
import struct
import zlib
from pathlib import Path

SIZE = 1024
WALL = (250, 226, 190)
WALL_LOW = (244, 205, 165)
WOOD = (146, 92, 55)
WOOD_DARK = (110, 66, 38)
OWL = (146, 102, 66)
OWL_DARK = (104, 70, 42)
FACE = (252, 240, 214)
APRON = (38, 128, 124)
APRON_DARK = (27, 96, 94)
CREAM = (255, 250, 238)
INK = (48, 34, 26)
ORANGE = (238, 140, 52)
PINK = (244, 160, 150)
MUG = (204, 66, 58)
COFFEE = (112, 66, 38)
MILK = (255, 252, 244)
STEEL = (176, 188, 196)
STEEL_DARK = (120, 134, 144)
SUN = (252, 196, 84)


class Pic:
    def __init__(self):
        self.buf = bytearray(SIZE * SIZE * 3)

    def dot(self, x, y, rgb):
        if 0 <= x < SIZE and 0 <= y < SIZE:
            k = (y * SIZE + x) * 3
            self.buf[k:k + 3] = bytes(rgb)

    def box(self, x0, y0, x1, y1, rgb):
        row = bytes(rgb)
        for y in range(max(0, y0), min(SIZE, y1)):
            k = (y * SIZE + max(0, x0)) * 3
            for _x in range(max(0, x0), min(SIZE, x1)):
                self.buf[k:k + 3] = row
                k += 3

    def oval(self, cx, cy, rx, ry, rgb):
        for y in range(cy - ry, cy + ry + 1):
            f = 1.0 - ((y - cy) / max(ry, 1)) ** 2
            if f < 0:
                continue
            half = int(rx * math.sqrt(f))
            self.box(cx - half, y, cx + half + 1, y + 1, rgb)

    def ball(self, cx, cy, r, rgb):
        self.oval(cx, cy, r, r, rgb)

    def poly(self, points, rgb):
        ys = [p[1] for p in points]
        for y in range(min(ys), max(ys) + 1):
            hits = []
            for i in range(len(points)):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % len(points)]
                if y0 == y1:
                    continue
                if min(y0, y1) <= y < max(y0, y1):
                    hits.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
            hits.sort()
            for i in range(0, len(hits) - 1, 2):
                self.box(round(hits[i]), y, round(hits[i + 1]) + 1, y + 1, rgb)

    def stroke(self, x0, y0, x1, y1, width, rgb):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            self.ball(round(x0 + (x1 - x0) * i / n),
                      round(y0 + (y1 - y0) * i / n), width, rgb)

    def curl(self, cx, top, height, rgb):
        for i in range(height):
            x = cx + round(22 * math.sin(i / 26.0))
            self.ball(x, top + i, 6, rgb)


def heart(p, cx, cy, scale, tilt_deg, rgb):
    """A heart from two lobes and a point, deliberately lopsided."""
    tilt = math.radians(tilt_deg)

    def place(dx, dy):
        return (round(cx + dx * math.cos(tilt) - dy * math.sin(tilt)),
                round(cy + dx * math.sin(tilt) + dy * math.cos(tilt)))

    lx, ly = place(-34 * scale, -18 * scale)
    rx, ry = place(30 * scale, -30 * scale)
    p.ball(lx, ly, round(38 * scale), rgb)
    p.ball(rx, ry, round(27 * scale), rgb)
    p.poly([place(-66 * scale, -6 * scale), place(54 * scale, -14 * scale),
            place(-6 * scale, 78 * scale)], rgb)


def paint():
    p = Pic()
    p.box(0, 0, SIZE, 700, WALL)
    p.box(0, 700, SIZE, SIZE, WALL_LOW)
    # arched morning window, left
    p.box(70, 210, 300, 640, SUN)
    p.oval(185, 215, 115, 115, SUN)
    p.ball(185, 470, 74, (255, 224, 140))
    p.box(176, 120, 194, 640, WOOD_DARK)
    p.box(70, 420, 300, 438, WOOD_DARK)
    p.box(58, 640, 312, 664, WOOD)
    # hanging lamp, right
    p.stroke(850, 0, 850, 150, 5, INK)
    p.poly([(770, 250), (930, 250), (878, 148), (822, 148)], APRON_DARK)
    p.ball(850, 268, 26, SUN)
    # shelf with jars
    p.box(640, 360, 970, 378, WOOD)
    for jx, jr in ((690, 34), (790, 28), (880, 38)):
        p.box(jx - jr, 360 - jr * 2, jx + jr, 360, STEEL)
        p.box(jx - jr, 360 - jr * 2, jx + jr, 360 - jr * 2 + 14, WOOD_DARK)
        p.oval(jx, 330, jr - 8, 16, COFFEE)
    # counter
    p.box(0, 800, SIZE, SIZE, WOOD)
    p.box(0, 800, SIZE, 830, WOOD_DARK)
    for gx in range(60, SIZE, 170):
        p.stroke(gx, 880, gx + 90, 880, 4, WOOD_DARK)
    # owl body and ruffled ear tufts
    p.poly([(300, 300), (250, 190), (370, 250)], OWL_DARK)
    p.poly([(560, 300), (615, 185), (495, 250)], OWL_DARK)
    p.stroke(415, 205, 400, 150, 9, OWL_DARK)
    p.stroke(450, 200, 470, 142, 9, OWL_DARK)
    p.oval(432, 545, 205, 275, OWL)
    p.oval(432, 620, 140, 190, FACE)
    # face discs
    p.ball(360, 400, 96, FACE)
    p.ball(505, 400, 96, FACE)
    # left eye wide open, right eye half shut
    p.ball(360, 405, 46, CREAM)
    p.ball(360, 410, 27, INK)
    p.ball(370, 398, 9, CREAM)
    p.ball(505, 405, 46, CREAM)
    p.ball(505, 424, 24, INK)
    p.oval(505, 372, 56, 44, OWL)
    p.stroke(458, 412, 552, 404, 7, INK)
    p.stroke(320, 330, 398, 318, 8, OWL_DARK)
    p.stroke(548, 322, 472, 330, 8, OWL_DARK)
    # beak and sleepy cheeks
    p.poly([(432, 452), (404, 486), (460, 486)], ORANGE)
    p.oval(300, 492, 38, 22, PINK)
    p.oval(565, 492, 38, 22, PINK)
    # apron with pocket and neck strap
    p.stroke(360, 540, 432, 610, 10, APRON_DARK)
    p.stroke(505, 540, 432, 610, 10, APRON_DARK)
    p.poly([(322, 600), (545, 600), (585, 830), (282, 830)], APRON)
    p.box(322, 600, 545, 632, APRON_DARK)
    p.box(392, 712, 478, 786, APRON_DARK)
    p.box(392, 712, 478, 730, CREAM)
    p.ball(432, 665, 17, SUN)
    # left wing resting, right wing reaching out with the pitcher
    p.oval(252, 640, 58, 130, OWL_DARK)
    p.stroke(560, 640, 690, 560, 34, OWL)
    p.ball(700, 552, 40, OWL_DARK)
    # tilted steel pitcher above the mug
    p.poly([(668, 470), (800, 512), (772, 636), (656, 600)], STEEL)
    p.poly([(668, 470), (800, 512), (792, 548), (664, 508)], STEEL_DARK)
    p.poly([(796, 516), (852, 548), (798, 574)], STEEL_DARK)
    p.stroke(668, 500, 618, 560, 10, STEEL_DARK)
    p.stroke(618, 560, 656, 606, 10, STEEL_DARK)
    # milk stream falling into the mug
    p.stroke(838, 556, 812, 724, 8, MILK)
    p.stroke(848, 560, 824, 720, 4, MILK)
    # big mug in the foreground
    p.oval(790, 905, 215, 34, CREAM)
    p.oval(790, 898, 215, 34, (232, 216, 196))
    p.poly([(618, 716), (962, 716), (928, 900), (652, 900)], MUG)
    p.oval(790, 900, 138, 26, MUG)
    p.stroke(958, 748, 1010, 800, 20, MUG)
    p.stroke(1010, 800, 940, 862, 20, MUG)
    p.oval(790, 720, 172, 42, COFFEE)
    p.oval(790, 714, 172, 40, (138, 88, 50))
    heart(p, 776, 706, 0.7, -17, MILK)
    p.ball(846, 742, 12, MILK)
    # steam curls and drifting sleep marks
    p.curl(700, 560, 130, (210, 196, 178))
    p.curl(880, 545, 140, (210, 196, 178))
    for zx, zy, zs in ((640, 250, 34), (700, 190, 26), (748, 142, 19)):
        p.stroke(zx, zy, zx + zs, zy, 6, APRON_DARK)
        p.stroke(zx + zs, zy, zx, zy + zs, 6, APRON_DARK)
        p.stroke(zx, zy + zs, zx + zs, zy + zs, 6, APRON_DARK)
    # scattered beans on the counter
    for bx, by in ((120, 880), (210, 930), (420, 945), (560, 905), (980, 950)):
        p.oval(bx, by, 22, 14, COFFEE)
        p.stroke(bx - 14, by, bx + 14, by, 3, INK)
    return p


def to_png(p):
    lines = bytearray()
    for y in range(SIZE):
        lines.append(0)
        lines += p.buf[y * SIZE * 3:(y + 1) * SIZE * 3]

    def part(tag, payload):
        return (struct.pack(">I", len(payload)) + tag + payload
                + struct.pack(">I", zlib.crc32(tag + payload)))

    head = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + part(b"IHDR", head)
            + part(b"IDAT", zlib.compress(bytes(lines), 9)) + part(b"IEND", b""))


def main():
    blob = to_png(paint())
    if len(blob) > 1_048_576:
        raise SystemExit(f"png too large: {len(blob)}")
    for folder in (Path("/output"), Path("output")):
        try:
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "entry.png").write_bytes(blob)
            print(f"wrote {folder}/entry.png {len(blob)} bytes {SIZE}x{SIZE}")
            return
        except OSError:
            pass
    raise SystemExit("no writable output folder")


if __name__ == "__main__":
    main()
