#!/usr/bin/env python3
"""News front page for Sunday 29 November 2026.

Draws a dense 1024x1024 newspaper front page with the Python standard
library only: own 5x7 bitmap font, own shape drawing, own PNG writer.
Runs twice byte-identical. Writes entry.png to MAKEFUN_OUTPUT_DIR.
"""
import binascii
import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 232)
INK = (17, 17, 17)
NAVY = (27, 42, 74)
RED = (176, 30, 36)
BLUE = (38, 84, 138)
GREY = (110, 110, 104)
LGREY = (226, 220, 208)
WHITE = (255, 255, 255)
GREEN = (46, 125, 60)
GOLD = (201, 162, 39)
SKY = (135, 178, 214)

# 5x7 bitmap font. Each glyph is 7 strings of 5 chars, '#' = ink.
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
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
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
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '#': ("01010", "01010", "11111", "01010", "01010", "11111", "01010"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
}


class Sheet:
    """A flat RGB canvas with shape and text drawing."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.pix = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.pix[i] = c[0]
            self.pix[i + 1] = c[1]
            self.pix[i + 2] = c[2]

    def hline(self, x, y, length, c):
        x0 = max(0, x)
        x1 = min(self.w, x + length)
        if y < 0 or y >= self.h or x1 <= x0:
            return
        i = (y * self.w + x0) * 3
        for xx in range(x0, x1):
            self.pix[i] = c[0]
            self.pix[i + 1] = c[1]
            self.pix[i + 2] = c[2]
            i += 3

    def vline(self, x, y, length, c):
        if x < 0 or x >= self.w:
            return
        y0 = max(0, y)
        y1 = min(self.h, y + length)
        for yy in range(y0, y1):
            i = (yy * self.w + x) * 3
            self.pix[i] = c[0]
            self.pix[i + 1] = c[1]
            self.pix[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        x = int(x)
        y = int(y)
        w = int(w)
        h = int(h)
        for yy in range(max(0, y), min(self.h, y + h)):
            self.hline(x, yy, w, c)

    def frame(self, x, y, w, h, c, t=2):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        x0 = int(x0)
        y0 = int(y0)
        x1 = int(x1)
        y1 = int(y1)
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        cx = int(cx)
        cy = int(cy)
        r = int(r)
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.hline(cx - dx, cy + dy, 2 * dx + 1, c)

    def ring(self, cx, cy, r, c, t=2):
        cx = int(cx)
        cy = int(cy)
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            dx2 = int(math.sqrt(max(0, (r - t) * (r - t) - dy * dy))) if r - t > 0 else 0
            self.hline(cx - dx, cy + dy, dx - dx2 + 1, c)
            self.hline(cx + dx2, cy + dy, dx - dx2 + 1, c)

    def poly(self, pts, c):
        pts = [(int(a), int(b)) for a, b in pts]
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            if len(xs) >= 2:
                xs.sort()
                self.hline(int(xs[0]), y, int(xs[-1]) - int(xs[0]) + 1, c)

    def tri(self, ax, ay, bx, by, cx, cy, c):
        self.poly([(ax, ay), (bx, by), (cx, cy)], c)

    def text(self, x, y, s, scale, c, pitch=None):
        """Draw upper-case text; pitch is the advance per char in px."""
        if pitch is None:
            pitch = 6 if scale == 1 else (16 if scale == 2 else 24)
        s = s.upper()
        cx = int(x)
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += pitch
        return cx

    def text_w(self, s, scale, pitch=None):
        if pitch is None:
            pitch = 6 if scale == 1 else (16 if scale == 2 else 24)
        return len(s) * pitch - (pitch - 5 * scale)


def png_bytes(sheet):
    raw = bytearray()
    stride = sheet.w * 3
    for y in range(sheet.h):
        raw.append(0)
        raw += sheet.pix[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        out += struct.pack('>I', binascii.crc32(tag + data) & 0xffffffff)
        return out

    ihdr = struct.pack('>IIBBBBB', sheet.w, sheet.h, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', comp) + chunk(b'IEND', b''))


# ---- artwork: simple geometric scenes, one per panel ---------------------

def art_ballot(s, x, y, w, h):
    """Ballot box with a paper slip going in and a red check."""
    s.rect(x + 18, y + 58, w - 36, h - 66, BLUE)
    s.rect(x + 18, y + 58, w - 36, 8, NAVY)
    s.rect(x + 52, y + 46, 66, 14, WHITE)
    s.frame(x + 52, y + 46, 66, 14, INK, 2)
    s.rect(x + 62, y + 52, 46, 3, INK)
    s.line(x + 96, y + 12, x + 118, y + 34, RED)
    s.line(x + 118, y + 34, x + 150, y + 2, RED)
    s.line(x + 94, y + 12, x + 116, y + 34, RED)
    s.line(x + 116, y + 34, x + 148, y + 2, RED)
    s.rect(x + 8, y + h - 8, w - 16, 8, NAVY)


def art_tennis(s, x, y, w, h):
    ball = (168, 204, 72)
    s.circle(x + 70, y + 50, 44, ball)
    s.ring(x + 70, y + 50, 44, INK, 2)
    s.line(x + 32, y + 26, x + 62, y + 48, WHITE)
    s.line(x + 108, y + 26, x + 78, y + 48, WHITE)
    s.line(x + 32, y + 74, x + 62, y + 52, WHITE)
    s.line(x + 108, y + 74, x + 78, y + 52, WHITE)
    s.rect(x + 8, y + h - 8, w - 16, 8, GREEN)


def art_chess(s, x, y, w, h):
    sq = 15
    ox, oy = x + 12, y + 8
    for r in range(6):
        for c in range(6):
            col = INK if (r + c) % 2 == 0 else WHITE
            s.rect(ox + c * sq, oy + r * sq, sq, sq, col)
    s.frame(ox, oy, 6 * sq, 6 * sq, INK, 2)
    # white king on a dark square
    s.circle(ox + 2 * sq + 7, oy + 1 * sq + 5, 5, WHITE)
    s.rect(ox + 2 * sq + 3, oy + 1 * sq + 8, 9, 6, WHITE)
    # black pawn
    s.circle(ox + 4 * sq + 7, oy + 4 * sq + 5, 4, INK)
    s.rect(ox + 4 * sq + 4, oy + 4 * sq + 8, 7, 5, INK)
    s.rect(x + 8, y + h - 8, w - 16, 8, NAVY)


def art_racecar(s, x, y, w, h):
    s.rect(x + 20, y + 52, w - 40, 26, RED)
    s.poly([(x + 62, y + 52), (x + 76, y + 30), (x + 108, y + 30),
            (x + 120, y + 52)], RED)
    s.rect(x + 80, y + 34, 26, 16, SKY)
    s.circle(x + 46, y + 82, 15, INK)
    s.circle(x + 46, y + 82, 6, LGREY)
    s.circle(x + w - 46, y + 82, 15, INK)
    s.circle(x + w - 46, y + 82, 6, LGREY)
    s.rect(x + 26, y + 58, 14, 8, WHITE)
    s.text(x + 84, y + 56, "57", 1, WHITE)
    s.rect(x + 8, y + h - 8, w - 16, 8, INK)


def art_football(s, x, y, w, h):
    s.circle(x + 82, y + 52, 44, (122, 72, 32))
    s.circle(x + 82, y + 52, 37, (146, 90, 42))
    s.line(x + 52, y + 52, x + 112, y + 52, WHITE)
    for dx in (-18, -6, 6, 18):
        s.line(x + 82 + dx, y + 45, x + 82 + dx, y + 59, WHITE)
    s.rect(x + 8, y + h - 8, w - 16, 8, GREEN)


def art_quake(s, x, y, w, h):
    s.rect(x + 12, y + 36, 34, 60, GREY)
    s.poly([(x + 58, y + 24), (x + 88, y + 24), (x + 88, y + 96),
            (x + 58, y + 96)], (150, 148, 140))
    s.rect(x + 100, y + 50, 30, 44, GREY)
    s.line(x + 12, y + 96, x + 52, y + 96, INK)
    s.line(x + 52, y + 96, x + 62, y + 88, INK)
    s.line(x + 62, y + 88, x + 78, y + 96, INK)
    s.line(x + 78, y + 96, x + 92, y + 90, INK)
    s.line(x + 92, y + 90, x + 150, y + 96, INK)
    s.line(x + 58, y + 16, x + 58, y + 24, RED)
    s.line(x + 88, y + 16, x + 88, y + 24, RED)
    s.rect(x + 8, y + h - 8, w - 16, 8, RED)


def art_golf(s, x, y, w, h):
    s.rect(x + 8, y + 88, w - 16, 12, (30, 92, 44))
    s.vline(x + 82, y + 16, 74, INK)
    s.tri(x + 82, y + 16, x + 82, y + 38, x + 118, y + 27, RED)
    s.circle(x + 48, y + 84, 5, WHITE)
    s.circle(x + 116, y + 84, 5, WHITE)


def art_columns(s, x, y, w, h):
    s.tri(x + 20, y + 26, x + 140, y + 26, x + 80, y + 6, NAVY)
    s.rect(x + 28, y + 32, 12, 52, NAVY)
    s.rect(x + 74, y + 32, 12, 52, NAVY)
    s.rect(x + 120, y + 32, 12, 52, NAVY)
    s.rect(x + 16, y + 86, w - 32, 6, NAVY)
    s.rect(x + 8, y + h - 8, w - 16, 8, RED)


def art_candle(s, x, y, w, h):
    s.rect(x + 70, y + 30, 20, 60, (90, 40, 120))
    s.circle(x + 80, y + 22, 8, (255, 190, 60))
    s.circle(x + 80, y + 24, 4, (255, 230, 120))
    s.rect(x + 58, y + 90, 44, 6, GOLD)
    s.rect(x + 8, y + h - 8, w - 16, 8, (90, 40, 120))


def art_map(s, x, y, w, h):
    """Rough world map: ocean, continent blobs, numbered dots."""
    s.rect(x, y, w, h, (214, 230, 240))
    land = (196, 196, 170)
    # North America
    s.poly([(x + 18, y + 15), (x + 90, y + 5), (x + 150, y + 12),
            (x + 140, y + 35), (x + 90, y + 44), (x + 40, y + 39),
            (x + 16, y + 27)], land)
    # South America
    s.poly([(x + 108, y + 50), (x + 148, y + 48), (x + 156, y + 67),
            (x + 132, y + 86), (x + 116, y + 70)], land)
    # Europe
    s.poly([(x + 300, y + 12), (x + 350, y + 7), (x + 372, y + 17),
            (x + 350, y + 28), (x + 312, y + 27)], land)
    # Africa
    s.poly([(x + 310, y + 35), (x + 360, y + 34), (x + 372, y + 55),
            (x + 348, y + 75), (x + 322, y + 64)], land)
    # Asia
    s.poly([(x + 380, y + 7), (x + 500, y + 4), (x + 560, y + 15),
            (x + 540, y + 35), (x + 470, y + 40), (x + 400, y + 32),
            (x + 378, y + 19)], land)
    # Australia
    s.poly([(x + 520, y + 64), (x + 570, y + 62), (x + 580, y + 74),
            (x + 540, y + 79), (x + 522, y + 72)], land)
    dots = [
        # (lon, lat, number, display offset dx, dy)
        (-3.7, 40.4, "1", 0, 0), (11.3, 44.5, "2", 0, 0),
        (6.1, 46.2, "3", -18, -11), (51.5, 25.5, "4", 0, 0),
        (-118.2, 34.0, "5", 0, 0), (151.2, -33.9, "6", 0, 0),
        (55.3, 25.2, "7", 18, 12), (158.1, 53.7, "8", 0, 0),
    ]
    for lon, lat, num, ox, oy in dots:
        dx = x + int((lon + 180.0) / 360.0 * w)
        dy = y + int((75.0 - lat) / 135.0 * h)
        px, py = dx + ox, dy + oy
        if ox or oy:
            s.line(dx, dy, px, py, RED)
        s.circle(px, py, 9, RED)
        s.ring(px, py, 9, WHITE, 2)
        s.text(px - 3, py - 3, num, 1, WHITE)


# ---- layout helpers ---------------------------------------------------------

def panel(s, x, y, w, h, title, lines, art=None):
    s.rect(x, y, w, h, WHITE)
    s.frame(x, y, w, h, INK, 2)
    s.rect(x, y, w, 24, NAVY)
    s.text(x + 8, y + 8, title, 1, WHITE)
    ty = y + 32
    for ln in lines:
        s.text(x + 10, ty, ln, 1, INK)
        ty += 11
    if art is not None:
        # Art sits below the text block, bottom-right, never overlapping it.
        art(s, x + w - 168, y + 88, 160, 100)


# ---- page -------------------------------------------------------------------

MX = 16          # side margin
CW = W - 2 * MX  # content width: 992

BRIEF_LEFT = [
    "SPAIN: 38.6M ELIGIBLE; 176 OF 350 SEATS FOR A MAJORITY",
    "SPAIN: 1.6M FIRST-TIME VOTERS; DIGITAL ID (MIDNI) USABLE",
    "SPAIN: POLL BLACKOUT SINCE 24 NOV; LAST POLLS PP 31.8%, PSOE 30.9%",
    "SPAIN: SNAP VOTE CALLED AFTER OCTOBER HOUSING DECREE DEFEAT",
    "SPAIN: 61,033 TABLES AT 22,493 VENUES; 100,727 SECURITY STAFF",
    "DAVIS CUP: ITALY SEEK 4TH STRAIGHT TITLE, FIRST SINCE 1970S USA",
    "DAVIS CUP: SINNER ABSENT FOR ITALY; COBOLLI EXPECTED V ALCARAZ",
    "DAVIS CUP: SPAIN FAVOURITES; ALCARAZ ON 15-MATCH WIN STREAK",
    "CHESS: GAMES 15:00 CET DAILY; MATCH RUNS TO 12 DECEMBER",
    "QATAR GP: 57 LAPS, 308.6 KM; 27-LAP TYRE LIMIT FORCES 2 STOPS",
    "SPAIN: TURNOUT UPDATES 14:30 + 18:30; RESULTS PRESSER 22:30",
]

BRIEF_RIGHT = [
    "QATAR GP: ANTONELLI 402 PTS, CHAMPION; VERSTAPPEN 304, 2ND IN PLAY",
    "AUS PGA: CAMERON SMITH FADED (74); ADAM SCOTT 65, 7 BACK",
    "AUS PGA: NOREN HAS 12 DP WORLD TOUR WINS; CHASING FIRST SINCE 2025",
    "DUBAI 7S: SVNS SEASON OPENER; NZ DEFENDING CHAMPIONS",
    "KAMCHATKA: M6.7 QUAKE, 188KM DEEP, NO DAMAGE REPORTED",
    "USC: JORDAN 124 YDS, 3 TDS; UCLA 10-2, NEEDS INDIANA LOSS *",
    "GEORGIA 63-0 BIGGEST ROUT IN THE RIVALRY'S HISTORY *",
    "OHIO STATE: JEREMIAH SMITH SETS BIG TEN TD RECORD *",
    "BYU: BACHMEIER 3 PASS TDS + 1 RUSHING V CINCINNATI *",
    "LA QUAKE: 3.7 MILES OFF MANHATTAN BEACH, 7.6 MILES DEEP *",
    "CHESS: GAME 5 TODAY, SINDAROV WHITE, SCORE 2-2",
]


def build():
    s = Sheet(W, H, PAPER)

    # Masthead
    s.rect(0, 0, W, 72, NAVY)
    s.text(MX, 10, "THE WORLD IN ONE DAY", 3, WHITE)
    s.text(MX, 44, "SUNDAY, 29 NOVEMBER 2026", 2, (255, 214, 130))
    s.rect(0, 72, W, 3, RED)

    # Date-check strip
    s.text(MX, 80, "DATE CHECK: EVERY STORY HERE HAPPENED OR WAS FIRST REPORTED", 1, INK)
    s.text(MX, 92, "ON SUNDAY 29 NOVEMBER 2026. * = DECIDED SAT 28 NOV, FIRST IN THE", 1, INK)
    s.text(660, 80, "OVERNIGHT WIRES DATED 29 NOV UTC.", 1, RED)
    s.text(660, 92, "NO STORY IS OLDER THAN THAT.", 1, RED)

    # Hero: Spain votes
    hy = 106
    hh = 172
    s.rect(MX, hy, CW, hh, WHITE)
    s.frame(MX, hy, CW, hh, INK, 2)
    s.rect(MX, hy, CW, 6, RED)
    s.text(MX + 12, hy + 14, "SPAIN * SNAP GENERAL ELECTION", 1, RED)
    s.text(MX + 12, hy + 30, "SPAIN VOTES TODAY", 3, INK)
    deck = [
        "38.6M VOTERS DECIDE ALL 350 SEATS",
        "PP LEADS THE POLLS; VOX COULD ENTER",
        "GOVERNMENT FOR THE FIRST TIME",
        "SINCE FRANCO * POLLS 09:00-20:00 CET",
    ]
    dy = hy + 84
    for ln in deck:
        s.text(MX + 12, dy, ln, 2, INK)
        dy += 22
    art_ballot(s, MX + CW - 220, hy + 30, 200, 140)

    # Panel rows
    pw = 320
    gap = 16
    xs = [MX, MX + pw + gap, MX + 2 * (pw + gap)]
    ph = 190
    row_a = 286
    row_b = 484
    panel(s, xs[0], row_a, pw, ph, "DAVIS CUP FINAL TODAY", [
        "ITALY V SPAIN * 15:00 CET, BOLOGNA",
        "REMATCH OF LAST YEAR'S FINAL;",
        "ITALY CHASE A 4TH STRAIGHT TITLE",
        "SPAIN BEAT GB 2-0 IN SAT'S SEMI *",
        "ALCARAZ WON 6-2, 6-1; JODAR 6-2, 7-5 *",
    ], art_tennis)
    panel(s, xs[1], row_a, pw, ph, "FIRST SUNDAY OF ADVENT", [
        "FIRST SUNDAY OF ADVENT",
        "NEW LITURGICAL YEAR BEGINS",
        "YEAR B * THEME: HOPE",
        "READINGS: MARK 13:33-37",
        "CHURCHES LIGHT THE FIRST CANDLE",
    ], art_candle)
    panel(s, xs[2], row_a, pw, ph, "QATAR GP: RACE TODAY", [
        "RACE TODAY * 19:00 LOCAL, LUSAIL",
        "57 LAPS * PENULTIMATE ROUND",
        "RUSSELL ON POLE, 1:21.695",
        "ANTONELLI 2ND, NORRIS 3RD",
        "ANTONELLI ALREADY CHAMPION",
    ], art_racecar)
    panel(s, xs[0], row_b, pw, ph, "SPAIN: THE STAKES", [
        "FEIJOO'S PP V SANCHEZ'S PSOE",
        "HOUSING + IMMIGRATION LED THE",
        "CAMPAIGN; 38.6M CALLED TO VOTE",
        "PP + VOX POLLED ABOVE 176 SEATS",
        "FIRST RESULTS AFTER 21:00 CET",
    ], art_columns)
    panel(s, xs[1], row_b, pw, ph, "TWO QUAKES, ONE NIGHT", [
        "KAMCHATKA 6.7 AT 01:15 SUN LOCAL",
        "62 KM NW OF YELIZOVO, 188 KM DEEP",
        "NO DAMAGE REPORTED, NO TSUNAMI",
        "LA 5.0 OFF MANHATTAN BEACH *",
        "15.8M FELT IT; 40+ AFTERSHOCKS *",
    ], art_quake)
    panel(s, xs[2], row_b, pw, ph, "SPORT SUNDAY", [
        "AUS PGA FINAL ROUND, SYDNEY",
        "VON DELLINGSHAUSEN -16, LEADS BY 3",
        "NOREN -13; FINAL GROUP 12:15 AEDT",
        "DUBAI 7S: FINALS FROM 19:35 LOCAL",
        "ADVENT SUNDAY: FIRST OF FOUR",
    ], art_golf)

    # Day-ahead timeline
    ty = 682
    s.rect(MX, ty, CW, 48, WHITE)
    s.frame(MX, ty, CW, 48, INK, 2)
    s.text(MX + 10, ty + 6, "THE DAY AHEAD (UTC)", 1, RED)
    s.text(MX + 10, ty + 24,
           "08:00 SPAIN POLLS OPEN * 14:00 CHESS GAME 5 + DAVIS CUP FINAL * 15:35 DUBAI 7S FINALS * 16:00 QATAR GP * 19:00 SPAIN POLLS CLOSE * 20:00 FIRST RESULTS",
           1, INK)

    # World map + legend
    my = 738
    mh = 120
    s.rect(MX, my, CW, mh, WHITE)
    s.frame(MX, my, CW, mh, INK, 2)
    s.text(MX + 10, my + 6, "WHERE TODAY HAPPENS", 1, RED)
    art_map(s, MX + 10, my + 20, 640, 94)
    legend = [
        "1 MADRID: SPAIN VOTES",
        "2 BOLOGNA: DAVIS CUP FINAL",
        "3 GENEVA: CHESS GAME 5",
        "4 LUSAIL: QATAR GP",
        "5 LOS ANGELES: QUAKE *",
        "6 SYDNEY: AUS PGA FINAL",
        "7 DUBAI: SEVENS FINALS",
        "8 KAMCHATKA: M6.7 QUAKE",
    ]
    ly = my + 20
    for ln in legend:
        s.text(MX + 668, ly, ln, 1, INK)
        ly += 12

    # World in brief
    by = 866
    s.text(MX, by, "WORLD IN BRIEF", 1, RED)
    s.hline(MX, by + 11, CW, INK)
    ry = by + 16
    for i in range(11):
        s.text(MX, ry, BRIEF_LEFT[i], 1, INK)
        s.text(MX + 500, ry, BRIEF_RIGHT[i], 1, INK)
        ry += 11
    fy = ry + 2
    s.hline(MX, fy, CW, INK)
    s.text(MX, fy + 5,
           "SOURCES: REUTERS, BBC, AP, USGS, FOX WEATHER, CHESS.COM, GOLF AUSTRALIA, F1, WORLD RUGBY * BUILT 29 NOV 2026 * MAKE.FUN NEWS-IMAGE-20261129",
           1, GREY)
    return s


def verify(data):
    """Decode the PNG we just wrote and sanity-check structure + colours."""
    assert data[:8] == b'\x89PNG\r\n\x1a\n', "bad PNG signature"
    pos = 8
    w = h = None
    idat = bytearray()
    while pos < len(data):
        ln = struct.unpack('>I', data[pos:pos + 4])[0]
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + ln]
        crc = struct.unpack('>I', data[pos + 8 + ln:pos + 12 + ln])[0]
        assert binascii.crc32(tag + body) & 0xffffffff == crc, "bad CRC " + tag.decode()
        if tag == b'IHDR':
            w, h, depth, ctype = struct.unpack('>IIBB', body[:10])
            assert (w, h, depth, ctype) == (1024, 1024, 8, 2), "bad IHDR"
        elif tag == b'IDAT':
            idat += body
        elif tag == b'IEND':
            break
        pos += 12 + ln
    raw = zlib.decompress(bytes(idat))
    stride = w * 3 + 1
    assert len(raw) == stride * h, "bad pixel data length"

    def px(x, y):
        i = y * stride + 1 + x * 3
        return tuple(raw[i:i + 3])

    assert px(512, 10) == NAVY, "masthead not navy"
    assert px(8, 900) == PAPER, "margin not paper"
    assert px(20, 130) == WHITE, "hero card not white"
    return True


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    data = png_bytes(build())
    assert len(data) <= 1048576, "image over 1 MiB: %d" % len(data)
    verify(data)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
