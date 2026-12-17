#!/usr/bin/env python3
"""Night Shift Operator - retro-futuristic mission patch.

Stdlib-only renderer: draws at 2x and box-downsamples for clean edges,
then writes a 1024x1024 PNG to /output/entry.png.
"""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024
CW, CH = W * S, H * S
buf = bytearray(CW * CH * 3)
clip = None                # (cx, cy, r) in output coords, or None

# --- palette: mid-century screen print -------------------------------------
CREAM = (242, 227, 193)
PAPER = (236, 217, 178)
NAVY = (18, 24, 54)
INK = (12, 16, 38)
GOLD = (232, 164, 62)
ORANGE = (240, 111, 45)
CORAL = (217, 72, 54)
TEAL = (38, 166, 154)
MINT = (150, 222, 196)
SKY = (27, 38, 82)


def px(x, y, c):
    """Set one supersampled pixel; x, y in output coordinates (floats ok)."""
    ix, iy = int(x * S), int(y * S)
    if 0 <= ix < CW and 0 <= iy < CH:
        if clip is not None:
            dx, dy = x - clip[0], y - clip[1]
            if dx * dx + dy * dy > clip[2] * clip[2]:
                return
        o = (iy * CW + ix) * 3
        buf[o:o + 3] = bytes(c)


def fill(c):
    global clip
    clip = None
    row = bytes(c) * CW
    for y in range(CH):
        buf[y * CW * 3:(y + 1) * CW * 3] = row


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0 * S), int(y1 * S)):
        for x in range(int(x0 * S), int(x1 * S)):
            px(x / S, y / S, c)


def circle(cx, cy, r, c):
    for y in range(int((cy - r) * S), int((cy + r) * S) + 1):
        yy = y / S
        dy = yy - cy
        if abs(dy) > r:
            continue
        dx = math.sqrt(r * r - dy * dy)
        for x in range(int((cx - dx) * S), int((cx + dx) * S) + 1):
            px(x / S, yy, c)


def ring(cx, cy, r_out, r_in, c):
    for y in range(int((cy - r_out) * S), int((cy + r_out) * S) + 1):
        yy = y / S
        dy = yy - cy
        if abs(dy) > r_out:
            continue
        dxo = math.sqrt(r_out * r_out - dy * dy)
        dxi = math.sqrt(r_in * r_in - dy * dy) if abs(dy) < r_in else 0.0
        for x in range(int((cx - dxo) * S), int((cx - dxi) * S) + 1):
            px(x / S, yy, c)
        for x in range(int((cx + dxi) * S), int((cx + dxo) * S) + 1):
            px(x / S, yy, c)


def polygon(pts, c):
    ys = [p[1] for p in pts]
    for yi in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yi / S
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for xi in range(int(xs[i] * S), int(xs[i + 1] * S) + 1):
                px(xi / S, y, c)


def line(x0, y0, x1, y1, w, c):
    r = w / 2.0
    minx, maxx = min(x0, x1) - r, max(x0, x1) + r
    miny, maxy = min(y0, y1) - r, max(y0, y1) + r
    dx, dy = x1 - x0, y1 - y0
    ll = dx * dx + dy * dy or 1.0
    for yi in range(int(miny * S), int(maxy * S) + 1):
        y = yi / S
        for xi in range(int(minx * S), int(maxx * S) + 1):
            x = xi / S
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / ll))
            ex, ey = x - (x0 + t * dx), y - (y0 + t * dy)
            if ex * ex + ey * ey <= r * r:
                px(x, y, c)


def polyline(pts, w, c):
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], w, c)
    for p in pts:
        circle(p[0], p[1], w / 2.0, c)


def sparkle(cx, cy, r, c):
    polygon([(cx, cy - r), (cx + r * 0.22, cy - r * 0.22), (cx + r, cy),
             (cx + r * 0.22, cy + r * 0.22), (cx, cy + r),
             (cx - r * 0.22, cy + r * 0.22), (cx - r, cy),
             (cx - r * 0.22, cy - r * 0.22)], c)


def rounded_rect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c)


# --- 5x7 bitmap lettering ----------------------------------------------------
FONT = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    '0': ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    '3': ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    ':': ["00000", "00110", "00110", "00000", "00110", "00110", "00000"],
    ' ': ["00000"] * 7,
}


def arc_text(text, cx, cy, radius, a0, a1, height, c, flip=False):
    """Letters along an arc. Angles in degrees, screen coords (y down).
    flip=True for the bottom arc so letters stay upright."""
    n = len(text)
    cell = height / 7.0
    for i, ch in enumerate(text):
        t = 0.5 if n == 1 else i / (n - 1)
        ang = math.radians(a0 + (a1 - a0) * t)
        gx, gy = cx + radius * math.cos(ang), cy + radius * math.sin(ang)
        # local axes: u = reading direction, v = letter-up direction
        if not flip:
            ux, uy = -math.sin(ang), math.cos(ang)
            if a1 < a0:
                ux, uy = -ux, -uy
            vx, vy = math.cos(ang), math.sin(ang)      # up = outward
        else:
            # bottom arc is traversed from a0 down to a1, so the reading
            # direction is the negative tangent; up points to the centre
            ux, uy = math.sin(ang), -math.cos(ang)
            vx, vy = -math.cos(ang), -math.sin(ang)    # up = toward centre
        glyph = FONT[ch]
        reach = 4.2 * cell
        for yi in range(int((gy - reach) * S), int((gy + reach) * S) + 1):
            y = yi / S
            for xi in range(int((gx - reach) * S), int((gx + reach) * S) + 1):
                x = xi / S
                du = (x - gx) * ux + (y - gy) * uy
                dv = (x - gx) * vx + (y - gy) * vy
                col = int((du / cell) + 2.5)
                row = int(3.5 - (dv / cell))
                if 0 <= col < 5 and 0 <= row < 7 and glyph[row][col] == '1':
                    px(x, y, c)


def straight_text(text, cx, cy, height, c):
    cell = height / 7.0
    total = len(text) * 6 * cell - cell
    x0 = cx - total / 2.0
    for i, ch in enumerate(text):
        glyph = FONT[ch]
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == '1':
                    rect(x0 + (i * 6 + col) * cell, cy - height / 2 + row * cell,
                         x0 + (i * 6 + col + 1) * cell,
                         cy - height / 2 + (row + 1) * cell, c)


# --- the patch ---------------------------------------------------------------
def draw():
    global clip
    fill(PAPER)
    # faint halftone corners
    for gy in range(28, 1024, 44):
        for gx in range(28, 1024, 44):
            if math.hypot(gx - 512, gy - 512) > 500:
                circle(gx, gy, 4, (219, 196, 152))

    cx = cy = 512
    circle(cx, cy, 486, GOLD)          # outer merrowed edge
    circle(cx, cy, 472, NAVY)          # lettering band
    ring(cx, cy, 472, 466, CORAL)
    circle(cx, cy, 394, GOLD)
    circle(cx, cy, 386, SKY)           # inner field

    clip = (cx, cy, 386)
    # retro striped moon / sun behind the operator
    circle(512, 468, 252, ORANGE)
    circle(512, 468, 252, ORANGE)
    for i, yy in enumerate(range(560, 716, 30)):
        rect(240, yy, 784, yy + 7 + i * 3, SKY)
    # stars in the sky, clear of the moon
    stars = [(210, 250, 16), (300, 176, 12), (700, 190, 14), (812, 300, 17),
             (180, 430, 11), (844, 470, 12), (252, 640, 12), (788, 640, 11),
             (400, 150, 10), (628, 146, 10)]
    for sx, sy, sr in stars:
        sparkle(sx, sy, sr, CREAM)
    for sx, sy in [(350, 250), (660, 280), (240, 540), (770, 540), (512, 158)]:
        circle(sx, sy, 5, MINT)
    # orbit ring with a small planet
    pts = []
    tilt = math.radians(-18)
    for i in range(121):
        a = i / 120 * 2 * math.pi
        ex, ey = 348 * math.cos(a), 118 * math.sin(a)
        pts.append((512 + ex * math.cos(tilt) - ey * math.sin(tilt),
                    452 + ex * math.sin(tilt) + ey * math.cos(tilt)))
    polyline(pts, 7, TEAL)
    circle(806, 338, 30, TEAL)
    circle(796, 328, 9, MINT)
    ring(806, 338, 46, 40, GOLD)

    # ---- operator silhouette ----
    # torso
    polygon([(408, 640), (616, 640), (668, 806), (356, 806)], INK)
    # arms reaching to the console
    polyline([(420, 668), (330, 748), (318, 796)], 52, INK)
    polyline([(604, 668), (694, 748), (706, 796)], 52, INK)
    # neck + collar
    rect(478, 596, 546, 652, INK)
    polygon([(448, 628), (576, 628), (612, 676), (412, 676)], TEAL)
    # head: dome helmet
    circle(512, 470, 138, INK)
    rect(374, 470, 650, 612, INK)
    rounded_rect(374, 470, 650, 620, 46, INK)
    # ear discs
    circle(366, 520, 34, GOLD)
    circle(658, 520, 34, GOLD)
    circle(366, 520, 15, INK)
    circle(658, 520, 15, INK)
    # antenna with a star
    line(512, 338, 512, 262, 12, INK)
    sparkle(512, 238, 34, GOLD)
    # visor
    rounded_rect(414, 452, 610, 552, 48, CREAM)
    rounded_rect(430, 466, 594, 538, 38, NAVY)
    # sleepy glowing eyes + small mouth line
    circle(478, 502, 15, MINT)
    circle(546, 502, 15, MINT)
    line(492, 528, 532, 528, 7, MINT)
    # cheek vents
    for i in range(3):
        line(428 + i * 4, 566 + i * 13, 466, 566 + i * 13, 6, TEAL)
        line(558, 566 + i * 13, 596 - i * 4, 566 + i * 13, 6, TEAL)
    # chest emblem: crescent moon in a ring
    ring(512, 712, 42, 34, GOLD)
    circle(512, 712, 28, CREAM)
    circle(527, 703, 24, INK)
    # shoulder rivets
    circle(404, 668, 13, GOLD)
    circle(620, 668, 13, GOLD)

    # ---- console (raised so the panel reads inside the inner circle) ----
    polygon([(250, 776), (774, 776), (826, 896), (198, 896)], INK)
    polygon([(274, 792), (750, 792), (786, 880), (238, 880)], NAVY)
    # waveform screen
    rounded_rect(352, 802, 552, 852, 10, TEAL)
    wave = [(366, 827), (398, 827), (414, 809), (432, 845), (448, 827),
            (486, 827), (502, 814), (518, 840), (534, 827), (540, 827)]
    polyline(wave, 6, CREAM)
    # buttons + dial, kept clear of the inner ring
    for i, c in enumerate((ORANGE, GOLD, CORAL)):
        circle(598 + i * 48, 827, 16, c)
    circle(322, 827, 18, GOLD)
    line(322, 827, 333, 814, 7, INK)
    # shift clock readout under the waveform
    straight_text("03:00", 452, 870, 24, MINT)
    # hands resting on the console edge
    circle(318, 772, 30, INK)
    circle(706, 772, 30, INK)
    circle(318, 772, 11, GOLD)
    circle(706, 772, 11, GOLD)
    clip = None

    # stitching dashes just inside the gold edge
    for i in range(72):
        a = i / 72 * 2 * math.pi
        x, y = 512 + 479 * math.cos(a), 512 + 479 * math.sin(a)
        circle(x, y, 3.2, NAVY)

    # lettering in the band
    arc_text("NIGHT SHIFT", 512, 512, 428, -148, -32, 56, CREAM)
    arc_text("OPERATOR", 512, 512, 428, 146, 34, 56, CREAM, flip=True)
    sparkle(84, 512, 22, GOLD)
    sparkle(940, 512, 22, GOLD)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(S):
                base = ((y * S + dy) * CW + x * S) * 3
                for dx in range(S):
                    o = base + dx * 3
                    r += buf[o]
                    g += buf[o + 1]
                    b += buf[o + 2]
            n = S * S
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    draw()
    os.makedirs("/output", exist_ok=True)
    out = "/output/entry.png"
    write_png(out)
    try:
        os.chmod(out, 0o644)
    except OSError:
        pass


if __name__ == "__main__":
    main()
