#!/usr/bin/env python3
"""news-image-20261129 v5: evening rebuild.

Draws a dense 1024x1024 newspaper front page summing up Sunday
29 November 2026: Spain election results (concluded count), Davis Cup
final, Qatar GP, chess Game 5, Aus PGA, Dubai 7s, Pakistan/Saudi
troop move, Swiss referendum, Israel unity talks collapse, quakes,
Advent, US Thanksgiving travel weather.

Python 3.13 stdlib only. No network, no external assets, no fonts.
Own 5x7 bitmap font, own shape drawing, own PNG writer.
Deterministic: two runs write byte-identical output.
"""

import binascii
import hashlib
import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 227)
INK = (20, 20, 20)
WHITE = (255, 255, 255)
NAVY = (20, 38, 77)
RED = (176, 42, 30)
BLUE = (29, 78, 137)
GOLD = (200, 160, 40)
TEAL = (14, 107, 92)
GREEN = (46, 110, 58)
GREY = (120, 116, 104)
LIGHT = (216, 210, 192)
OCEAN = (221, 232, 240)
LAND = (199, 205, 187)
BALL = (200, 217, 46)
RUST = (150, 90, 40)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 cells, '#' = on.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "11111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '=': ("00000", "00000", "01110", "00000", "01110", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '<': ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    '>': ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
}


def char_advance(scale):
    return 5 * scale + scale


def text_width(s, scale):
    if not s:
        return 0
    return len(s) * char_advance(scale) - scale


# ---------------------------------------------------------------- sheet
class Sheet:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def get(self, x, y):
        i = (y * self.w + x) * 3
        return (self.px[i], self.px[i + 1], self.px[i + 2])

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def hline(self, x0, x1, y, c, t=1):
        self.fill_rect(min(x0, x1), y, abs(x1 - x0) + 1, t, c)

    def vline(self, x, y0, y1, c, t=1):
        self.fill_rect(x, min(y0, y1), t, abs(y1 - y0) + 1, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.fill_rect(x, y, t, t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            if fill:
                self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, c)
            else:
                self.set(cx - dx, yy, c)
                self.set(cx + dx, yy, c)
        if not fill:
            for xx in range(cx - r, cx + r + 1):
                dx = xx - cx
                dy = int(math.sqrt(max(0, r * r - dx * dx)))
                self.set(xx, cy - dy, c)
                self.set(xx, cy + dy, c)

    def ellipse(self, cx, cy, a, b, c):
        for yy in range(cy - b, cy + b + 1):
            dy = yy - cy
            v = 1.0 - (dy * dy) / float(b * b)
            dx = int(a * math.sqrt(max(0.0, v)))
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, c)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == '1':
                        self.fill_rect(cx + col * scale, y + r * scale,
                                       scale, scale, c)
            cx += char_advance(scale)
        return cx

    def center(self, cx, y, s, scale, c):
        return self.text(cx - text_width(s, scale) // 2, y, s, scale, c)


# ---------------------------------------------------------------- art
def draw_tennis_ball(sh, cx, cy, r=20):
    sh.disc(cx, cy, r, BALL)
    sh.disc(cx, cy, r, INK, fill=False)
    for a in range(-50, 51, 4):
        t = math.radians(a)
        x = cx + int(r * 0.55 * math.cos(t))
        y = cy + int(r * math.sin(t))
        sh.set(x, y, INK)
        sh.set(x + 1, y, INK)
    for a in range(130, 231, 4):
        t = math.radians(a)
        x = cx + int(r * 0.55 * math.cos(t))
        y = cy + int(r * math.sin(t))
        sh.set(x, y, INK)
        sh.set(x - 1, y, INK)


def draw_car(sh, cx, cy):
    sh.fill_rect(cx - 34, cy - 8, 68, 12, RED)
    sh.fill_rect(cx - 18, cy - 20, 30, 13, RED)
    sh.fill_rect(cx - 14, cy - 17, 12, 9, WHITE)
    sh.fill_rect(cx + 2, cy - 17, 10, 9, WHITE)
    sh.fill_rect(cx - 38, cy + 4, 76, 3, INK)
    sh.disc(cx - 20, cy + 8, 8, INK)
    sh.disc(cx - 20, cy + 8, 3, WHITE)
    sh.disc(cx + 22, cy + 8, 8, INK)
    sh.disc(cx + 22, cy + 8, 3, WHITE)
    sh.fill_rect(cx - 34, cy - 8, 68, 2, WHITE)


def draw_chessboard(sh, cx, cy):
    s = 11
    x0, y0 = cx - 2 * s, cy - 2 * s
    sh.rect(x0 - 2, y0 - 2, 4 * s + 4, 4 * s + 4, INK, 2)
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                sh.fill_rect(x0 + c * s, y0 + r * s, s, s, INK)
    sh.disc(cx + s // 2, y0 + s + 3, 4, WHITE)
    sh.fill_rect(cx + s // 2 - 4, y0 + s + 6, 8, 4, WHITE)


def draw_golf(sh, cx, cy):
    sh.hline(cx - 34, cx + 34, cy + 18, GREEN, 2)
    sh.vline(cx - 6, cy - 22, cy + 18, INK, 2)
    sh.poly([(cx - 6, cy - 22), (cx + 16, cy - 15), (cx - 6, cy - 8)], RED)
    sh.disc(cx + 16, cy + 12, 5, WHITE)
    sh.disc(cx + 16, cy + 12, 5, INK, fill=False)


def draw_rugby(sh, cx, cy):
    sh.ellipse(cx, cy, 34, 16, INK)
    sh.ellipse(cx, cy - 1, 32, 14, RUST)
    sh.line(cx - 24, cy - 8, cx + 24, cy + 8, WHITE, 2)
    sh.line(cx - 8, cy - 12, cx - 4, cy + 10, WHITE, 1)
    sh.line(cx + 8, cy - 10, cx + 12, cy + 12, WHITE, 1)


def draw_shield(sh, cx, cy):
    pts = [(cx - 20, cy - 22), (cx + 20, cy - 22), (cx + 20, cy + 2),
           (cx, cy + 24), (cx - 20, cy + 2)]
    sh.poly(pts, NAVY)
    sh.line(cx - 20, cy - 22, cx + 20, cy - 22, INK, 2)
    sh.line(cx + 20, cy - 22, cx + 20, cy + 2, INK, 2)
    sh.line(cx + 20, cy + 2, cx, cy + 24, INK, 2)
    sh.line(cx, cy + 24, cx - 20, cy + 2, INK, 2)
    sh.line(cx - 20, cy + 2, cx - 20, cy - 22, INK, 2)
    sh.line(cx, cy - 10, cx, cy + 4, GOLD, 2)
    sh.line(cx - 8, cy - 2, cx + 8, cy - 2, GOLD, 2)


# ---------------------------------------------------------------- layout
MX = 16          # side margin
CW = 992         # content width


def panel(sh, x, y, w, h, title, color, lines, art):
    sh.fill_rect(x, y, w, h, WHITE)
    sh.rect(x, y, w, h, INK, 2)
    sh.fill_rect(x + 2, y + 2, w - 4, 24, color)
    sh.text(x + 10, y + 8, title, 2, WHITE)
    ly = y + 34
    for ln in lines:
        sh.text(x + 10, ly, ln, 1, INK)
        ly += 11
    art(sh, x + w // 2, y + h - 32)


def build():
    sh = Sheet(W, H, PAPER)

    # ---- masthead (date at scale 4: 28px glyphs, legible at 300-512px)
    sh.fill_rect(MX, 12, CW, 70, NAVY)
    sh.fill_rect(MX, 82, CW, 4, GOLD)
    sh.text(MX + 14, 26, "VOL. 1 - NO. 333", 1, WHITE)
    sh.text(MX + CW - 14 - text_width("PRICE: FREE", 1), 26, "PRICE: FREE", 1, WHITE)
    sh.center(MX + CW // 2, 16, "THE WORLD TODAY", 4, WHITE)
    sh.center(MX + CW // 2, 50, "SUNDAY 29 NOVEMBER 2026", 4, GOLD)

    # ---- hero: Spain election results
    hx, hy, hw, hh = MX, 86, CW, 176
    sh.fill_rect(hx, hy, hw, hh, WHITE)
    sh.rect(hx, hy, hw, hh, INK, 2)
    sh.fill_rect(hx, hy, hw, 5, RED)
    sh.text(hx + 12, hy + 14, "SPAIN DECIDES - GENERAL ELECTION", 2, RED)
    sh.text(hx + 12, hy + 40, "PP WINS MOST SEATS", 3, INK)
    sh.text(hx + 12, hy + 70, "FEIJOO SET TO BE PM", 3, INK)
    sh.text(hx + 12, hy + 104, "PP 133   PSOE 115   VOX 48", 2, NAVY)
    sh.text(hx + 12, hy + 124, "PP + VOX 181 - ABOVE 176", 2, NAVY)
    sh.text(hx + 12, hy + 148, "PROVISIONAL COUNT, 26% COUNTED. SANCHEZ ERA ENDS AFTER 8 YEARS.", 1, INK)
    sh.text(hx + 12, hy + 159, "VOX INTO NATIONAL GOVERNMENT, FIRST TIME SINCE FRANCO.", 1, INK)
    # seat bar chart, right side
    bx0, by0 = hx + 716, hy + 22
    sh.text(bx0, by0, "SEATS IN CONGRESS (350)", 1, INK)
    rows = [("PP", 133, RED), ("PSOE", 115, BLUE), ("VOX", 48, TEAL)]
    ry = by0 + 20
    for name, seats, col in rows:
        sh.text(bx0, ry + 2, name, 1, INK)
        bar_x = bx0 + 48
        bar_w = int(seats * 0.85)
        sh.fill_rect(bar_x, ry, bar_w, 12, col)
        sh.text(bar_x + bar_w + 6, ry + 2, str(seats), 1, INK)
        ry += 26
    maj_x = bx0 + 48 + int(176 * 0.85)
    for yy in range(by0 + 16, by0 + 16 + 3 * 26 - 8, 6):
        sh.fill_rect(maj_x, yy, 2, 4, INK)
    sh.text(maj_x - 12, by0 + 16 + 3 * 26 - 2, "176 = MAJORITY", 1, INK)
    sh.text(bx0, by0 + 16 + 3 * 26 + 12, "TURNOUT 69.9% OF 38.6M VOTERS.", 1, INK)

    # ---- panels, two rows of three
    pw, ph, gap = 320, 164, 8
    py1, py2 = 270, 442
    pxs = [MX, MX + pw + gap, MX + 2 * (pw + gap)]
    panels = [
        (pxs[0], py1, "DAVIS CUP", RED,
         ["SPAIN BEAT ITALY 2-1 IN BOLOGNA",
          "MUSETTI D. JODAR 6-7(4) 6-2 6-1",
          "ALCARAZ D. COBOLLI 6-2 7-6(4)",
          "GRANOLLERS/MARTINEZ TAKE THE",
          "DECIDING DOUBLES; 7TH TITLE,",
          "FIRST SINCE 2019"],
         draw_tennis_ball),
        (pxs[1], py1, "QATAR GP", NAVY,
         ["ANTONELLI WINS IN QATAR, HIS",
          "10TH WIN OF THE SEASON",
          "RUSSELL 2ND +31.476S AFTER",
          "DEBRIS DAMAGE IN HIS PIT STOP",
          "PIASTRI 3RD, VERSTAPPEN 4TH;",
          "FERRARI 2ND IN CONSTRUCTORS"],
         draw_car),
        (pxs[2], py1, "CHESS - GAME 5", INK,
         ["SINDAROV BEATS GUKESH 1-0 IN",
          "GAME 5 IN GENEVA, 47 MOVES",
          "GUKESH BLUNDER 31...Qd2 UNDER",
          "TIME PRESSURE; SINDAROV LEADS",
          "THE 14-GAME MATCH 3-2",
          "FIRST DECISIVE GAME AFTER 4 DRAWS"],
         draw_chessboard),
        (pxs[0], py2, "AUS PGA", GREEN,
         ["VON DELLINGSHAUSEN WINS AT -16",
          "FINAL ROUND 72 AFTER A",
          "LIGHTNING DELAY IN SYDNEY",
          "2 SHOTS CLEAR OF HOJGAARD,",
          "BARRON AND APHIBARNRAT (-14)",
          "EARNS A US PGA INVITE"],
         draw_golf),
        (pxs[1], py2, "DUBAI 7S", TEAL,
         ["FIJI BEAT ARGENTINA 21-14 IN",
          "THE MEN'S FINAL; NZ BEAT",
          "JAPAN 27-0 IN THE WOMEN'S",
          "JAPAN'S FIRST FINAL AFTER",
          "STUNNING CHAMPIONS AUSTRALIA",
          "24-14 IN THE SEMI"],
         draw_rugby),
        (pxs[2], py2, "PAKISTAN - SAUDI", RED,
         ["PAKISTAN TO SEND TROOPS TO",
          "SAUDI ARABIA AS HOUTHI",
          "ATTACKS INTENSIFY",
          "FIRST DEPLOYMENT UNDER THE",
          "AUGUST JOINT DEFENCE PACT;",
          "NO NUMBERS DISCLOSED"],
         draw_shield),
    ]
    for (x, y, title, color, lines, art) in panels:
        panel(sh, x, y, pw, ph, title, color, lines, art)

    # ---- hard-news band: Swiss vote + Israel talks
    by, bh = 614, 64
    bw = (CW - 16) // 2
    for bx, title, color, lines in [
        (MX, "SWISS VOTE: ARMS EXPORTS EASED", BLUE,
         ["BACKED 54.3% TO 36 PARTNER STATES; UKRAINE STILL BARRED.",
          "FIREWORKS CURBED BY ABOUT 60%; VAT RISE FOR PENSIONS REJECTED."]),
        (MX + bw + 16, "ISRAEL: UNITY TALKS COLLAPSE", RED,
         ["NETANYAHU-EISENKOT MEET 2 HOURS, NO DEAL; NO MORE TALKS PLANNED.",
          "EISENKOT TO FORM A GOVERNMENT WITHOUT LIKUD; DEADLINE 6 DEC."]),
    ]:
        sh.fill_rect(bx, by, bw, bh, WHITE)
        sh.rect(bx, by, bw, bh, INK, 2)
        sh.text(bx + 10, by + 7, title, 2, color)
        sh.text(bx + 10, by + 30, lines[0], 1, INK)
        sh.text(bx + 10, by + 42, lines[1], 1, INK)

    # ---- map + timeline row
    my, mh = 686, 150
    map_x, map_w = MX, 504
    tl_x, tl_w = MX + map_w + 8, CW - map_w - 8
    sh.fill_rect(map_x, my, map_w, mh, WHITE)
    sh.rect(map_x, my, map_w, mh, INK, 2)
    sh.fill_rect(tl_x, my, tl_w, mh, WHITE)
    sh.rect(tl_x, my, tl_w, mh, INK, 2)

    # world map (equirectangular, lon -180..180, lat 85..-60)
    ox, oy, mw, mhgt = map_x + 8, my + 20, map_w - 16, 92

    def proj(lon, lat):
        return (ox + int((lon + 180) / 360.0 * mw),
                oy + int((85 - lat) / 145.0 * mhgt))

    sh.fill_rect(ox, oy, mw, mhgt, OCEAN)
    continents = [
        [(-168, 66), (-140, 70), (-120, 71), (-100, 69), (-85, 68), (-75, 62),
         (-60, 55), (-55, 47), (-65, 44), (-70, 42), (-76, 36), (-81, 31),
         (-84, 30), (-90, 21), (-95, 18), (-100, 16), (-105, 20), (-112, 24),
         (-117, 30), (-124, 40), (-124, 48), (-132, 56), (-150, 60),
         (-162, 58), (-168, 66)],
        [(-80, 9), (-75, 11), (-70, 12), (-62, 9), (-55, 6), (-52, 4),
         (-50, 0), (-44, -3), (-38, -5), (-35, -8), (-38, -15), (-40, -22),
         (-48, -28), (-52, -33), (-58, -38), (-65, -41), (-68, -50),
         (-70, -55), (-74, -50), (-73, -40), (-72, -30), (-70, -20),
         (-77, -12), (-80, -5), (-81, 0), (-80, 9)],
        [(-10, 36), (-9, 43), (-2, 48), (2, 51), (8, 54), (10, 58),
         (18, 56), (23, 59), (30, 62), (30, 70), (20, 70), (12, 66),
         (5, 60), (-2, 58), (-5, 50), (-10, 44), (-10, 36)],
        [(-17, 15), (-16, 20), (-10, 25), (-5, 30), (0, 36), (10, 37),
         (20, 32), (30, 31), (32, 28), (35, 28), (38, 22), (40, 15),
         (43, 11), (48, 11), (51, 10), (44, 2), (40, -5), (38, -15),
         (35, -25), (32, -29), (28, -33), (20, -35), (17, -32), (14, -25),
         (12, -18), (12, -10), (9, -1), (9, 4), (-8, 4), (-13, 8), (-17, 15)],
        [(30, 62), (40, 68), (60, 69), (80, 72), (100, 76), (120, 73),
         (140, 72), (160, 70), (178, 66), (170, 60), (162, 58), (158, 52),
         (150, 45), (142, 40), (140, 35), (135, 34), (130, 33), (127, 35),
         (122, 38), (120, 32), (122, 28), (118, 25), (110, 20), (108, 12),
         (105, 9), (100, 8), (97, 10), (95, 16), (92, 21), (88, 22),
         (85, 19), (80, 15), (77, 8), (75, 12), (72, 20), (66, 25),
         (60, 25), (55, 26), (50, 29), (48, 30), (44, 29), (40, 31),
         (36, 36), (30, 36), (27, 40), (30, 45), (32, 50), (35, 55),
         (30, 60), (30, 62)],
        [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33),
         (130, -32), (132, -32), (135, -35), (138, -35), (140, -38),
         (145, -38), (150, -37), (153, -32), (153, -27), (150, -22),
         (146, -19), (142, -15), (142, -11), (136, -12), (135, -15),
         (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],
    ]
    for cont in continents:
        sh.poly([proj(lon, lat) for lon, lat in cont], LAND)
    sh.text(map_x + 10, my + 6, "WHERE IT HAPPENED", 1, INK)
    dots = [
        (1, "MADRID", -3.7, 40.4, 0, 0),
        (2, "BOLOGNA", 11.3, 44.5, 23, 4),
        (3, "GENEVA", 6.1, 46.2, -18, -13),
        (4, "LUSAIL", 51.5, 25.4, 14, -16),
        (5, "LOS ANGELES", -118.2, 34.0, 0, 0),
        (6, "SYDNEY", 151.2, -33.9, 0, 0),
        (7, "DUBAI", 55.3, 25.2, 17, 4),
        (8, "KAMCHATKA", 158.6, 53.0, 0, 0),
        (9, "RIYADH", 46.7, 24.7, -5, 18),
        (10, "BERN", 7.4, 46.9, 18, -14),
        (11, "TEL AVIV", 34.8, 32.1, -15, 14),
    ]
    for num, _name, lon, lat, dx, dy in dots:
        tx, ty = proj(lon, lat)
        dx0, dy0 = tx + dx, ty + dy
        if dx or dy:
            sh.line(tx, ty, dx0, dy0, GREY, 1)
            sh.disc(tx, ty, 2, RED)
        sh.disc(dx0, dy0, 5, RED)
        sh.disc(dx0, dy0, 5, INK, fill=False)
        sh.text(dx0 + 8, dy0 - 3, str(num), 1, INK)
    sh.text(map_x + 10, my + 118, "1 MADRID  2 BOLOGNA  3 GENEVA  4 LUSAIL  5 LOS ANGELES", 1, INK)
    sh.text(map_x + 10, my + 129, "6 SYDNEY  7 DUBAI  8 KAMCHATKA  9 RIYADH  10 BERN  11 TEL AVIV", 1, INK)

    # timeline
    sh.text(tl_x + 10, my + 6, "THE DAY IN UTC", 2, NAVY)
    tl = [
        ("01:15", "AUS PGA FINAL ROUND UNDER WAY IN SYDNEY"),
        ("11:00", "SWISS POLLS CLOSE ON ARMS-EXPORT REFERENDUM"),
        ("11:30", "PAKISTAN ANNOUNCES TROOPS FOR SAUDI ARABIA"),
        ("14:00", "DAVIS CUP FINAL AND CHESS GAME 5 BEGIN"),
        ("15:35", "DUBAI 7S FINALS IN THE DESERT"),
        ("16:00", "QATAR GP UNDER THE LUSAIL LIGHTS"),
        ("19:00", "SPAIN POLLS CLOSE; COUNT BEGINS"),
        ("20:00", "FIRST SPAIN RESULTS: PP AHEAD"),
    ]
    ty = my + 30
    for t, s in tl:
        sh.text(tl_x + 10, ty, t, 1, RED)
        sh.text(tl_x + 52, ty, s, 1, INK)
        ty += 14

    # ---- world in brief
    bx, by, bw, bh = MX, 844, CW, 128
    sh.fill_rect(bx, by, bw, bh, WHITE)
    sh.rect(bx, by, bw, bh, INK, 2)
    sh.text(bx + 10, by + 7, "WORLD IN BRIEF", 2, INK)
    col_a = [
        "SPAIN: PP 133, PSOE 115, VOX 48; PP+VOX 181 OF 176 (PROV., 26% COUNTED)",
        "SPAIN: TURNOUT 69.9%; FEIJOO SET TO BE PM; SANCHEZ ERA ENDS",
        "SPAIN: VOX NEARLY DOUBLES 2023 SEATS; FIRST TIME IN NATIONAL GOVT",
        "SWISS: ARMS-EXPORT EASING BACKED 54.3%; 36 PARTNER STATES",
        "SWISS: UKRAINE STILL BARRED; FIREWORKS CURBED, VAT RISE REJECTED",
        "ISRAEL: UNITY TALKS COLLAPSE AFTER 2 HRS; EISENKOT TO GO IT ALONE",
        "PAKISTAN: FIRST TROOPS UNDER AUG DEFENCE PACT; NUMBERS NOT GIVEN",
        "EL NINO: PIURA STILL FLOODED; RED ALERT TO MON; ECUADOR TOLL 34",
        "KAMCHATKA: M6.7, 188 KM DEEP, NO DAMAGE, NO TSUNAMI",
        "LA QUAKE*: M5.0 OFF MANHATTAN BEACH; 40+ AFTERSHOCKS",
    ]
    col_b = [
        "US WEATHER: 63M+ UNDER ALERTS; 3M FLYERS; 1,600+ FLIGHTS DELAYED",
        "ADVENT: FIRST SUNDAY OF ADVENT; NEW CHURCH YEAR BEGINS",
        "DAVIS CUP: SPAIN'S 7TH TITLE; ITALY DENIED A 4TH STRAIGHT",
        "QATAR GP: ANTONELLI'S 10TH WIN; MERCEDES 1-2; VERSTAPPEN 2ND IN TITLE",
        "CHESS: SINDAROV LEADS 3-2; GAME 6 MON, GUKESH WHITE",
        "AUS PGA: VON DELLINGSHAUSEN -16; HOJGAARD, BARRON, APHIBARNRAT -14",
        "AUS PGA: LIGHTNING DELAY; WINNER EARNS US PGA INVITE",
        "DUBAI 7S: FIJI 21-14 ARGENTINA; NZ 27-0 JAPAN",
        "DUBAI 7S: JAPAN STUN CHAMPIONS AUSTRALIA 24-14 IN THE SEMI",
        "SPAIN: 38.6M VOTERS; 350 SEATS; SNAP VOTE AFTER HOUSING DEFEAT",
    ]
    yy = by + 28
    for a, b in zip(col_a, col_b):
        sh.text(bx + 10, yy, "- " + a, 1, INK)
        sh.text(bx + 10 + 500, yy, "- " + b, 1, INK)
        yy += 10

    # ---- footer / date check (first line at scale 2 so 29 NOV stays legible)
    fy = 978
    sh.text(MX + 4, fy, "DATE CHECK: EVERY STORY HAPPENED OR WAS FIRST REPORTED ON SUN 29 NOV 2026.", 2, INK)
    sh.text(MX + 4, fy + 18, "* DECIDED SAT 28 NOV AND FIRST CARRIED IN OVERNIGHT WIRES DATED 29 NOV UTC.", 1, INK)
    sh.text(MX + 4, fy + 30, "SOURCES: REUTERS, AP, BBC, F1.COM, ATP, FIDE, DP WORLD TOUR, WORLD RUGBY, USGS, NWS.", 1, INK)
    return sh


# ---------------------------------------------------------------- PNG
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    c += struct.pack(">I", binascii.crc32(typ + data) & 0xFFFFFFFF)
    return c


def encode_png(sh):
    raw = bytearray()
    for y in range(sh.h):
        raw.append(0)
        raw += sh.px[y * sh.w * 3:(y + 1) * sh.w * 3]
    out = b"\x89PNG\r\n\x1a\n"
    out += chunk(b"IHDR", struct.pack(">IIBBBBB", sh.w, sh.h, 8, 2, 0, 0, 0))
    out += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    out += chunk(b"IEND", b"")
    return out


def verify_png(path):
    data = open(path, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    pos = 8
    w = h = None
    idat = b""
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + ln]
        crc = struct.unpack(">I", data[pos + 8 + ln:pos + 12 + ln])[0]
        assert binascii.crc32(typ + body) & 0xFFFFFFFF == crc, "CRC fail: %r" % typ
        if typ == b"IHDR":
            w, h, bd, ct = struct.unpack(">IIBB", body[:10])
            assert (w, h, bd, ct) == (1024, 1024, 8, 2), "bad IHDR"
        elif typ == b"IDAT":
            idat += body
        elif typ == b"IEND":
            break
        pos += 12 + ln
    raw = zlib.decompress(idat)
    assert len(raw) == h * (1 + w * 3), "bad pixel data length"
    return w, h, len(data)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    sh = build()
    data = encode_png(sh)
    with open(path, "wb") as f:
        f.write(data)
    w, h, size = verify_png(path)
    sha = hashlib.sha256(data).hexdigest()
    # spot checks: masthead navy (left of corner text), paper margin, hero white
    assert sh.get(20, 40) == NAVY, "masthead pixel wrong: %r" % (sh.get(20, 40),)
    assert sh.get(8, 1016) == PAPER, "margin pixel wrong"
    assert sh.get(500, 200) == WHITE, "hero pixel wrong"
    print("wrote %s %dx%d %d bytes sha256 %s" % (path, w, h, size, sha))
    return 0


if __name__ == "__main__":
    sys.exit(main())
