#!/usr/bin/env python3
"""news26 v5 - THURSDAY 26 NOVEMBER 2026, one day's world news in one image.

Fresh build, stdlib only. 5x7 bitmap font + PNG encoder in-file, no network,
no fonts from disk. Deterministic: two runs produce identical bytes.
Writes /output/entry.png (1024x1024), honouring the OUTPUT env var.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---- palette: bright cream paper, navy + red ----
PAPER = (255, 253, 244)
CARD = (255, 255, 255)
NAVY = (10, 42, 94)
RED = (200, 16, 46)
GOLD = (232, 163, 23)
SKY = (220, 233, 247)
INK = (24, 32, 44)
GREY = (110, 118, 130)
ROW_A = (244, 238, 220)
ROW_B = (255, 253, 244)
DARK = (43, 58, 74)
ORANGE = (232, 110, 20)
FLAME = (245, 158, 11)
BROWN = (122, 82, 42)

# ---- 5x7 bitmap font: each glyph is 7 rows of 5 bits, '#' = on ----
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
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
}


def text_w(s, scale, gap=None):
    """Pixel width of string s at given scale."""
    if gap is None:
        gap = max(1, scale // 2)
    if not s:
        return 0
    return len(s) * (5 * scale + gap) - gap


def _chunk(ctype, data):
    out = ctype + data
    return struct.pack(">I", len(data)) + out + struct.pack(
        ">I", zlib.crc32(out) & 0xFFFFFFFF)


def write_png(path, w, h, px):
    """px: bytearray of w*h*3 RGB. Deterministic: fixed filter 0, level 9."""
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", comp)
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def _idx(self, x, y):
        return (y * self.w + x) * 3

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.hline(cx - dx, cy + dy, 2 * dx + 1, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for dy in range(-ry, ry + 1):
            t = 1 - (dy * dy) / float(ry * ry)
            dx = int(rx * (t ** 0.5)) if t > 0 else 0
            self.hline(cx - dx, cy + dy, 2 * dx + 1, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        # Filled triangle via scanline interpolation.
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        def edge_x(y, p, q):
            if q[1] == p[1]:
                return p[0]
            return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])
        for y in range(ay, cy + 1):
            if y < by:
                xa, xb = edge_x(y, (ax, ay), (bx, by)), edge_x(y, (ax, ay), (cx, cy))
            else:
                xa, xb = edge_x(y, (bx, by), (cx, cy)), edge_x(y, (ax, ay), (cx, cy))
            self.hline(int(min(xa, xb)), y, int(abs(xb - xa)) + 1, c)

    def text(self, s, x, y, scale, color, gap=None):
        """Draw uppercase ASCII text; returns width drawn."""
        if gap is None:
            gap = max(1, scale // 2)
        cx = x
        for ch in s:
            glyph = FONT.get(ch)
            if glyph is None:
                cx += 5 * scale + gap
                continue
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 5 * scale + gap
        return cx - x - (gap if s else 0)

    def text_c(self, s, cx, y, scale, color, gap=None):
        """Centred text."""
        w = text_w(s, scale, gap)
        return self.text(s, cx - w // 2, y, scale, color, gap)


# ---- FEATURES: 4 biggest stories, drawn scenes on top ----
# headline lines are scale-4, max 10 chars each (card inner width 220px).
FEATURES = [
    {
        "scene": "parade",
        "head": ["100TH", "PARADE", "MOVES TO", "SAT 28"],
        "detail": "GUSTS 60-65 MPH",
    },
    {
        "scene": "drone",
        "head": ["DRONE", "STRIKE", "KILLS 2", "IN KUWAIT"],
        "detail": "ITALY SAYS IRANIAN",
    },
    {
        "scene": "summit",
        "head": ["NO DEAL", "ON 1.6TN", "BUDGET OR", "45BN LOAN"],
        "detail": "DE COS TO LEAD ECB",
    },
    {
        "scene": "fire",
        "head": ["TAI PO", "FIRE", "1 YEAR ON", "168 KILLED"],
        "detail": "HONG KONG MOURNS",
    },
]

# ---- LIST STORIES: (line1 scale-4 <=21 chars, line2 scale-3 <=26 chars) ----
# Every number appears once, with one value. Contested claims attributed.
# Order: left column first 12, right column next 12.
STORIES = [
    ("KYIV: 113 DRONES", "87 DOWNED OVERNIGHT"),
    ("GAZA: ABU NADA KILLED", "HAMAS CONFIRMS THE DEATH"),
    ("CONGO: EBOLA SPREADS", "12,021 CASES, 5,904 DEAD"),
    ("NAIROBI: BASE HALTED", "COURT STOPS US-BACKED PLAN"),
    ("SEOUL: RATES UP 3.25%", "BANK OF KOREA HIKES 5-2"),
    ("BANGKOK: BLAST, 9 HURT", "BANGCHAK REFINERY FIRE"),
    ("NEPAL: 3,915 MISSING", "DEATH DECLARATION BEGINS"),
    ("LONDON: NET MIGRATION", "77,000, LOWEST SINCE 1997"),
    ("BISSAU: VOTE DELAYED", "JUNTA RULE TO NOVEMBER 2028"),
    ("MEXICO: SPACE TALKS", "SEEKS US TALKS ON AIRSPACE"),
    ("IBIZA: TANKER SINKS", "1 CREW MEMBER DEAD"),
    ("STOCKHOLM: PM BACKED", "CENTRE BACKS RIGHT-WING PM"),
    ("BRASILIA: NEW FINANCE", "LULA NAMES TRABUCO CHIEF"),
    ("BELGRADE: VOTE 27 DEC", "SERBIA SETS ELECTION DATE"),
    ("PARAMARIBO: 1.6BN GAS", "SURINAME UNVEILS GAS PLAN"),
    ("SANDTON: FIRMS BACKED", "RAMAPHOSA BACKS SMALL FIRMS"),
    ("ERBIL: KURDS PROTEST", "AGAINST BAGHDAD OIL MOVE"),
    ("JERUSALEM: DETENTIONS", "ISRAEL DETAINED 11 IN CITY"),
    ("BAGHDAD: 8 GET LIFE", "FRENCHMEN JAILED OVER IS"),
    ("TASMANIA: HOMES RAZED", "BUSHFIRE RAZES ISLAND HOMES"),
    ("MUMBAI: 18 YEARS ON", "CITY MARKS 26/11 ATTACKS"),
    ("BOGOR: FLOOD TOLL 13", "GOLD MINE FLOOD DEATHS"),
    ("PARIS: ACTOR TO TRIAL", "DEPARDIEU TO STAND TRIAL"),
    ("NAIROBI: RUTO SIGNS 6", "BILLS SIGNED INTO LAW"),
]

REGIONS = "N. AMERICA | S. AMERICA | EUROPE | MIDDLE EAST | AFRICA | ASIA | OCEANIA"


def draw_parade(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + 52, y + 26, 20, CARD)
    cv.circle(x + 74, y + 20, 24, CARD)
    cv.circle(x + 98, y + 28, 18, CARD)
    # wind swooshes
    cv.line(x + 8, y + 58, x + 60, y + 52, NAVY, 3)
    cv.line(x + 14, y + 70, x + 70, y + 64, NAVY, 3)
    cv.line(x + 170, y + 44, x + 222, y + 38, NAVY, 3)
    # parade balloon: big red ellipse + yellow band + strings + basket
    cv.ellipse(x + 150, y + 52, 42, 26, RED)
    cv.ellipse(x + 150, y + 52, 42, 26, RED)
    cv.rect(x + 138, y + 28, 24, 48, GOLD)
    cv.line(x + 132, y + 74, x + 140, y + 88, INK, 2)
    cv.line(x + 168, y + 74, x + 160, y + 88, INK, 2)
    cv.rect(x + 138, y + 88, 24, 10, BROWN)
    cv.rect(x, y + h - 6, w, 6, NAVY)


def draw_drone(cv, x, y, w, h):
    cv.rect(x, y, w, h, DARK)
    cv.circle(x + 40, y + 30, 10, (90, 100, 115))
    cv.circle(x + 190, y + 22, 8, (90, 100, 115))
    # drone: body + 4 rotors
    cx, cy = x + 128, y + 40
    cv.rect(cx - 26, cy - 8, 52, 16, INK)
    cv.rect(cx - 6, cy - 14, 12, 28, INK)
    for dx in (-30, 30):
        cv.hline(cx + dx - 16, cy - 18, 32, CARD, 3)
        cv.circle(cx + dx, cy - 18, 4, CARD)
    # explosion starburst
    ex, ey = x + 128, y + 78
    for ang in range(0, 360, 30):
        import math
        r = 26
        tx = ex + int(r * math.cos(math.radians(ang)))
        ty = ey + int(r * math.sin(math.radians(ang)) * 0.7)
        cv.line(ex, ey, tx, ty, ORANGE, 4)
    cv.circle(ex, ey, 12, FLAME)
    cv.circle(ex, ey, 6, GOLD)
    cv.rect(x, y + h - 6, w, 6, NAVY)


def draw_summit(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    # EU flag on the wall
    cv.rect(x + 88, y + 8, 60, 34, NAVY)
    import math
    for k in range(12):
        a = math.radians(k * 30 - 90)
        cv.circle(x + 118 + int(13 * math.cos(a)),
                  y + 25 + int(11 * math.sin(a)), 2, GOLD)
    # three seated figures behind the table
    for fx, suit in ((52, NAVY), (118, RED), (184, NAVY)):
        cv.circle(fx, y + 56, 11, (232, 190, 160))
        cv.rect(fx - 14, y + 68, 28, 22, suit)
    # table + papers
    cv.rect(x + 8, y + 88, w - 16, 12, BROWN)
    cv.rect(x + 30, y + 80, 34, 8, CARD)
    cv.rect(x + 172, y + 80, 34, 8, CARD)
    cv.rect(x, y + h - 6, w, 6, NAVY)


def draw_fire(cv, x, y, w, h):
    cv.rect(x, y, w, h, DARK)
    # tower block silhouette with lit windows
    cv.rect(x + 78, y + 18, 80, 82, (70, 80, 95))
    for wy in range(26, 92, 14):
        for wx in (90, 112, 134):
            cv.rect(x + wx, y + wy, 10, 8, GOLD)
    # flames at the base
    cv.triangle(x + 88, y + 100, x + 108, y + 58, x + 128, y + 100, ORANGE)
    cv.triangle(x + 112, y + 100, x + 128, y + 66, x + 146, y + 100, RED)
    cv.triangle(x + 112, y + 100, x + 122, y + 80, x + 134, y + 100, FLAME)
    # smoke
    cv.circle(x + 52, y + 26, 12, GREY)
    cv.circle(x + 176, y + 20, 10, GREY)
    cv.rect(x, y + h - 6, w, 6, NAVY)


SCENES = {"parade": draw_parade, "drone": draw_drone,
          "summit": draw_summit, "fire": draw_fire}


def split_head(line):
    """Split a story line1 into (place, rest) at the first ': '."""
    if ": " in line:
        a, b = line.split(": ", 1)
        return a + ":", b
    return line, ""


def draw():
    cv = Canvas(W, H, PAPER)
    # outer frame
    cv.rect(0, 0, W, 8, NAVY)
    cv.rect(0, H - 8, W, 8, NAVY)
    cv.rect(0, 0, 8, H, NAVY)
    cv.rect(W - 8, 0, 8, H, NAVY)

    # ---- masthead ----
    cv.text_c("THURSDAY 26 NOVEMBER 2026", W // 2, 20, 6, NAVY)
    cv.text_c("THE WORLD IN ONE DAY", W // 2, 70, 2, RED)
    cv.hline(24, 96, W - 48, RED, 4)

    # ---- feature cards: 4 across, 240 tall ----
    fy, fh = 108, 240
    cw, gap = 236, 10
    x0 = 24
    for i, feat in enumerate(FEATURES):
        fx = x0 + i * (cw + gap)
        cv.rect(fx, fy, cw, fh, CARD)
        cv.rect(fx, fy, cw, 3, NAVY)
        cv.rect(fx, fy + 3, cw, 3, RED)
        cv.rect(fx, fy, 3, fh, NAVY)
        cv.rect(fx + cw - 3, fy, 3, fh, NAVY)
        cv.rect(fx, fy + fh - 3, cw, 3, NAVY)
        SCENES[feat["scene"]](cv, fx + 6, fy + 10, cw - 12, 92)
        ty = fy + 106
        for ln in feat["head"]:
            cv.text(ln, fx + 10, ty, 4, NAVY, gap=2)
            ty += 29
        cv.text(feat["detail"], fx + 10, fy + fh - 20, 2, RED)

    cv.hline(24, 358, W - 48, RED, 3)

    # ---- story rows: 2 columns x 12, alternating bands ----
    ry, rh = 366, 50
    col_w = 476
    for col in range(2):
        cx = 24 + col * (col_w + 24)
        for r in range(12):
            idx = col * 12 + r
            l1, l2 = STORIES[idx]
            y = ry + r * rh
            cv.rect(cx, y, col_w, rh, ROW_A if r % 2 == 0 else ROW_B)
            place, rest = split_head(l1)
            px = cx + 8
            if rest:
                px += cv.text(place, px, y + 2, 4, RED, gap=2)
                cv.text(" " + rest, px, y + 2, 4, NAVY, gap=2)
            else:
                cv.text(l1, px, y + 2, 4, NAVY, gap=2)
            cv.text(l2, cx + 8, y + 29, 3, INK)

    # ---- footer ----
    total = len(FEATURES) + len(STORIES)
    cv.text_c("%d STORIES | 7 REGIONS | EVERY ITEM REPORTED ON 26 NOVEMBER 2026"
              % total, W // 2, 972, 2, NAVY)
    cv.text_c("SOURCES: REUTERS, AP, AFP, BBC, AL JAZEERA, WSJ",
              W // 2, 988, 2, GREY)
    return cv


def main():
    out = os.environ.get("OUTPUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    cv = draw()
    write_png(out, W, H, cv.px)
    print("wrote", out, len(FEATURES) + len(STORIES), "stories")


if __name__ == "__main__":
    main()
