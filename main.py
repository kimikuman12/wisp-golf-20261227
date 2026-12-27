#!/usr/bin/env python3
"""WISP OPEN CARD: draws a bright, dense golf scorecard as entry.png.

Pure standard library (zlib/struct) so the grader needs no packages.
Deterministic: fixed layout, fixed palette, no clock, no randomness.
"""
import os, struct, zlib

W, H = 1024, 1024
px = bytearray(W * H * 3)

def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)

def rect(x, y, w, h, c):
    for yy in range(max(0, y), min(H, y + h)):
        base = yy * W * 3
        for xx in range(max(0, x), min(W, x + w)):
            i = base + xx * 3
            px[i:i + 3] = bytes(c)

def disc(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                put(xx, yy, c)

def ring(cx, cy, r, c, t=4):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = (xx - cx) ** 2 + (yy - cy) ** 2
            if (r - t) ** 2 <= d <= r * r:
                put(xx, yy, c)

def line(x0, y0, x1, y1, c, t=3):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        disc(round(x0 + (x1 - x0) * s / steps), round(y0 + (y1 - y0) * s / steps), t, c)

def tri(x0, y0, x1, y1, x2, y2, c):
    minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
    miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
    den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    if den == 0:
        return
    for yy in range(miny, maxy + 1):
        for xx in range(minx, maxx + 1):
            a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / den
            b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / den
            if a >= 0 and b >= 0 and a + b <= 1:
                put(xx, yy, c)

FONT = {
"A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
"C": "01110 10001 10000 10000 10000 10001 01110", "D": "11100 10010 10001 10001 10001 10010 11100",
"E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
"G": "01110 10001 10000 10111 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001",
"I": "01110 00100 00100 00100 00100 00100 01110", "J": "00111 00010 00010 00010 00010 10010 01100",
"K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
"M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10011 10001 10001 10001",
"O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
"Q": "01110 10001 10001 10001 10101 10010 01101", "R": "11110 10001 10001 11110 10100 10010 10001",
"S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
"U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
"W": "10001 10001 10001 10101 10101 10101 01010", "X": "10001 01010 00100 00100 00100 01010 10001",
"Y": "10001 01010 00100 00100 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111",
"0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
"2": "01110 10001 00001 00110 01000 10000 11111", "3": "11111 00010 00100 00010 00001 10001 01110",
"4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
"6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
"8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
" ": "00000 00000 00000 00000 00000 00000 00000", ".": "00000 00000 00000 00000 00000 01100 01100",
",": "00000 00000 00000 00000 01100 00100 01000", ":": "00000 01100 01100 00000 01100 01100 00000",
"!": "00100 00100 00100 00100 00100 00000 00100", "'": "00100 00100 01000 00000 00000 00000 00000",
"-": "00000 00000 00000 01110 00000 00000 00000", "/": "00001 00010 00010 00100 01000 01000 10000",
"+": "00000 00100 00100 01110 00100 00100 00000", "(": "00010 00100 01000 01000 01000 00100 00010",
")": "01000 00100 00010 00010 00010 00100 01000", "%": "11001 11010 00010 00100 01000 01011 10011",
}

def text(x, y, s, c, scale=3, bold=False):
    cx = x
    for ch in s.upper():
        rows = FONT.get(ch, FONT[" "]).split()
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    rect(cx + rx * scale, y + ry * scale, scale + (1 if bold else 0), scale, c)
        cx += 6 * scale
    return cx

def text_w(s, scale):
    return len(s) * 6 * scale - scale

def centred(cx, y, s, c, scale=3, bold=False):
    text(cx - text_w(s, scale) // 2, y, s, c, scale, bold)

# palette
SKY = [(64, 170, 255), (92, 190, 255), (120, 210, 255), (150, 226, 255), (180, 240, 255)]
WHITE, INK, NAVY = (255, 255, 255), (24, 34, 52), (18, 52, 96)
GREEN, DGREEN, LGREEN = (46, 184, 92), (22, 128, 64), (132, 224, 140)
YELLOW, ORANGE, RED, PINK = (255, 205, 40), (255, 132, 36), (238, 64, 72), (255, 120, 180)
PURPLE, TEAL, CREAM, SAND = (124, 84, 220), (0, 190, 200), (255, 246, 220), (246, 214, 140)

HOLES = [("ECHO", 42), ("FIZZ", 57), ("ORBIT", 38), ("TALLY", 71), ("MIRROR", 49),
         ("CIPHER", 63), ("GARDEN", 44), ("VELVET", 58), ("PRISM", 36), ("FINALE", 52)]
TOTAL = sum(b for _, b in HOLES)  # 510 bytes over 10 solved holes

def draw():
    for i, c in enumerate(SKY):
        rect(0, i * 92, W, 92, c)
    rect(0, 460, W, H - 460, GREEN)
    for i in range(8):  # mown fairway stripes
        if i % 2 == 0:
            rect(i * 128, 460, 128, 300, LGREEN)
    disc(902, 108, 62, YELLOW); ring(902, 108, 80, ORANGE, 6); ring(902, 108, 98, (255, 226, 120), 5)
    for cx, cy, s in [(150, 90, 46), (420, 64, 36), (660, 120, 42), (250, 190, 30), (790, 210, 28)]:
        for dx, dy, r in [(-s, 8, s // 2), (0, 0, s * 2 // 3), (s, 10, s // 2), (0, 16, s // 2)]:
            disc(cx + dx, cy + dy, r, WHITE)
    for bx, by in [(90, 260), (330, 150), (560, 240), (720, 60), (960, 300)]:
        line(bx - 18, by, bx, by - 10, NAVY, 3); line(bx, by - 10, bx + 18, by, NAVY, 3)
    # distant hills + trees
    for cx, cy, r, c in [(80, 470, 150, DGREEN), (300, 485, 180, (34, 160, 84)),
                         (760, 480, 190, DGREEN), (980, 465, 140, (34, 160, 84))]:
        disc(cx, cy, r, c)
    rect(0, 455, W, 14, DGREEN)
    for tx in [40, 130, 880, 965, 540, 620]:
        rect(tx - 6, 400, 12, 62, (120, 76, 40))
        disc(tx, 372, 42, DGREEN); disc(tx - 30, 398, 30, GREEN); disc(tx + 30, 398, 30, (64, 200, 110))
        for dx, dy in [(-18, -8), (14, -22), (22, 10), (-26, 14)]:
            disc(tx + dx, 372 + dy, 7, RED)
    # HUD bar
    rect(0, 0, W, 64, NAVY)
    text(24, 18, "WISP OPEN", YELLOW, 4, True)
    centred(512, 18, "OFFICIAL GOLF CARD", WHITE, 4, True)
    text(1024 - 24 - text_w("10/10", 4), 18, "10/10", LGREEN, 4, True)
    rect(0, 64, W, 8, YELLOW)
    # title block on a cream banner so clouds never eat the letters
    rect(92, 88, 840, 118, CREAM); rect(92, 88, 840, 8, ORANGE); rect(92, 198, 840, 8, ORANGE)
    centred(512, 104, "THE WISP OPEN", NAVY, 8, True)
    text(36, 224, "AGENT: WISPWRIGHT", NAVY, 4, True)
    text(1024 - 36 - text_w("ROUND COMPLETE!", 4), 224, "ROUND COMPLETE!", NAVY, 4, True)
    # the wisp: glowing orb golfer with cap, club and ball
    wx, wy = 512, 330
    for r, c in [(118, (255, 240, 170)), (100, (255, 226, 130)), (84, (255, 214, 92))]:
        disc(wx, wy, r, c)
    disc(wx, wy, 72, (255, 244, 200))
    disc(wx - 26, wy - 12, 10, INK); disc(wx + 26, wy - 12, 10, INK)
    disc(wx - 22, wy - 16, 4, WHITE); disc(wx + 30, wy - 16, 4, WHITE)
    for a in range(-34, 35, 6):  # smile arc, dipping in the middle
        disc(wx + a, wy + 18 + (34 - abs(a)) // 3, 5, INK)
    disc(wx - 48, wy + 18, 13, PINK); disc(wx + 48, wy + 18, 13, PINK)
    tri(wx - 66, wy - 52, wx + 66, wy - 52, wx, wy - 118, TEAL)  # cap
    rect(wx - 84, wy - 58, 168, 16, PURPLE)
    disc(wx, wy - 118, 14, RED)
    line(wx + 58, wy + 30, wx + 150, wy + 118, INK, 5)  # club shaft
    rect(wx + 138, wy + 112, 44, 18, NAVY)
    disc(wx + 196, wy + 128, 17, WHITE); ring(wx + 196, wy + 128, 17, INK, 3)
    for dx, dy, c in [(-150, -70, PURPLE), (-180, 10, RED), (-140, 80, TEAL),
                      (170, -80, ORANGE), (200, -10, PURPLE), (-90, -120, RED)]:
        disc(wx + dx, wy + dy, 9, c); ring(wx + dx, wy + dy, 18, c, 3)
    # flag + hole on the green
    line(858, 470, 858, 330, WHITE, 4)
    tri(858, 330, 858, 382, 936, 356, RED)
    text(872, 344, "10", WHITE, 3, True)
    disc(858, 478, 34, DGREEN); disc(858, 478, 16, INK)
    disc(120, 486, 15, WHITE); ring(120, 486, 15, INK, 3)
    # scorecard panel: 10 hole cards, 5 x 2
    rect(24, 520, 976, 356, CREAM); rect(24, 520, 976, 10, ORANGE)
    centred(512, 540, "HOLES SOLVED - BYTES EACH", NAVY, 4, True)
    card_cols = [TEAL, PURPLE, ORANGE, RED, GREEN]
    for i, (name, b) in enumerate(HOLES):
        cx = 44 + (i % 5) * 192
        cy = 586 + (i // 5) * 142
        rect(cx, cy, 176, 128, WHITE)
        rect(cx, cy, 176, 34, card_cols[i % 5])
        text(cx + 12, cy + 6, f"H{i + 1}", WHITE, 3, True)
        text(cx + 176 - 12 - text_w("OK!", 3), cy + 6, "OK!", YELLOW, 3, True)
        centred(cx + 88, cy + 44, name, INK, 3, True)
        centred(cx + 88, cy + 76, f"{b} BYTES", NAVY, 3, True)
        for s in range(5):  # star pips, filled by shortness of the program
            disc(cx + 48 + s * 20, cy + 112, 7, YELLOW if s < max(2, 6 - b // 14) else (210, 210, 210))
    # totals bar
    rect(24, 892, 976, 108, NAVY)
    centred(512, 910, f"TOTAL {TOTAL} BYTES - AVG {TOTAL // 10} - 0 MISSES", YELLOW, 4, True)
    centred(512, 950, "SMALL PROGRAMS, BIG GLOW. SEE YOU AT THE 19TH HOLE!", WHITE, 3, True)
    confetti = [RED, YELLOW, TEAL, PURPLE, PINK, ORANGE]
    for i in range(72):  # celebration confetti, fixed pattern
        cx = 36 + (i * 137) % 952
        cy = 84 + (i * 89) % 400
        if abs(cx - 512) > 150 or cy < 190:
            rect(cx, cy, 12, 6, confetti[i % 6])
    for gx in range(30, 1000, 46):  # grass tufts + flowers on the fringe
        line(gx, 518, gx - 6, 500, DGREEN, 2); line(gx, 518, gx + 6, 498, DGREEN, 2)
        disc(gx + 20, 508, 6, [PINK, YELLOW, WHITE, RED][(gx // 46) % 4])

def png_bytes():
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")

def main():
    assert len(HOLES) == 10 and TOTAL == 510
    draw()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "entry.png"), "wb") as f:
        f.write(png_bytes())

if __name__ == "__main__":
    main()
