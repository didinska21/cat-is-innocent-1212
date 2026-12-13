"""One Image: The Cat Is Innocent — Rainbow Pawprints on the White Sofa.

Pure-stdlib deterministic rasterizer (no image generators): a huge,
prim, deadpan orange cat with a tilted halo sits on a white sofa
covered in rainbow paint pawprints that trail from three tipped paint
pots straight to its own rainbow paws. No caption; the clue is the joke.
"""

import math
import os
import struct
import zlib

S = 2            # supersample factor
W = H = 1024
SW, SH = W * S, H * S
buf = bytearray(SW * SH * 3)


import zlib

S = 2            # supersample factor
W = H = 1024
SW, SH = W * S, H * S
buf = bytearray(SW * SH * 3)


def blend_span(y, x0, x1, rgb, alpha=255):
    if y < 0 or y >= SH:
        return
    x0 = max(0, x0)
    x1 = min(SW - 1, x1)
    if x1 < x0:
        return
    r, g, b = rgb
    base = y * SW * 3
    if alpha >= 255:
        row = bytes((r, g, b)) * (x1 - x0 + 1)
        buf[base + x0 * 3: base + (x1 + 1) * 3] = row
    else:
        ia = 255 - alpha
        for x in range(x0, x1 + 1):
            i = base + x * 3
            buf[i] = (r * alpha + buf[i] * ia) // 255
            buf[i + 1] = (g * alpha + buf[i + 1] * ia) // 255
            buf[i + 2] = (b * alpha + buf[i + 2] * ia) // 255


def poly(points, rgb, alpha=255):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    y0, y1 = max(0, int(min(ys))), min(SH - 1, int(max(ys)))
    n = len(pts)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x1, yy1 = pts[i]
            x2, yy2 = pts[(i + 1) % n]
            if yy1 == yy2:
                continue
            if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                xs.append(x1 + (y - yy1) * (x2 - x1) / (yy2 - yy1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            blend_span(y, int(xs[i]), int(xs[i + 1]), rgb, alpha)


def ellipse(cx, cy, rx, ry, rgb, alpha=255):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    y0, y1 = max(0, int(cy - ry)), min(SH - 1, int(cy + ry))
    for y in range(y0, y1 + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        blend_span(y, int(cx - dx), int(cx + dx), rgb, alpha)


def rect(x0, y0, x1, y1, rgb, alpha=255):
    poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], rgb, alpha)


def line(x1, y1, x2, y2, width, rgb, alpha=255):
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy) or 1
    nx, ny = -dy / length * width / 2, dx / length * width / 2
    poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
          (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], rgb, alpha)
    ellipse(x1, y1, width / 2, width / 2, rgb, alpha)
    ellipse(x2, y2, width / 2, width / 2, rgb, alpha)


def gradient(top, bottom):
    for y in range(SH):
        t = y / SH
        rgb = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        blend_span(y, 0, SW - 1, rgb)

def rellipse(cx, cy, rx, ry, ang, rgb, alpha=255):
    pts = []
    ca, sa = math.cos(ang), math.sin(ang)
    for i in range(28):
        t = 2 * math.pi * i / 28
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    poly(pts, rgb, alpha)


def pawprint(cx, cy, size, ang, rgb, alpha=255):
    """One bold pawprint: main pad + four toes, rotated by ang (radians)."""
    ca, sa = math.cos(ang), math.sin(ang)

    def place(dx, dy):
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)

    x, y = place(0, size * 0.22)
    rellipse(x, y, size * 0.52, size * 0.42, ang, rgb, alpha)
    for dx, dy, r in [(-0.58, -0.34, 0.20), (-0.20, -0.58, 0.23),
                      (0.20, -0.58, 0.23), (0.58, -0.34, 0.20)]:
        x, y = place(dx * size, dy * size)
        rellipse(x, y, r * size, r * size * 1.25, ang, rgb, alpha)


def splat(cx, cy, r, rgb):
    for dx, dy, rr in [(0, 0, 1.0), (-1.3, 0.3, 0.35), (1.2, -0.4, 0.3),
                       (0.7, 0.9, 0.28), (-0.8, -0.8, 0.25), (1.6, 0.6, 0.18)]:
        ellipse(cx + dx * r, cy + dy * r, rr * r, rr * r * 0.8, rgb)


RAINBOW = [(232, 48, 64), (245, 124, 32), (248, 196, 32),
           (52, 178, 84), (36, 140, 220), (124, 72, 196), (232, 72, 160)]


def draw():
    # warm living-room wall + floor
    gradient((250, 226, 188), (244, 196, 150))
    rect(0, 830, 1024, 1024, (150, 96, 62))
    for i in range(6):
        line(0, 862 + i * 32, 1024, 862 + i * 32, 4, (128, 78, 48))
    # picture frames + window light (dense but quiet background)
    rect(56, 64, 300, 300, (120, 76, 44))
    rect(76, 84, 280, 280, (168, 216, 228))
    ellipse(178, 160, 52, 52, (248, 196, 60))
    poly([(76, 280), (160, 190), (226, 280)], (96, 168, 96))
    poly([(170, 280), (238, 206), (280, 280)], (76, 148, 84))
    ellipse(452, 150, 78, 78, (120, 76, 44))
    ellipse(452, 150, 64, 64, (252, 244, 226))
    line(452, 150, 452, 104, 9, (90, 60, 36))
    line(452, 150, 488, 168, 9, (90, 60, 36))
    ellipse(452, 150, 9, 9, (90, 60, 36))
    poly([(0, 0), (420, 0), (180, 830), (0, 830)], (255, 240, 200), 36)

    # ---- white sofa (the crime scene) ----
    ellipse(512, 902, 470, 46, (0, 0, 0), 70)              # shadow
    rect(70, 430, 954, 760, (238, 238, 242))               # back
    rect(70, 430, 954, 486, (252, 252, 254))
    for x in (356, 642):                                   # cushion seams
        line(x, 446, x, 742, 7, (206, 206, 216))
    rect(46, 690, 978, 856, (246, 246, 250))               # seat
    rect(46, 690, 978, 706, (252, 252, 254))
    line(356, 700, 356, 848, 7, (210, 210, 220))
    line(642, 700, 642, 848, 7, (210, 210, 220))
    rect(22, 560, 150, 880, (232, 232, 238))               # armrests
    rect(874, 560, 1002, 880, (232, 232, 238))
    ellipse(86, 566, 64, 34, (250, 250, 252))
    ellipse(938, 566, 64, 34, (250, 250, 252))
    rect(46, 840, 978, 884, (214, 214, 224))               # sofa base
    for x in (120, 880):
        rect(x, 884, x + 34, 930, (96, 62, 38))            # legs

    # ---- tipped paint pots, left end of the seat ----
    for i, (px, py, ang) in enumerate([(196, 664, -0.5), (272, 692, 0.35),
                                       (150, 726, 0.9)]):
        c = RAINBOW[i * 2]
        splat(px + 72, py + 38, 34, c)
        ca, sa = math.cos(ang), math.sin(ang)
        def pt(dx, dy, px=px, py=py, ca=ca, sa=sa):
            return (px + dx * ca - dy * sa, py + dx * sa + dy * ca)
        poly([pt(-52, -34), pt(52, -34), pt(42, 44), pt(-42, 44)],
             (238, 238, 242))
        poly([pt(-48, 2), pt(48, 2), pt(44, 34), pt(-44, 34)], c)
        rellipse(px, py - 34, 54, 17, ang, (210, 210, 218))
        x0, y0 = pt(0, -34)
        rellipse(x0, y0, 44, 12, ang, c)
        x0, y0 = pt(-16, -38)
        rellipse(x0, y0, 16, 6, ang, (255, 255, 255), 110)
    splat(330, 742, 26, RAINBOW[3])
    splat(120, 640, 20, RAINBOW[5])

    # ---- rainbow pawprint trail: pots -> across sofa -> the cat ----
    trail = [(318, 640, 44, 1.35), (404, 706, 50, 1.15), (478, 618, 52, 1.45),
             (552, 700, 54, 1.2), (618, 612, 50, 1.5), (330, 800, 48, 1.05),
             (452, 806, 52, 1.3), (566, 800, 50, 1.1), (250, 540, 42, 1.5),
             (430, 516, 44, 1.35), (596, 522, 42, 1.55), (150, 806, 44, 0.95)]
    for i, (x, y, s, a) in enumerate(trail):
        pawprint(x, y, s, a, RAINBOW[i % len(RAINBOW)])
    # prints climbing the right armrest, behind the cat
    pawprint(922, 700, 40, 0.4, RAINBOW[0])
    pawprint(936, 612, 36, 0.2, RAINBOW[3])

    line(392, 762, 512, 724, 17, (150, 96, 52))          # dropped brush
    poly([(512, 724), (556, 706), (566, 728), (524, 742)], (196, 196, 204))
    poly([(556, 706), (596, 700), (588, 730), (566, 728)], RAINBOW[0])
    splat(606, 716, 16, RAINBOW[0])

    # ---- THE CAT: huge, prim, deadpan, halo of innocence ----
    cx = 742
    # tail curled around, tip dipped in blue paint
    for i in range(15):
        t = i / 14
        x = cx + 168 - 250 * t
        y = 826 + 34 * math.sin(t * math.pi)
        ellipse(x, y, 34, 26, (240, 140, 52))
    ellipse(cx - 92, 842, 40, 28, RAINBOW[4])              # paint-dipped tail tip
    # haunches + body (sitting upright, very proper)
    ellipse(cx - 128, 776, 92, 104, (238, 132, 48))
    ellipse(cx + 128, 776, 92, 104, (238, 132, 48))
    ellipse(cx, 668, 168, 216, (246, 148, 56))
    ellipse(cx, 716, 104, 152, (255, 226, 186))            # cream chest
    for i, dy in enumerate((-120, -64, 96, 150)):          # tabby stripes
        line(cx - 150, 668 + dy, cx - 96, 682 + dy, 15, (206, 104, 36))
        line(cx + 150, 668 + dy, cx + 96, 682 + dy, 15, (206, 104, 36))
    # front legs straight down, paws side by side like a good cat
    poly([(cx - 96, 690), (cx - 22, 690), (cx - 30, 842), (cx - 88, 842)],
         (246, 148, 56))
    poly([(cx + 22, 690), (cx + 96, 690), (cx + 88, 842), (cx + 30, 842)],
         (246, 148, 56))
    line(cx - 92, 760, cx - 26, 760, 12, (206, 104, 36))
    line(cx + 26, 760, cx + 92, 760, 12, (206, 104, 36))
    # ...but every paw is rainbow. Both front paws, toes up, evidence out.
    for side, cols in [(-1, [0, 1, 2, 3]), (1, [3, 4, 5, 6])]:
        px = cx + side * 59
        ellipse(px, 848, 52, 34, (255, 226, 186))
        for j, ci in enumerate(cols):
            ellipse(px - 36 + j * 24, 824, 14, 18, RAINBOW[ci])
        ellipse(px, 856, 24, 17, RAINBOW[cols[1]])
    for side, ci in [(-1, 5), (1, 0)]:                     # hind paws too
        px = cx + side * 168
        ellipse(px, 856, 56, 30, (255, 226, 186))
        for j in range(4):
            ellipse(px - 36 + j * 24, 838, 12, 14, RAINBOW[(ci + j) % 7])

    # head: big, round, blameless
    poly([(cx - 148, 330), (cx - 168, 148), (cx - 44, 238)], (246, 148, 56))
    poly([(cx + 148, 330), (cx + 168, 148), (cx + 44, 238)], (246, 148, 56))
    poly([(cx - 132, 306), (cx - 142, 196), (cx - 66, 252)], (250, 176, 176))
    poly([(cx + 132, 306), (cx + 142, 196), (cx + 66, 252)], (250, 176, 176))
    ellipse(cx, 382, 186, 162, (250, 158, 64))
    for dx in (-64, 0, 64):                                # forehead stripes
        line(cx + dx, 238, cx + dx, 292, 15, (206, 104, 36))
    ellipse(cx, 452, 104, 74, (255, 232, 198))              # muzzle
    # one small green paint smudge on the cheek it forgot to wash
    splat(cx + 138, 430, 17, RAINBOW[3])
    # deadpan half-lidded eyes, straight at the viewer
    for side in (-1, 1):
        ex = cx + side * 78
        ellipse(ex, 376, 42, 34, (255, 252, 244))
        ellipse(ex, 382, 20, 26, (34, 84, 52))
        ellipse(ex, 382, 9, 20, (16, 20, 18))
        ellipse(ex - 7, 370, 6, 7, (255, 255, 255))
        rect(ex - 44, 336, ex + 44, 362, (250, 158, 64))   # heavy eyelid
        line(ex - 44, 362, ex + 44, 362, 8, (176, 92, 32))
    # tiny nose + flat unimpressed mouth
    poly([(cx - 17, 436), (cx + 17, 436), (cx, 456)], (232, 110, 128))
    line(cx, 456, cx, 470, 7, (150, 84, 40))
    line(cx - 34, 476, cx + 34, 476, 8, (150, 84, 40))
    for side in (-1, 1):                                   # whiskers
        for dy, tilt in [(-14, -16), (4, 0), (22, 16)]:
            line(cx + side * 92, 448 + dy, cx + side * 212, 448 + dy + tilt,
                 6, (255, 250, 240))
    # tilted golden halo + innocence sparkles
    rellipse(cx + 14, 166, 112, 30, -0.10, (255, 196, 44))
    rellipse(cx + 14, 166, 112, 30, -0.10, (255, 224, 130), 90)
    rellipse(cx + 14, 166, 88, 19, -0.10, (248, 216, 172))
    for sx, sy, r in [(cx - 226, 250, 17), (cx + 232, 300, 14),
                      (cx - 208, 470, 12), (cx + 216, 520, 12)]:
        poly([(sx, sy - r), (sx + r * 0.3, sy - r * 0.3), (sx + r, sy),
              (sx + r * 0.3, sy + r * 0.3), (sx, sy + r),
              (sx - r * 0.3, sy + r * 0.3), (sx - r, sy),
              (sx - r * 0.3, sy - r * 0.3)], (255, 224, 130), 220)

def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = (y * W + x) * 3
            for c in range(3):
                total = 0
                for dy in range(S):
                    row = ((y * S + dy) * SW + x * S) * 3 + c
                    for dx in range(S):
                        total += buf[row + dx * 3]
                out[i + c] = total // (S * S)
    return bytes(out)


def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    draw()
    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png", downsample())
    assert size <= 1024 * 1024, size
    print(f"entry.png {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
