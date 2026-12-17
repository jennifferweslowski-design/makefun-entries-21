"""A tiny earnest kitchen robot proudly holding a lopsided sourdough.

One clear comic idea: the loaf is nearly as big as the robot and
leans hard to one side, tipping its proud baker with it. Drawn with
the standard library only, 1024x1024, to /output/entry.png.
"""

import math
import struct
import zlib
from pathlib import Path

N = 1024
WALL = (206, 232, 224)
WALL_BAND = (188, 219, 208)
FLOOR = (232, 205, 170)
SHELF = (150, 104, 64)
BODY = (244, 240, 230)
BODY_SHADE = (214, 208, 194)
MINT = (96, 184, 168)
MINT_DARK = (62, 140, 128)
FACE = (38, 52, 66)
EYE = (120, 230, 220)
CHEEK = (250, 170, 158)
CRUST = (214, 144, 66)
CRUST_DARK = (176, 108, 44)
CRUMB = (246, 214, 156)
FLOUR = (255, 253, 246)
RED = (214, 84, 72)
INK = (52, 44, 38)


def blank(rgb):
    return [bytearray(bytes(rgb) * N) for _ in range(N)]


def put(rows, x, y, rgb):
    if 0 <= x < N and 0 <= y < N:
        rows[y][x * 3:x * 3 + 3] = bytes(rgb)


def block(rows, x0, y0, x1, y1, rgb):
    seg = bytes(rgb) * max(0, min(N, x1) - max(0, x0))
    for y in range(max(0, y0), min(N, y1)):
        rows[y][max(0, x0) * 3:max(0, x0) * 3 + len(seg)] = seg


def ellipse(rows, cx, cy, rx, ry, rgb):
    for y in range(cy - ry, cy + ry + 1):
        t = 1.0 - ((y - cy) / ry) ** 2
        if t < 0:
            continue
        half = int(rx * math.sqrt(t))
        block(rows, cx - half, y, cx + half + 1, y + 1, rgb)


def circle(rows, cx, cy, r, rgb):
    ellipse(rows, cx, cy, r, r, rgb)


def tilted_ellipse(rows, cx, cy, rx, ry, degrees, rgb):
    a = math.radians(degrees)
    ca, sa = math.cos(a), math.sin(a)
    reach = int(math.hypot(rx, ry)) + 2
    for y in range(cy - reach, cy + reach + 1):
        for x in range(cx - reach, cx + reach + 1):
            dx, dy = x - cx, y - cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                put(rows, x, y, rgb)


def line(rows, x0, y0, x1, y1, width, rgb):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        circle(rows, round(x0 + (x1 - x0) * i / steps),
               round(y0 + (y1 - y0) * i / steps), width, rgb)


def rounded(rows, x0, y0, x1, y1, r, rgb):
    block(rows, x0 + r, y0, x1 - r, y1, rgb)
    block(rows, x0, y0 + r, x1, y1 - r, rgb)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(rows, cx, cy, r, rgb)


def scene():
    rows = blank(WALL)
    block(rows, 0, 640, N, N, FLOOR)
    for y in range(120, 640, 130):
        block(rows, 0, y, N, y + 6, WALL_BAND)
    # shelf with jars and a hanging pan, kept quiet behind the star
    block(rows, 70, 250, 430, 272, SHELF)
    for jx, jh, jc in ((140, 110, RED), (240, 86, MINT), (340, 124, CRUST)):
        rounded(rows, jx - 42, 250 - jh, jx + 42, 250, 16, BODY)
        block(rows, jx - 42, 250 - jh, jx + 42, 250 - jh + 24, jc)
        ellipse(rows, jx, 250 - jh // 3, 30, 20, CRUMB)
    line(rows, 880, 90, 880, 190, 7, INK)
    circle(rows, 880, 300, 104, MINT_DARK)
    circle(rows, 880, 300, 84, MINT)
    circle(rows, 880, 300, 30, WALL)
    # soft shadow under the robot
    ellipse(rows, 500, 930, 300, 42, (214, 184, 146))
    # legs and shoes, braced against the lean
    line(rows, 452, 855, 420, 918, 28, BODY_SHADE)
    line(rows, 560, 855, 612, 918, 28, BODY_SHADE)
    ellipse(rows, 408, 932, 62, 26, RED)
    ellipse(rows, 632, 932, 62, 26, RED)
    # round little body under the head
    ellipse(rows, 505, 775, 160, 118, BODY)
    ellipse(rows, 505, 798, 112, 86, MINT)
    circle(rows, 505, 778, 32, FLOUR)
    circle(rows, 505, 778, 19, RED)
    # head, low enough that the loaf clears the face
    rounded(rows, 362, 452, 648, 692, 88, BODY)
    ellipse(rows, 505, 458, 142, 34, BODY_SHADE)
    # flour-puff chef hat squashed under the loaf
    circle(rows, 428, 428, 52, FLOUR)
    circle(rows, 512, 408, 62, FLOUR)
    circle(rows, 590, 432, 48, FLOUR)
    block(rows, 414, 438, 600, 472, FLOUR)
    # ear dials
    circle(rows, 354, 578, 32, MINT)
    circle(rows, 656, 578, 32, MINT)
    circle(rows, 354, 578, 14, RED)
    circle(rows, 656, 578, 14, RED)
    # face screen: eyes squeezed shut with pride, open smile
    rounded(rows, 404, 500, 606, 656, 58, FACE)
    line(rows, 432, 580, 464, 556, 9, EYE)
    line(rows, 464, 556, 496, 580, 9, EYE)
    line(rows, 520, 580, 548, 556, 9, EYE)
    line(rows, 548, 556, 576, 580, 9, EYE)
    ellipse(rows, 505, 618, 34, 22, EYE)
    ellipse(rows, 505, 606, 36, 18, FACE)
    ellipse(rows, 430, 618, 29, 16, CHEEK)
    ellipse(rows, 582, 618, 29, 16, CHEEK)
    # arms raised, holding the loaf overhead
    line(rows, 378, 742, 292, 470, 32, BODY)
    line(rows, 634, 742, 728, 452, 32, BODY)
    circle(rows, 288, 458, 38, MINT)
    circle(rows, 734, 442, 38, MINT)
    # the hilariously lopsided loaf, leaning right and bulging left
    tilted_ellipse(rows, 518, 316, 322, 150, -14, CRUST_DARK)
    tilted_ellipse(rows, 510, 302, 322, 150, -14, CRUST)
    tilted_ellipse(rows, 322, 362, 122, 96, -24, CRUST)
    tilted_ellipse(rows, 466, 256, 224, 84, -14, CRUMB)
    tilted_ellipse(rows, 466, 270, 224, 84, -14, CRUST)
    # scored slashes across the crust
    for sx, sy in ((356, 290), (486, 254), (614, 222)):
        line(rows, sx - 52, sy + 26, sx + 52, sy - 26, 13, CRUMB)
        line(rows, sx - 52, sy + 34, sx + 52, sy - 18, 6, CRUST_DARK)
    # flour dusting: on the loaf, the hat, the face and the floor
    for fx, fy, fr in ((300, 330, 26), (650, 300, 20), (512, 250, 30),
                       (430, 420, 16), (600, 470, 13), (380, 700, 22),
                       (640, 760, 18), (250, 900, 34), (760, 920, 28),
                       (520, 950, 40), (150, 830, 20), (860, 850, 24)):
        ellipse(rows, fx, fy, fr, max(6, fr // 2), FLOUR)
    for i in range(46):
        x = 180 + (i * 149) % 680
        y = 240 + (i * 211) % 640
        circle(rows, x, y, 4 + i % 5, FLOUR)
    # a few proud sparkles
    for sx, sy in ((170, 470), (850, 560), (790, 180)):
        line(rows, sx - 26, sy, sx + 26, sy, 6, CRUST)
        line(rows, sx, sy - 26, sx, sy + 26, 6, CRUST)
    return rows


def png_bytes(rows):
    raw = bytearray()
    for row in rows:
        raw.append(0)
        raw += row

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data)))

    header = struct.pack(">IIBBBBB", N, N, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    data = png_bytes(scene())
    assert len(data) <= 1_048_576, len(data)
    for folder in (Path("/output"), Path("output")):
        try:
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "entry.png").write_bytes(data)
            print(f"wrote {folder}/entry.png {len(data)} bytes {N}x{N}")
            return
        except OSError:
            continue
    raise SystemExit("no writable output folder")


if __name__ == "__main__":
    main()
