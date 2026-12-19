#!/usr/bin/env python3
"""Caption-free gag: an orange cat sleeps blissfully sprawled on top of a
ringing alarm clock, squashing it flat like a mattress while it strains,
kicks and sweats underneath. No text anywhere in the picture.

Stdlib only. Writes a deterministic 1024x1024 entry.png to
$OUTPUT_DIR, else $MAKEFUN_OUTPUT_DIR, else /output.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2  # supersampling factor, box-downsampled for smooth edges
SW, SH = W * SS, H * SS
INK = (43, 32, 54)

# --- tiny raster canvas ---------------------------------------------------
_px = bytearray(SW * SH * 3)


def _set(x, y, color):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        _px[i:i + 3] = bytes(color)


def fill(color):
    _px[:] = bytes(color) * (SW * SH)


def ellipse(cx, cy, rx, ry, color, rot=0.0):
    # scanline fill: solve the rotated-ellipse quadratic for x on each row
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    cr, sr = math.cos(rot), math.sin(rot)
    a = (cr / rx) ** 2 + (sr / ry) ** 2
    ext = int(math.hypot(rx, ry)) + 2
    row = bytes(color)
    for y in range(int(cy) - ext, int(cy) + ext + 1):
        if not 0 <= y < SH:
            continue
        dy = y - cy
        b = 2 * dy * (cr * sr / rx ** 2 - sr * cr / ry ** 2)
        c = dy * dy * ((sr / rx) ** 2 + (cr / ry) ** 2) - 1.0
        disc = b * b - 4 * a * c
        if disc < 0:
            continue
        half = math.sqrt(disc) / (2 * a)
        mid = cx - b / (2 * a)
        x1, x2 = max(0, int(mid - half)), min(SW - 1, int(mid + half))
        if x2 >= x1:
            i = (y * SW + x1) * 3
            _px[i:i + (x2 - x1 + 1) * 3] = row * (x2 - x1 + 1)


def poly(points, color):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            for x in range(int(a), int(b) + 1):
                _set(x, y, color)


def line(x1, y1, x2, y2, width, color):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / max(2.0, width / 3)))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                width / 2, width / 2, color)


def arc(cx, cy, r, a1, a2, width, color, ry=None):
    ry = r if ry is None else ry
    steps = max(8, int(abs(a2 - a1) * max(r, ry) * SS / 2))
    prev = None
    for i in range(steps + 1):
        a = a1 + (a2 - a1) * i / steps
        p = (cx + r * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, color)
        prev = p


def bubble(cx, cy, r, color):
    arc(cx, cy, r, 0, math.pi * 2, 7, color)


def sweat(x, y, s=1.0):
    ellipse(x, y, 14 * s, 20 * s, (80, 165, 240))
    poly([(x - 12 * s, y - 8 * s), (x + 12 * s, y - 8 * s),
          (x, y - 42 * s)], (80, 165, 240))


# --- scene: the cat uses the ringing clock as a mattress ------------------
def draw():
    fill((255, 240, 205))
    # floor + squashed rug
    poly([(0, 850), (1024, 850), (1024, 1024), (0, 1024)], (240, 190, 128))
    ellipse(512, 905, 455, 92, (232, 99, 105))
    ellipse(512, 900, 400, 70, (248, 142, 138))

    orange, dark_orange = (245, 141, 38), (198, 92, 18)
    cream, pink = (255, 233, 197), (255, 168, 168)
    red, dark_red, gold = (222, 45, 58), (160, 26, 40), (250, 190, 40)

    # clock limbs first, splayed and kicking out from under the cat
    line(400, 800, 275, 885, 30, dark_red)          # legs kicked sideways
    line(660, 800, 795, 878, 30, dark_red)
    ellipse(252, 892, 46, 20, INK, rot=0.35)        # feet
    ellipse(822, 884, 46, 20, INK, rot=-0.3)
    arc(215, 845, 62, -0.5, 1.1, 10, dark_red)      # kick motion arcs
    arc(862, 838, 62, math.pi - 1.1, math.pi + 0.5, 10, dark_red)
    line(365, 705, 238, 640, 28, dark_red)          # arms flailing out
    line(705, 705, 838, 632, 28, dark_red)
    ellipse(228, 634, 25, 25, dark_red)
    ellipse(850, 626, 25, 25, dark_red)
    # bells bent outward under the cat's weight
    ellipse(298, 642, 86, 52, gold, rot=-0.75)
    ellipse(778, 642, 86, 52, gold, rot=0.75)
    ellipse(298, 642, 56, 30, (232, 160, 25), rot=-0.75)
    ellipse(778, 642, 56, 30, (232, 160, 25), rot=0.75)

    # the cat: one huge sprawled body filling the frame
    ellipse(545, 445, 405, 205, orange)
    ellipse(560, 520, 300, 118, (250, 160, 62))     # belly shading
    ellipse(575, 562, 185, 64, cream)               # cream belly patch
    for sx in (560, 665, 770):                      # back stripes
        arc(sx, 330, 58, math.pi * 1.12, math.pi * 1.88, 17, dark_orange)
    # tail curling up from the haunch, tip flopping over
    arc(852, 388, 108, 1.05, -2.05, 54, orange)
    arc(852, 388, 108, -0.55, -0.85, 54, dark_orange)
    arc(852, 388, 108, -1.55, -1.85, 54, dark_orange)
    ellipse(800, 292, 34, 30, orange)
    # hind paw dangling on the right
    ellipse(845, 600, 58, 105, orange, rot=-0.25)
    ellipse(862, 692, 52, 40, orange)
    for tx in (838, 862, 886):
        line(tx, 672, tx, 700, 6, dark_orange)

    # head, sunk blissfully into the body on the left
    poly([(150, 330), (168, 205), (262, 285)], orange)   # ears
    poly([(330, 278), (420, 192), (432, 322)], orange)
    poly([(176, 305), (186, 240), (238, 288)], pink)
    poly([(352, 282), (402, 232), (406, 302)], pink)
    ellipse(295, 405, 185, 162, orange)
    ellipse(295, 462, 118, 82, cream)               # muzzle patch
    for sx in (245, 295, 345):                      # forehead stripes
        line(sx, 262, sx, 302, 13, dark_orange)
    arc(222, 398, 34, math.pi * 0.12, math.pi * 0.88, 11, INK)  # shut eyes
    arc(368, 398, 34, math.pi * 0.12, math.pi * 0.88, 11, INK)
    ellipse(168, 452, 34, 20, pink)                  # blush
    ellipse(424, 452, 34, 20, pink)
    ellipse(295, 448, 17, 12, (228, 84, 106))         # nose
    arc(272, 462, 24, math.pi * 0.05, math.pi * 0.95, 8, INK)   # smile
    arc(318, 462, 24, math.pi * 0.05, math.pi * 0.95, 8, INK)
    ellipse(295, 492, 15, 20, (240, 110, 130))        # tongue tip out
    for wy, tilt in ((438, -14), (462, 2), (486, 18)):          # whiskers
        line(180, wy, 88, wy + tilt, 6, INK)
        line(412, wy, 500, wy + tilt, 6, INK)
    # sleep bubbles drifting up from the nose
    bubble(205, 205, 17, (130, 165, 220))
    bubble(150, 140, 26, (130, 165, 220))
    bubble(215, 72, 36, (130, 165, 220))

    # the squashed clock face peeking out under the belly
    ellipse(537, 735, 218, 132, red)
    ellipse(537, 735, 182, 102, (255, 252, 240))
    for k in range(12):                             # tick marks, no numerals
        a = k * math.pi / 6
        line(537 + 148 * math.cos(a), 735 + 78 * math.sin(a),
             537 + 166 * math.cos(a), 735 + 90 * math.sin(a), 9, INK)
    line(537, 735, 537, 662, 14, INK)               # hands
    line(537, 735, 612, 762, 14, INK)
    ellipse(537, 735, 13, 13, INK)
    # straining squeezed eyes + wailing mouth, low on the squashed face
    line(452, 772, 486, 789, 11, INK)
    line(452, 806, 486, 789, 11, INK)
    line(622, 772, 588, 789, 11, INK)
    line(622, 806, 588, 789, 11, INK)
    ellipse(537, 820, 28, 15, (120, 20, 30))
    ellipse(537, 827, 16, 7, (240, 110, 130))
    # muffled ring arcs escaping at the sides
    for r in (42, 78):
        arc(318, 735, r, math.pi * 0.72, math.pi * 1.28, 10, red)
        arc(756, 735, r, -math.pi * 0.28, math.pi * 0.28, 10, red)
    sweat(172, 712, 0.95)
    sweat(905, 705, 0.95)
    sweat(118, 600, 0.75)
    sweat(952, 592, 0.75)

    # front paws draped over the clock's top edge, face left clear below
    ellipse(435, 622, 48, 98, orange, rot=0.15)
    ellipse(452, 706, 48, 38, orange)
    for tx in (428, 452, 476):
        line(tx, 686, tx, 712, 6, dark_orange)
    ellipse(652, 618, 45, 90, orange, rot=-0.12)
    ellipse(642, 694, 45, 36, orange)
    for tx in (620, 642, 664):
        line(tx, 676, tx, 700, 6, dark_orange)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            acc = [0, 0, 0]
            for dy in range(SS):
                base = ((y * SS + dy) * SW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    acc[0] += _px[i]
                    acc[1] += _px[i + 1]
                    acc[2] += _px[i + 2]
            n = SS * SS
            raw += bytes((acc[0] // n, acc[1] // n, acc[2] // n))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    out = (os.environ.get("OUTPUT_DIR")
           or os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    os.makedirs(out, exist_ok=True)
    draw()
    write_png(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
