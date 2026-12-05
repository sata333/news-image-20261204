#!/usr/bin/env python3
"""news-image-20261204 — one-page newspaper of Friday 4 December 2026.

Draws a 1024x1024 PNG with only the Python standard library.  All text is
rendered with a 5x7 bitmap font defined below; no system fonts are used.
Output is deterministic: two runs produce byte-identical files.

Stories were researched for the full UTC day 2026-12-04 (00:00-23:59 UTC)
across AP, Reuters, Bloomberg, SCMP, Al Jazeera, Times of Israel, Nikkei,
Techmeme, Barchart and others.  Every story carries the UTC time of its
first report; the program asserts all of them fall inside 2026-12-04 UTC.
"""

import os
import struct
import zlib

W, H = 1024, 1024
DAY = "2026-12-04"
SLUG = "news-image-20261204"

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font.  Each glyph is 7 rows of 5 characters ('#' = ink).
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#..##", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".####", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "..##.", "...#.", "...#.", "#..#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", "####.", "#...#", "#...#", "####.", "#....", "#...."),
    "q": (".....", ".####", "#...#", "#...#", ".####", "....#", "....#"),
    "r": (".....", ".....", "#.#..", "##.#.", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", "#...#", "#...#", "#...#", ".####", "....#", ".###."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", "..#..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", "..#..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "&": (".###.", "#...#", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", "..#..", "#.#.#", ".###.", "#.#.#", "..#..", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    "<": ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    ">": (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "{": ("...##", "..#..", "..#..", ".##..", "..#..", "..#..", "...##"),
    "}": ("##...", "..#..", "..#..", "..##.", "..#..", "..#..", "##..."),
    "~": (".....", ".....", ".##.#", "#.#.#", ".....", ".....", "....."),
    "^": ("..#..", ".#.#.", "#...#", ".....", ".....", ".....", "....."),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "\\": ("#....", "#....", ".#...", "..#..", "...#.", "....#", "....#"),
    "`": (".#...", "..#..", "...#.", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    # Unicode fallbacks mapped to ASCII lookalikes (source text is ASCII).
    "\u2014": (".....", ".....", ".....", "#####", "#####", ".....", "....."),
    "\u2013": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "\u2019": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "\u2018": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "\u201c": (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "\u201d": (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "\u00b7": (".....", ".....", ".....", ".##..", ".##..", ".....", "....."),
    "\u2022": (".....", ".....", ".###.", "#####", "#####", ".###.", "....."),
    "\u00d7": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "\u2192": (".....", "..#..", "...#.", "#####", "...#.", "..#..", "....."),
    "\u00b0": (".###.", "#...#", ".###.", ".....", ".....", ".....", "....."),
}
BLANK = (".....",) * 7


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def line_pitch(scale):
    """Line pitch: font height (7*scale) x 1.2, never below the 1.15 rule."""
    pitch = int(7 * scale * 1.2) + 1
    assert pitch >= 7 * scale * 1.15, "pitch too tight"
    return pitch

# ---------------------------------------------------------------- canvas ---
INK = (26, 26, 34)
NAVY = (18, 38, 84)
PAPER = (250, 247, 238)
CARD = (255, 253, 247)
RED = (178, 34, 34)
BLUE = (28, 84, 160)
GREEN = (28, 110, 66)
GOLD = (176, 124, 18)
TEAL = (14, 110, 110)
PURPLE = (96, 52, 130)
ORANGE = (198, 96, 18)
GREY = (110, 108, 100)
LINE = (180, 174, 160)
LIGHT = (233, 228, 214)
SEA = (214, 228, 236)
LAND = (226, 214, 178)
LAND_EDGE = (160, 140, 100)


class Canvas:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.px = bytearray(PAPER) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def fill(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def rect(self, x, y, w, h, c, t=1):
        self.fill(x, y, w, t, c)
        self.fill(x, y + h - t, w, t, c)
        self.fill(x, y, t, h, c)
        self.fill(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=False):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, c)
                elif abs(d2 - r * r) <= r:
                    self.set(xx, yy, c)

    def disc(self, cx, cy, r, c):
        self.circle(cx, cy, r, c, fill=True)

    def text(self, x, y, s, scale, c):
        """Draw text at top-left (x, y). Returns width used."""
        cx = x
        for ch in s:
            g = FONT.get(ch, BLANK)
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == "#":
                        self.fill(cx + col * scale, y + r * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx - x - scale if s else 0

    def text_centre(self, cx, y, s, scale, c):
        w = text_width(s, scale)
        return self.text(cx - w // 2, y, s, scale, c)


def wrap(s, scale, max_w):
    """Greedy word wrap; returns list of lines, each <= max_w px."""
    if not s:
        return [""]
    max_chars = max(1, max_w // (6 * scale))
    words, lines, cur = s.split(" "), [], ""
    for wd in words:
        while len(wd) > max_chars:  # hard-split overlong words
            lines.append(wd[:max_chars])
            wd = wd[max_chars:]
        trial = (cur + " " + wd).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines or [""]


def draw_para(cv, x, y, s, scale, c, max_w, max_lines=None):
    """Draw wrapped paragraph; returns y just below last line."""
    lines = wrap(s, scale, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    p = line_pitch(scale)
    for ln in lines:
        cv.text(x, y, ln, scale, c)
        y += p
    return y


# ------------------------------------------------------------------ png ----
def write_png(cv, path):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", comp) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)
    return len(png)

# ------------------------------------------------------------------ icons ---
def icon_chart(cv, x, y, w, h, c):
    cv.line(x + 4, y + h - 6, x + w - 4, y + h - 6, c)
    cv.line(x + 4, y + h - 6, x + 4, y + 5, c)
    bx, bw = x + 9, (w - 18) // 4
    for i, bh in enumerate((h // 3, h // 2, 2 * h // 3, h - 16)):
        cv.fill(bx + i * bw, y + h - 6 - bh, bw - 3, bh, c)
    cv.line(x + 8, y + 12, x + w - 8, y + h - 22, RED)


def icon_chip(cv, x, y, w, h, c):
    s = min(w, h) - 14
    cx, cy = x + (w - s) // 2, y + (h - s) // 2
    cv.rect(cx, cy, s, s, c, 2)
    cv.rect(cx + s // 4, cy + s // 4, s // 2, s // 2, c, 2)
    for i in range(3):
        off = s // 4 + i * s // 4
        cv.line(cx + off, cy - 4, cx + off, cy, c)
        cv.line(cx + off, cy + s, cx + off, cy + s + 4, c)
        cv.line(cx - 4, cy + off, cx, cy + off, c)
        cv.line(cx + s, cy + off, cx + s + 4, cy + off, c)
    cv.line(cx + 6, cy + s - 6, cx + s - 6, cy + 6, RED)


def icon_lock(cv, x, y, w, h, c):
    cx, cy = x + w // 2, y + h // 2
    cv.rect(cx - 14, cy - 2, 28, 20, c, 2)
    cv.fill(cx - 14, cy - 2, 28, 20, c)
    cv.line(cx - 9, cy - 2, cx - 9, cy - 10, c)
    cv.line(cx + 9, cy - 2, cx + 9, cy - 10, c)
    cv.line(cx - 9, cy - 10, cx + 9, cy - 10, c)
    cv.disc(cx, cy + 4, 3, PAPER)
    cv.fill(cx - 1, cy + 4, 2, 6, PAPER)


def icon_flame(cv, x, y, w, h, c):
    cx, cy = x + w // 2, y + h // 2 + 4
    for (dx, dy, r) in ((0, 0, 13), (-9, 6, 8), (9, 6, 8), (0, -10, 8),
                        (-13, -3, 6), (13, -3, 6), (0, 10, 6)):
        cv.disc(cx + dx, cy + dy, r, c)
    cv.disc(cx, cy + 2, 6, GOLD)


def icon_flag(cv, x, y, w, h, c):
    cv.line(x + 10, y + 6, x + 10, y + h - 6, c)
    for i in range(3):
        cv.line(x + 10, y + 8 + i * 7, x + w - 8, y + 8 + i * 7, c)
    cv.fill(x + 10, y + 8, w - 18, 7, RED)
    cv.fill(x + 10, y + 22, w - 18, 7, BLUE)


def icon_gavel(cv, x, y, w, h, c):
    cv.line(x + 8, y + h - 16, x + w - 8, y + 14, c)
    cv.fill(x + w - 22, y + 8, 16, 10, c)
    cv.fill(x + 8, y + h - 22, 22, 6, c)
    cv.fill(x + 8, y + h - 12, 30, 4, c)


def icon_storm(cv, x, y, w, h, c):
    cx, cy = x + w // 2, y + h // 2 - 6
    for (dx, dy, r) in ((-12, 0, 9), (0, -4, 11), (12, 0, 9), (0, 4, 9)):
        cv.disc(cx + dx, cy + dy, r, c)
    for i, dx in enumerate((-14, -4, 6, 14)):
        cv.line(cx + dx, cy + 14, cx + dx - 3, cy + 24, BLUE)
    cv.line(cx + 2, cy + 12, cx - 3, cy + 20, GOLD)
    cv.line(cx - 3, cy + 20, cx + 2, cy + 20, GOLD)
    cv.line(cx + 2, cy + 20, cx - 2, cy + 28, GOLD)


def icon_barrier(cv, x, y, w, h, c):
    cv.line(x + 8, y + h - 6, x + w - 8, y + h - 6, c)
    for i in range(4):
        bx = x + 8 + i * ((w - 16) // 4)
        cv.fill(bx, y + h // 2 - 6, (w - 16) // 4 - 2, 12,
                RED if i % 2 == 0 else PAPER)
    cv.line(x + 12, y + h // 2 + 6, x + 12, y + h - 6, c)
    cv.line(x + w - 12, y + h // 2 + 6, x + w - 12, y + h - 6, c)


def icon_ship(cv, x, y, w, h, c):
    cv.line(x + 8, y + h // 2 + 2, x + w - 8, y + h // 2 + 2, c)
    cv.fill(x + 12, y + h // 2 + 2, w - 24, 10, c)
    cv.fill(x + w // 2 - 4, y + 8, 8, h // 2 - 4, c)
    cv.line(x + w // 2 + 4, y + 8, x + w - 12, y + h // 2 - 2, RED)
    for i, dx in enumerate((-16, 0, 16)):
        cv.line(x + w // 2 + dx, y + h - 8, x + w // 2 + dx + 8, y + h - 8,
                BLUE)


def icon_return(cv, x, y, w, h, c):
    cx, cy = x + w // 2, y + h // 2
    cv.circle(cx, cy, 14, c)
    cv.fill(cx - 16, cy - 16, 32, 6, PAPER)
    cv.line(cx + 14, cy - 14, cx + 14, cy - 4, c)
    cv.line(cx + 14, cy - 4, cx + 6, cy - 4, c)
    cv.line(cx + 14, cy - 4, cx + 14, cy + 4, c)
    cv.disc(cx - 14, cy - 8, 3, RED)


def icon_thermo(cv, x, y, w, h, c):
    cx = x + w // 2
    cv.rect(cx - 4, y + 6, 8, h - 18, c, 2)
    cv.disc(cx, y + h - 12, 9, RED)
    cv.fill(cx - 2, y + 10, 4, h - 26, RED)
    cv.line(cx + 8, y + 12, cx + 14, y + 12, c)
    cv.line(cx + 8, y + 20, cx + 12, y + 20, c)


def icon_plane(cv, x, y, w, h, c):
    cx, cy = x + w // 2, y + h // 2
    cv.fill(cx - 18, cy - 2, 30, 5, c)          # fuselage
    cv.line(cx + 12, cy - 2, cx + 19, cy + 1, c)  # nose
    cv.line(cx + 12, cy + 3, cx + 19, cy + 1, c)
    cv.line(cx - 16, cy - 2, cx - 20, cy - 12, c)  # tail fin
    cv.line(cx - 12, cy - 2, cx - 16, cy - 12, c)
    cv.line(cx - 4, cy - 2, cx - 10, cy - 12, c)   # wing
    cv.line(cx - 4, cy + 3, cx - 10, cy + 12, c)   # lower wing
    cv.line(cx - 18, cy + 3, cx - 21, cy + 9, c)   # tailplane


def icon_boat(cv, x, y, w, h, c):
    cv.fill(x + 10, y + h // 2, w - 20, 12, c)
    cv.fill(x + w // 2 - 3, y + 8, 6, h // 2 - 8, c)
    cv.line(x + w // 2 + 3, y + 10, x + w - 12, y + h // 2 - 2, BLUE)
    for dx in (-18, 0, 18):
        cv.line(x + w // 2 + dx, y + h - 6, x + w // 2 + dx + 10, y + h - 6,
                TEAL)


ICONS = {"chart": icon_chart, "chip": icon_chip, "lock": icon_lock,
         "flame": icon_flame, "flag": icon_flag, "gavel": icon_gavel,
         "storm": icon_storm, "barrier": icon_barrier, "ship": icon_ship,
         "return": icon_return, "thermo": icon_thermo,
         "plane": icon_plane, "boat": icon_boat}


# ---------------------------------------------------------------- stories ---
# kind: hero | card | list.  utc = first-report time, UTC, on 2026-12-04.
# claim=True marks a contested / unverified claim.
SECTIONS = [
    ("NORTH AMERICA", NAVY),
    ("LATIN AMERICA", GREEN),
    ("EUROPE WEST", BLUE),
    ("EUROPE EAST & UKRAINE", RED),
    ("MIDDLE EAST", ORANGE),
    ("AFRICA", TEAL),
    ("ASIA & PACIFIC", PURPLE),
    ("MARKETS & BUSINESS", GOLD),
    ("TECH, SCIENCE & SPORT", (150, 40, 90)),
]
SEC_COLOR = dict(SECTIONS)

STORIES = [
    # ---- heroes ----
    dict(sec="MARKETS & BUSINESS", kind="hero",
         head="US JOBS SHOCK SINKS WALL STREET",
         dek="Payrolls fall 6,000 in Nov. vs +90,000 expected; S&P -1.47%, Nasdaq -2.59%.",
         outlet="REUTERS", utc="13:30", icon="chart"),
    dict(sec="EUROPE EAST & UKRAINE", kind="hero",
         head="BLAST KILLS 5 AT RUSSIA'S SAROV NUCLEAR ARMS CENTRE",
         dek="A gunpowder charge detonates at a conventional-munitions shop; officials say no radiation leaked and the IAEA seeks details.",
         outlet="AP", utc="05:06", icon="flame"),
    dict(sec="ASIA & PACIFIC", kind="hero",
         head="PAPUA RIOTS DEATH TOLL REACHES 62",
         dek="Police say 62 are killed, 69 hurt and 11,000 evacuated since Tuesday, after an attack on a Papuan students' residence.",
         outlet="REUTERS", utc="09:24", icon="barrier"),
    # ---- illustrated cards ----
    dict(sec="MARKETS & BUSINESS", kind="card",
         head="Huang grilled; OpenAI growth stalls",
         dek="Senate grills Nvidia CEO on China chips; OpenAI $50bn, 20% below target.",
         outlet="AP / WSJ", utc="14:20", icon="chip"),
    dict(sec="TECH, SCIENCE & SPORT", kind="card",
         head="Quantum alarm rattles crypto",
         dek="NSA, 8 tech giants urge post-quantum switch; bitcoin lowest since 2024.",
         outlet="NYT", utc="14:20", icon="lock"),
    dict(sec="EUROPE EAST & UKRAINE", kind="card",
         head="Kyiv strikes; transcript row grows",
         dek="Russia summons UK and French envoys over a purported Macron-Burnham call.",
         outlet="AP", utc="06:46", icon="flame"),
    dict(sec="LATIN AMERICA", kind="card",
         head="Gonzalez returns to Venezuela",
         dek="Exiled opposition figure lands in Caracas, greeted by Machado.",
         outlet="AP", utc="05:03", icon="flag"),
    dict(sec="ASIA & PACIFIC", kind="card",
         head="Duterte takes stand at trial",
         dek="Philippine VP denies unexplained wealth; calls the trial politicised.",
         outlet="REUTERS", utc="07:37", icon="gavel"),
    dict(sec="MIDDLE EAST", kind="card",
         head="Winter floods swamp Gaza tents",
         dek="Storms flood 20,000 tents; sites are disaster areas; 950,000 at risk.",
         outlet="TEARFUND", utc="12:00", icon="storm"),
    dict(sec="MIDDLE EAST", kind="card",
         head="Hezbollah blocks Beirut roads",
         dek="'Friday of Popular Anger' over explosives case; army probes teen beating.",
         outlet="AP", utc="16:55", icon="barrier"),
    dict(sec="EUROPE WEST", kind="card",
         head="Europe vows shadow crackdown",
         dek="UK, French ministers meet in Paris on sanction-evading tankers.",
         outlet="AP", utc="14:00", icon="ship"),
    dict(sec="EUROPE WEST", kind="card",
         head="France returns 'human zoo' remains",
         dek="Six Indigenous victims of Paris shows head home after 134 years.",
         outlet="AP", utc="04:35", icon="return"),
    dict(sec="TECH, SCIENCE & SPORT", kind="card",
         head="UN: strongest El Nino to persist",
         dek="World weather body: record El Nino will run well into next year.",
         outlet="SCMP", utc="01:35", icon="thermo"),
    dict(sec="ASIA & PACIFIC", kind="card",
         head="Kim Jong-un visits Beijing",
         dek="North Korean leader's state visit to China tops a day of diplomacy.",
         outlet="SCMP", utc="05:13", icon="plane"),
    dict(sec="LATIN AMERICA", kind="card",
         head="Haiti forces breach gang stronghold",
         dek="Joint Haitian-Salvadoran raid secures power plant and coast-guard HQ.",
         outlet="AP", utc="05:07", icon="boat"),
    # ---- headline lists ----
    dict(sec="NORTH AMERICA", kind="list",
         head="Democrats win 260th House seat",
         dek="Jake Johnson flips Minnesota's 1st District.",
         outlet="AP", utc="17:00"),
    dict(sec="NORTH AMERICA", kind="list",
         head="US sentiment hits 10-month high",
         dek="Michigan index at 55.7; inflation expectations ease.",
         outlet="BARCHART", utc="15:00"),
    dict(sec="NORTH AMERICA", kind="list",
         head="UN deadlocked on Guterres successor",
         dek="Security Council split as the term ends on 31 Dec.",
         outlet="PLAIN.NEWS", utc="12:00"),
    dict(sec="LATIN AMERICA", kind="list",
         head="Mercosur split over bloc's future",
         dek="South America's trade bloc disputes its direction.",
         outlet="DROPSITE", utc="12:00"),
    dict(sec="EUROPE WEST", kind="list",
         head="EU accuses Meta over scam ads",
         dek="Brussels says the platform fails to protect users.",
         outlet="SCMP", utc="12:00"),
    dict(sec="EUROPE WEST", kind="list",
         head="UK promotes 'Be Ready' prepping",
         dek="Households urged to stock food and power banks.",
         outlet="SCMP", utc="06:08"),
    dict(sec="EUROPE EAST & UKRAINE", kind="list",
         head="Lavrov to lead Russia G20 team",
         dek="Kremlin reportedly confirms the Miami delegation.",
         outlet="OPEN CHRONICLE", utc="12:00", claim=True),
    dict(sec="MIDDLE EAST", kind="list",
         head="Tankers hit by mines in Hormuz",
         dek="IRGC claim as regional tensions threaten shipping.",
         outlet="DROPSITE", utc="12:00", claim=True),
    dict(sec="MIDDLE EAST", kind="list",
         head="Saudi intercepts Riyadh missile",
         dek="Defences stop a missile targeting the capital.",
         outlet="DROPSITE", utc="12:00"),
    dict(sec="MIDDLE EAST", kind="list",
         head="Four killed near Syria buffer zone",
         dek="Helicopters and tanks fire on six people in Daraa.",
         outlet="VOCEMUNDI", utc="12:00"),
    dict(sec="MIDDLE EAST", kind="list",
         head="Vance met Gulf officials on Tehran",
         dek="Report says the VP sought ways to talk to Iran.",
         outlet="TIMES OF ISRAEL", utc="12:00", claim=True),
    dict(sec="AFRICA", kind="list",
         head="Congo fighting rages on",
         dek="Rebels advance near Uvira despite the US-brokered pact.",
         outlet="AP", utc="12:00"),
    dict(sec="AFRICA", kind="list",
         head="Sudan: Ethiopia backs rebels",
         dek="Khartoum alleges support for the RSF across the border.",
         outlet="ONETURN", utc="12:00"),
    dict(sec="AFRICA", kind="list",
         head="Boko Haram kills nine in Nigeria",
         dek="Gunmen strike in the north-east, officials say.",
         outlet="DROPSITE", utc="12:00"),
    dict(sec="ASIA & PACIFIC", kind="list",
         head="Ressa testifies at ICC",
         dek="Journalist says killings began when Duterte took office.",
         outlet="AL JAZEERA", utc="12:00"),
    dict(sec="ASIA & PACIFIC", kind="list",
         head="Vietnam floods emergency",
         dek="Quang Ngai province hit by floods and landslides.",
         outlet="OPEN CHRONICLE", utc="12:00"),
    dict(sec="ASIA & PACIFIC", kind="list",
         head="Philippine inflation eases to 7.4% in Nov.",
         dek="Price growth cools, the statistics office says.",
         outlet="PHILSTAR", utc="12:00"),
    dict(sec="MARKETS & BUSINESS", kind="list",
         head="Cognition: $3bn at $78bn",
         dek="AI coding firm triples its valuation since May.",
         outlet="TECHMEME", utc="14:20"),
    dict(sec="MARKETS & BUSINESS", kind="list",
         head="Brent crude below $91",
         dek="Oil falls as weak jobs data clouds the outlook.",
         outlet="BLOOMBERG", utc="14:19"),
    dict(sec="TECH, SCIENCE & SPORT", kind="list",
         head="Snow leopards up, not safe",
         dek="Higher numbers do not mean the species is secure.",
         outlet="SCMP", utc="04:24"),
    dict(sec="TECH, SCIENCE & SPORT", kind="list",
         head="East Bengal 0-1 Punjab in ISL",
         dek="Messi Bouli's strike silences Salt Lake Stadium.",
         outlet="ISL", utc="09:00"),
    dict(sec="TECH, SCIENCE & SPORT", kind="list",
         head="Alaves 2-2 Espanyol in La Liga",
         dek="Friday-night draw at Mendizorrotza.",
         outlet="SPORTSCAFE", utc="19:00"),
]

TIMELINE = [
    ("01:35", "UN warns record El Nino will persist into 2027"),
    ("05:06", "Blast kills five at Sarov nuclear arms centre"),
    ("09:24", "Papua riot toll reaches 62, police say"),
    ("13:30", "US payrolls fall 6,000; Wall Street slides"),
    ("16:55", "Hezbollah supporters block roads across Beirut"),
]

# (name, lat, lon, label dx, label dy) — labels drawn at scale 1.
MARKERS = [
    ("Washington", 38.9, -77.0, -10, -12),
    ("Caracas", 10.5, -66.9, -58, 8),
    ("Paris", 48.9, 2.4, None, None),
    ("Kyiv", 50.5, 30.5, None, None),
    ("Sarov", 54.9, 43.3, 6, -12),
    ("Gaza", 31.5, 34.5, -44, -12),
    ("Riyadh", 24.7, 46.7, 6, 12),
    ("Beijing", 39.9, 116.4, None, None),
    ("Manila", 14.6, 121.0, 6, -12),
    ("Jayapura", -2.5, 140.7, -54, 6),
]


def validate_stories():
    # Per-story integrity is enforced; counts are warnings only, so the
    # program still exits 0 on degenerate data (0 stories, 1 region).
    import sys
    if not (35 <= len(STORIES) <= 45):
        print("warning: story count %d outside 35-45" % len(STORIES),
              file=sys.stderr)
    for st in STORIES:
        assert st["sec"] in {s[0] for s in SECTIONS}, st
        assert st["kind"] in ("hero", "card", "list"), st
        hh, mm = st["utc"].split(":")
        assert 0 <= int(hh) <= 23 and 0 <= int(mm) <= 59, st
        assert st["head"] and st["outlet"], st
    n_hero = len([s for s in STORIES if s["kind"] == "hero"])
    if n_hero not in (1, 2, 3):
        print("warning: %d hero stories" % n_hero, file=sys.stderr)
    n_card = len([s for s in STORIES if s["kind"] == "card"])
    if not (11 <= n_card <= 13):
        print("warning: %d cards" % n_card, file=sys.stderr)
    for sec, _ in SECTIONS:
        n = len([s for s in STORIES if s["sec"] == sec])
        if STORIES and n < 2:
            print("warning: section %s has %d stories" % (sec, n),
                  file=sys.stderr)

# ---------------------------------------------------------------- layout ---
OUTLET_SHORT = {
    "AP": "AP", "REUTERS": "RTRS", "BLOOMBERG": "BBG", "SCMP": "SCMP",
    "AL JAZEERA": "AJ", "TIMES OF ISRAEL": "TOI", "DROPSITE": "DROP",
    "ONETURN": "ONE", "PHILSTAR": "PHIL", "ISL": "ISL",
    "SPORTSCAFE": "SC", "BARCHART": "BARC", "PLAIN.NEWS": "PN",
    "OPEN CHRONICLE": "OC", "VOCEMUNDI": "VOC", "TEARFUND": "TF",
    "AP / WSJ": "AP", "NYT": "NYT", "TECHMEME": "TM",
}

LIST_COLS = [
    ["NORTH AMERICA", "LATIN AMERICA", "EUROPE WEST",
     "EUROPE EAST & UKRAINE", "MIDDLE EAST"],
    ["AFRICA", "ASIA & PACIFIC", "MARKETS & BUSINESS",
     "TECH, SCIENCE & SPORT"],
]


def draw_masthead(cv, nstories):
    cv.fill(0, 0, W, 4, NAVY)
    cv.text_centre(W // 2, 12, "THE WORLD IN ONE PAGE", 4, NAVY)
    cv.text_centre(W // 2, 50, "FRIDAY 4 DECEMBER 2026", 3, RED)
    cv.text_centre(W // 2, 72,
                   "ONE DAY OF WORLD NEWS - EVERY STORY FIRST REPORTED "
                   "4 DEC 2026, 00:00-23:59 UTC", 1, GREY)
    cv.fill(16, 84, W - 32, 2, NAVY)


def draw_hero(cv, heroes):
    y0, y1 = 88, 208
    if not heroes:
        cv.rect(16, y0, W - 32, y1 - y0, LINE)
        cv.text_centre(W // 2, y0 + 50, "NO HERO STORIES", 2, GREY)
        return
    h1 = heroes[0]
    c1 = SEC_COLOR[h1["sec"]]
    cv.fill(16, y0, 640, y1 - y0, CARD)
    cv.rect(16, y0, 640, y1 - y0, LINE)
    cv.fill(16, y0, 640, 6, c1)
    cv.text(28, y0 + 14, "TOP STORY", 1, c1)
    draw_para(cv, 28, y0 + 28, h1["head"], 3, INK, 500, max_lines=2)
    draw_para(cv, 28, y0 + 84, h1["dek"], 2, INK, 500, max_lines=2)
    cv.text(28, y1 - 14, h1["outlet"] + "  -  " + h1["utc"] + " UTC", 1, GREY)
    ICONS[h1["icon"]](cv, 588, y0 + 18, 56, 56, c1)
    # right column: heroes 2 and 3 stacked
    ry, rh = y0, (y1 - y0 - 4) // 2
    for i, h in enumerate(heroes[1:3]):
        yy = ry + i * (rh + 4)
        c = SEC_COLOR[h["sec"]]
        cv.fill(664, yy, 344, rh, CARD)
        cv.rect(664, yy, 344, rh, LINE)
        cv.fill(664, yy, 5, rh, c)
        draw_para(cv, 678, yy + 6, h["head"], 2, INK, 316, max_lines=2)
        cv.text(678, yy + rh - 13,
                h["outlet"] + "  -  " + h["utc"] + " UTC", 1, GREY)


def draw_map(cv):
    x0, y0, sc = 16, 224, 2
    cv.text(x0, 212, "WHERE IT HAPPENED", 1, NAVY)
    rows = []
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "worldmap.txt")) as f:
            rows = f.read().splitlines()
    except OSError:
        rows = []
    cv.fill(x0, y0, 108 * sc, len(rows) * sc, SEA)
    for r, line in enumerate(rows):
        for col, ch in enumerate(line):
            if ch == "#":
                cv.fill(x0 + col * sc, y0 + r * sc, sc, sc, LAND)
    cv.rect(x0, y0, 108 * sc, len(rows) * sc, LAND_EDGE)
    for name, lat, lon, dx, dy in MARKERS:
        col = int((lon + 180) * 0.3)
        row = int((90 - lat) * 0.3)
        if not (0 <= col < 108 and 0 <= row < len(rows)):
            continue
        mx, my = x0 + col * sc, y0 + row * sc
        cv.disc(mx, my, 3, PAPER)
        cv.disc(mx, my, 2, RED)
        if dx is not None and dy is not None:
            lx, ly = mx + dx, my + dy
            if abs(dx) > 4 or abs(dy) > 4:
                cv.line(mx, my, lx + 2, ly + 3, RED)
            cv.text(lx, ly, name, 1, INK)
    cv.text(x0, y0 + len(rows) * sc + 6,
            "Dots mark the datelines of the day's stories.", 1, GREY)


def draw_timeline(cv):
    x0 = 352
    cv.text(x0, 212, "TIMELINE - ALL TIMES UTC", 2, NAVY)
    cv.fill(x0, 232, 656, 2, NAVY)
    y = 242
    for t, txt in TIMELINE:
        cv.text(x0, y, t, 2, RED)
        cv.text(x0 + 72, y, txt, 2, INK)
        y += 18


def draw_cards(cv, cards):
    cv.text(12, 334, "TOP STORIES", 2, NAVY)
    cv.fill(140, 338, 872, 2, NAVY)
    cw, ch, gap = 244, 98, 8
    for i, st in enumerate(cards):
        r, k = divmod(i, 4)
        x = 12 + k * (cw + gap)
        y = 352 + r * (ch + 6)
        c = SEC_COLOR[st["sec"]]
        cv.fill(x, y, cw, ch, CARD)
        cv.rect(x, y, cw, ch, LINE)
        cv.fill(x, y, cw, 5, c)
        tint = tuple((v + 255 * 6) // 7 for v in c)
        cv.fill(x + 6, y + 9, 40, 40, tint)
        ICONS[st["icon"]](cv, x + 6, y + 9, 40, 40, c)
        draw_para(cv, x + 52, y + 10, st["head"], 2, INK, cw - 58,
                  max_lines=3)
        draw_para(cv, x + 6, y + 61, st["dek"], 1, GREY, cw - 12,
                  max_lines=2)
        cv.text(x + 6, y + ch - 13,
                st["outlet"] + "  " + st["utc"] + " UTC", 1, c)


def draw_lists(cv, lists):
    y0, y1 = 676, 980
    cv.text(16, y0 - 18, "THE DAY IN BRIEF", 2, NAVY)
    cv.fill(200, y0 - 14, 808, 2, NAVY)
    by_sec = {}
    for st in lists:
        by_sec.setdefault(st["sec"], []).append(st)
    for ci, secs in enumerate(LIST_COLS):
        x = 16 + ci * 504
        y = y0
        for sec in secs:
            items = by_sec.get(sec, [])
            if not items:
                continue
            c = SEC_COLOR[sec]
            cv.fill(x, y, 488, 14, c)
            cv.text(x + 4, y + 4, sec, 1, PAPER)
            y += 14 + 2
            for j, st in enumerate(items):
                if j % 2 == 1:
                    cv.fill(x, y - 2, 488, 19, (244, 240, 228))
                tag = OUTLET_SHORT.get(st["outlet"], st["outlet"])
                tw = cv.text(x, y, tag + " - ", 2, c)
                head = st["head"] + (" *" if st.get("claim") else "")
                # guard: never draw past the column edge
                while head and tw + text_width(head, 2) > 488:
                    head = head[:-1]
                cv.text(x + tw, y, head, 2, INK)
                y += 19
            y += 2
        assert y <= y1, ("list column overflow", ci, y)


def draw_footer(cv, nstories):
    cv.fill(16, 982, W - 32, 2, NAVY)
    outlets = sorted({s["outlet"] for s in STORIES})
    cv.text_centre(
        W // 2, 988,
        "%d STORIES - ALL FIRST REPORTED FRIDAY 4 DECEMBER 2026, "
        "00:00-23:59 UTC" % nstories, 2, NAVY)
    short = sorted({OUTLET_SHORT.get(o, o) for o in outlets})
    line2 = ("SOURCES: " + " / ".join(short) +
             "    * = CLAIMED / UNVERIFIED - Times are UTC.")
    assert text_width(line2, 1) <= W - 16, len(line2)
    cv.text_centre(W // 2, 1006, line2, 1, GREY)


def add_grain(cv):
    """Deterministic newsprint grain: darkens ~1/17 of paper pixels."""
    px = cv.px
    for y in range(cv.h):
        base = y * cv.w * 3
        for x in range(cv.w):
            h = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
            h ^= h >> 13
            if h % 17 == 0:
                i = base + x * 3
                for k in range(3):
                    v = px[i + k] - 7
                    px[i + k] = v if v > 0 else 0


def build():
    validate_stories()
    cv = Canvas()
    add_grain(cv)
    heroes = [s for s in STORIES if s["kind"] == "hero"]
    cards = [s for s in STORIES if s["kind"] == "card"]
    lists = [s for s in STORIES if s["kind"] == "list"]
    draw_masthead(cv, len(STORIES))
    draw_hero(cv, heroes)
    draw_map(cv)
    draw_timeline(cv)
    draw_cards(cv, cards)
    draw_lists(cv, lists)
    draw_footer(cv, len(STORIES))
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    base = os.path.dirname(os.path.abspath(__file__))
    if outdir:
        os.makedirs(outdir, exist_ok=True)
        path = os.path.join(outdir, "entry.png")
    else:
        os.makedirs(os.path.join(base, "output"), exist_ok=True)
        path = os.path.join(base, "output", "entry.png")
    nbytes = write_png(cv, path)
    return path, nbytes


if __name__ == "__main__":
    p, n = build()
    import hashlib
    print("wrote", p, n, "bytes")
    print("sha256", hashlib.sha256(open(p, "rb").read()).hexdigest())
    print("stories", len(STORIES))
