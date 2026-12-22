"""Build Alphabesh: the normal alphabet drawn in the style of Aurebesh.

Usage: python build_alphabesh.py [--bold] OUTPUT.ttf   (needs fontTools)

All shapes are drawn here; nothing is copied from the Aurebesh font. Only its
proportions are matched, so both fonts sit together on a line: small letters
are 614 units tall with 123-unit strokes, and capitals are the same shapes at
1.1x, reaching 20 units below the baseline.

The bold is the same drawing with every edge pushed outwards, then squeezed
back to the same height. Letters whose gaps would close are drawn with wider
gaps first.
"""
import math
import sys
import unicodedata

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

UPM, H, T = 1024, 614, 123
h = T / 2
TOP, MID, BOT = H - h, H / 2, h  # stroke centre lines
CAP = 1.1
CUT = 34  # how far slanted stroke ends lean
BOLD = (28, 14)  # how far the bold pushes edges out: sideways, up and down
BOLD_MARKS = (15, 9)  # the same for punctuation and symbols


def area(p):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2


def outer(p):
    return p if area(p) < 0 else p[::-1]


def hole(p):
    return p if area(p) > 0 else p[::-1]


def _offset(pts, d, closed):
    n, out = len(pts), []
    for i, (x, y) in enumerate(pts):
        dirs = []
        for a, b in (((i - 1) % n, i), (i, (i + 1) % n)):
            if not closed and (b == 0 or a == n - 1):
                continue
            dx, dy = pts[b][0] - pts[a][0], pts[b][1] - pts[a][1]
            l = math.hypot(dx, dy)
            dirs.append((-dy / l, dx / l))
        nx, ny = sum(v[0] for v in dirs) / len(dirs), sum(v[1] for v in dirs) / len(dirs)
        k = d / (nx * nx + ny * ny)
        out.append((x + nx * k, y + ny * k))
    return out


def S(pts, start=0, end=0):
    """Open stroke. start/end slant that end (positive: left side is longer)."""
    l, r = _offset(pts, h, False), _offset(pts, -h, False)

    def shift(p, a, b, s):
        n = math.hypot(b[0] - a[0], b[1] - a[1])
        return (p[0] + (b[0] - a[0]) / n * s, p[1] + (b[1] - a[1]) / n * s)

    l[0], r[0] = shift(l[0], pts[1], pts[0], start), shift(r[0], pts[1], pts[0], -start)
    l[-1], r[-1] = shift(l[-1], pts[-2], pts[-1], end), shift(r[-1], pts[-2], pts[-1], -end)
    return [outer(l + r[::-1])]


def C(pts):
    """Closed stroke."""
    a, b = _offset(pts, h, True), _offset(pts, -h, True)
    if abs(area(a)) < abs(area(b)):
        a, b = b, a
    return [outer(a), hole(b)]


def P(*pts):
    return [outer(list(pts))]


def R(x0, y0, x1, y1):
    return P((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def D(xb, yb, xt, yt, t=T):
    """Diagonal of thickness t with flat, horizontal ends; x is the left edge."""
    w = t * math.hypot(1, (xt - xb) / (yt - yb))
    return P((xb, yb), (xb + w, yb), (xt + w, yt), (xt, yt))


def dw(dx, dy, t=T):
    return t * math.hypot(1, dx / dy)


def thicken(cs, ex, ey):
    """Push every edge out by ex sideways and ey up and down."""
    k = ex / ey
    return [[(x, y / k) for x, y in _offset([(x, y * k) for x, y in p], ex, True)] for p in cs]


def embolden(cs, w, grow=BOLD):
    """Bold version of a shape: same height, same space on both sides."""
    ex, ey = grow
    k = H / (H + 2 * ey)
    new = thicken(cs, ex, ey)
    lo, hi = (lambda v: (min(v), max(v)))([x for p in cs for x, y in p])
    nlo, nhi = (lambda v: (min(v), max(v)))([x for p in new for x, y in p])
    return [[(x - nlo + lo, (y + ey) * k) for x, y in p] for p in new], w + (nhi - nlo) - (hi - lo)


def octagon(w, c, y0=BOT, y1=TOP):
    l, r = h, w - h
    return [(l + c, y0), (r - c, y0), (r, y0 + c), (r, y1 - c), (r - c, y1), (l + c, y1), (l, y1 - c), (l, y0 + c)]


def letters(bold=False):
    g = {}
    c = 105
    gap = 2 * BOLD[0] if bold else 0  # gaps that must survive the bold
    # A: flat-topped, like an Aurebesh trapezoid
    w, top = 640, 176
    a = (w - top) / 2
    lw = dw(a, H)
    g["A"] = (P((0, 0), (lw, 0), (w / 2, H - 104), (w - lw, 0), (w, 0), (w - a, H), (a, H)) + (R(150, 96, w - 150, 196) if bold else R(w / 2 - 84, 60, w / 2 + 84, 172)), w)
    w = 540
    g["B"] = (P((0, 0), (w - 100, 0), (w, 100), (w, 235), (w - 66, MID + 4), (w - 24, 372), (w - 24, H - 92), (w - 116, H), (0, H))
              + [hole([(T, 112), (w - 148, 112), (w - T, 137), (w - T, 217), (w - 160, 254), (T, 254)]),
                 hole([(T, 362), (w - 178, 362), (w - T - 24, 392), (w - T - 24, H - 134), (w - 166, H - 112), (T, H - 112)])], w)
    w = 530
    g["C"] = (S([(w - 10, TOP), (h + c, TOP), (h, TOP - c), (h, BOT + c), (h + c, BOT), (w - 10, BOT)], start=CUT, end=CUT), w + 14)
    w = 570
    g["D"] = (C([(h, BOT), (w - h - 150, BOT), (w - h, BOT + 150), (w - h, TOP - 150), (w - h - 150, TOP), (h, TOP)]), w)
    w = 500
    g["E"] = (S([(w - 10, TOP), (h, TOP), (h, BOT), (w - 10, BOT)], start=CUT, end=CUT) + R(T + 56 + gap * .8, MID - 56 + gap / 7, w - 50, MID + 56 - gap / 7), w + 14)
    g["F"] = (S([(w - 10, TOP), (h, TOP), (h, 0)], start=CUT) + R(T + 56 + gap * .8, MID - 76, w - 60, MID + 40 - gap / 4), w + 14)
    w = 570
    g["G"] = (S([(w - 30, TOP), (h + c, TOP), (h, TOP - c), (h, BOT + c), (h + c, BOT), (w - h, BOT), (w - h, MID + 20), (w - 280, MID + 20)], start=CUT, end=-CUT), w)
    w = 560
    g["H"] = (R(0, 0, T, H) + R(w - T, 0, w, H) + R(T - 5, MID - h, w - T + 5, MID + h), w)
    g["I"] = (R(0, 0, T, H), T)
    w = 470
    g["J"] = (S([(w - h, H), (w - h, BOT + c), (w - h - c, BOT), (h + c - 20, BOT), (h, BOT + c - 20), (h, 236)], end=0), w)
    # K: arms kept apart from the stem, like the Aurebesh A
    w = 580 + gap * .8
    g["K"] = (R(0, 0, T, H) + P((T + 46 + gap * .8, MID), (w - 150, H), (w, H), (w - 246, MID), (w, 0), (w - 150, 0)), w)
    w = 470
    g["L"] = (S([(h, H), (h, BOT), (w - 10, BOT)], end=CUT), w + 14)
    w = 700
    m = w / 2
    g["M"] = (P((0, 0), (T, 0), (T, H - 214), (m - 52, 150), (m + 52, 150), (w - T, H - 214), (w - T, 0), (w, 0), (w, H), (w - 128, H), (m, 306), (128, H), (0, H)), w)
    w = 590
    g["N"] = (P((0, 0), (T, 0), (T, H - 196), (w - 136, 0), (w, 0), (w, H), (w - T, H), (w - T, 196), (136, H), (0, H)), w)
    w = 610
    g["O"] = (C(octagon(w, c)), w)
    w = 530
    g["P"] = (P((0, 0), (T, 0), (T, 178), (w - 110, 178), (w, 288), (w, H - 110), (w - 110, H), (0, H))
              + [hole([(T, 294), (w - 158, 294), (w - T, 329), (w - T, H - 153), (w - 158, H - 116), (T, H - 116)])], w)
    w = 610
    g["Q"] = (S([(w - h - c, BOT), (h + c, BOT), (h, BOT + c), (h, TOP - c), (h + c, TOP), (w - h - c, TOP), (w - h, TOP - c), (w - h, 190)]) + P((w - 300, 250), (w - 150, 250), (w + 40, 0), (w - 110, 0)) + R(w - 180, 0, w - 90, T), w + 40)
    if bold:  # closed ring: the slit beside the tail would clog
        g["Q"] = (C(octagon(w, c)) + P((w - 270, 210), (w - 150, 210), (w + 40, 0), (w - 150, 0)), w + 40)
    w = 550
    g["R"] = (P((0, 0), (T, 0), (T, 188), (w - 290, 188), (w - 152, 0), (w, 0), (w - 142, 194), (w - 106, 194), (w - 14, 290), (w - 14, H - 106), (w - 120, H), (0, H))
              + [hole([(T, 304), (w - 162, 304), (w - T - 14, 332), (w - T - 14, H - 147), (w - 168, H - 116), (T, H - 116)])], w)
    w = 530
    b = 84
    g["S"] = (S([(w - 24, TOP), (h + b, TOP), (h, TOP - b), (h, MID + b - 6), (h + b - 6, MID), (w - h - b + 6, MID), (w - h, MID - b + 6), (w - h, BOT + b), (w - h - b, BOT), (24, BOT)], start=CUT, end=CUT), w)
    w = 560
    g["T"] = (P((0, H - T), (w - 48, H - T), (w, H), (48, H)) + R(w / 2 - h, 0, w / 2 + h, H - 10), w)
    w = 570
    g["U"] = (S([(h, H), (h, BOT + c), (h + c, BOT), (w - h - c, BOT), (w - h, BOT + c), (w - h, H)]), w)
    w, bot = 640, 176
    a = (w - bot) / 2
    lw = dw(a, H)
    g["V"] = (P((a, 0), (w - a, 0), (w, H), (w - lw, H), (w / 2, 128), (lw, H), (0, H)), w)
    w = 860
    f = 164  # foot width
    a = 148
    lw = dw(a, H)
    m = w / 2
    g["W"] = (P((a, 0), (a + f, 0), (m, 330), (w - a - f, 0), (w - a, 0), (w, H), (w - lw, H), (w - a - f / 2, 150), (m + 62, H - 60), (m - 62, H - 60), (a + f / 2, 150), (lw, H), (0, H)), w)
    w = 600
    e = dw(420, H)
    g["X"] = (P((0, 0), (e, 0), (w / 2, 212), (w - e, 0), (w, 0), (w / 2 + e / 2 + 2, MID), (w, H), (w - e, H), (w / 2, H - 212), (e, H), (0, H), (w / 2 - e / 2 - 2, MID)), w)
    # Y: a square lowercase y, because a forked Y looks like the Aurebesh V
    w, b = 560, 90
    g["Y"] = (S([(h, H), (h, 300 + b), (h + b, 300), (w - h, 300)]) + S([(w - h, H), (w - h, BOT + b), (w - h - b, BOT), (60, BOT)], end=CUT), w)
    w = 540
    g["Z"] = (P((0, 0), (w - 34, 0), (w, T), (190, T), (w, H - 110), (w, H), (34, H), (0, H - T), (350, H - T), (0, 110)), w)
    return g


def figures(bold=False):
    g = {}
    dot = 28 if bold else 46  # half the width of the dot in the zero
    w, c, b = 520, 105, 84
    g["0"] = (C(octagon(w, c)) + R(w / 2 - dot, MID - 60, w / 2 + dot, MID + 60), w)
    g["1"] = (P((150, 0), (150 + T, 0), (150 + T, H), (150, H), (0, H - 150), (0, H - 290), (150, H - 156)), 150 + T)
    g["2"] = (S([(24, TOP), (w - h - b, TOP), (w - h, TOP - b), (w - h, MID + b - 6), (w - h - b + 6, MID), (h + b - 6, MID), (h, MID - b + 6), (h, BOT), (w - 24, BOT)], start=-CUT, end=CUT), w)
    g["3"] = (S([(24, TOP), (w - h - b, TOP), (w - h, TOP - b), (w - h, BOT + b), (w - h - b, BOT), (24, BOT)], start=-CUT, end=-CUT) + R(110, MID - 58, w - T + 5, MID + 58), w)
    g["4"] = (S([(h, H), (h, 230), (w, 230)]) + R(w - T - 50, 0, w - 50, H), w)
    g["5"] = (S([(w - 24, TOP), (h, TOP), (h, MID + 30), (w - h - b, MID + 30), (w - h, MID + 30 - b), (w - h, BOT + b), (w - h - b, BOT), (24, BOT)], start=CUT, end=CUT), w)
    g["6"] = (S([(w - 40, TOP), (h + b, TOP), (h, TOP - b), (h, BOT + 60)], start=CUT) + C(octagon(w, 72, BOT, MID + 34)), w)
    g["7"] = (P((0, H - T), (w - 150, H - T), (110, 0), (110 + 148, 0), (w, H - T + 20), (w, H), (34, H)), w)
    g["8"] = (C(octagon(w - 40, 70, MID, TOP)) and [[(x + 20, y) for x, y in p] for p in C(octagon(w - 40, 70, MID, TOP))] + C(octagon(w, 76, BOT, MID)), w)
    g["9"] = (S([(40, BOT), (w - h - b, BOT), (w - h, BOT + b), (w - h, TOP - 60)], start=CUT) + C(octagon(w, 72, MID - 34, TOP)), w)
    return g


def move(cs, dx=0, dy=0):
    return [[(x + dx, y + dy) for x, y in p] for p in cs]


def punctuation(bold=False):
    g = {}
    q2 = 195 if bold else 168  # distance between the halves of a double quote
    dot = R(0, 0, T, T)
    tail = P((0, T), (T, T), (T, 20), (50, -92), (0, -92))
    q = P((0, H), (108, H), (108, H - 130), (52, H - 226), (0, H - 226))  # closing quote
    qo = P((108, H - 226), (0, H - 226), (0, H - 96), (56, H), (108, H))
    g["."], g[","] = (dot, T), (tail, T)
    g[":"] = (dot + move(dot, dy=330), T)
    g[";"] = (tail + move(dot, dy=330), T)
    g["\u2026"] = (dot + move(dot, 230) + move(dot, 460), 460 + T)
    g["\u00b7"] = g["\u2022"] = (move(dot, dy=MID - h), T)
    bang = P((0, H), (T, H), (T - 14, 200), (14, 200))
    g["!"] = (dot + bang, T)
    g["\u00a1"] = ([outer([(x, H - y) for x, y in p]) for p in g["!"][0]], T)
    w, b = 450, 84
    ask = S([(20, TOP), (w - h - b, TOP), (w - h, TOP - b), (w - h, 388), (w / 2 - 20, 262), (w / 2 - 20, 186)], start=-CUT)
    g["?"] = (ask + move(dot, w / 2 - 20 - h), w)
    g["\u00bf"] = ([outer([(w - x, H - y) for x, y in p]) for p in g["?"][0]], w)
    g["'"] = (P((0, H), (108, H), (92, H - 226), (16, H - 226)), 108)
    g['"'] = (g["'"][0] + move(g["'"][0], q2), q2 + 108)
    g["\u2019"], g["\u2018"] = (q, 108), (qo, 108)
    g["\u201d"], g["\u201c"] = (q + move(q, q2), q2 + 108), (qo + move(qo, q2), q2 + 108)
    g["\u201a"], g["\u201e"] = (tail, T), (tail + move(tail, 183), 183 + T)
    g["-"] = g["\u2010"] = g["\u2011"] = g["\u00ad"] = (R(0, MID - 56, 300, MID + 56), 300)
    g["\u2013"], g["\u2014"] = (R(0, MID - 56, 512, MID + 56), 512), (R(0, MID - 56, 900, MID + 56), 900)
    g["\u2212"] = (R(0, MID - 56, 440, MID + 56), 440)
    g["_"] = (R(0, -150, 512, -50), 512)
    par = S([(200, H + 60), (h, H - 90), (h, 90), (200, -60)])
    mir = lambda cs, w: [outer([(w - x, y) for x, y in p]) for p in cs]
    g["("], g[")"] = (par, 230), (mir(par, 230), 230)
    br = S([(230, H + 10), (h, H + 10), (h, -10), (230, -10)])
    g["["], g["]"] = (br, 230), (mir(br, 230), 230)
    cu = S([(270, H + 10), (h + 60, H + 10), (h + 60, MID), ]) + S([(h + 60, MID), (h + 60, -10), (270, -10)]) + R(0, MID - 50, 100, MID + 50)
    g["{"], g["}"] = (cu, 270), (mir(cu, 270), 270)
    g["|"] = (R(0, -100, 110, H + 80), 110)
    g["/"] = (D(0, -40, 260, H + 40, 110), 260 + dw(260, H + 80, 110))
    g["\\"] = (D(260, -40, 0, H + 40, 110), g["/"][1])
    w = 440
    g["+"] = (R(0, MID - 56, w, MID + 56) + R(w / 2 - 56, MID - w / 2, w / 2 + 56, MID + w / 2), w)
    g["="] = (R(0, MID + 46, w, MID + 156) + R(0, MID - 156, w, MID - 46), w)
    g["\u00d7"] = ([outer([(w / 2 + (x - w / 2 - (y - MID)) * .7071, MID + (x - w / 2 + (y - MID)) * .7071) for x, y in p]) for p in g["+"][0]], w)
    g["\u00f7"] = (R(0, MID - 50, w, MID + 50) + R(w / 2 - 56, MID + 100, w / 2 + 56, MID + 212) + R(w / 2 - 56, MID - 212, w / 2 + 56, MID - 100), w)
    lt = S([(w - 20, MID + 210), (90, MID), (w - 20, MID - 210)])
    g["<"], g[">"] = (lt, w), (mir(lt, w), w)
    gu = P((180, 90), (0, MID), (180, H - 90), (300, H - 90), (128, MID), (300, 90))
    g["\u2039"], g["\u203a"] = (gu, 300), (mir(gu, 300), 300)
    g["\u00ab"], g["\u00bb"] = (gu + move(gu, 220), 520), (mir(gu + move(gu, 220), 520), 520)
    w = 300
    g["*"] = (R(w / 2 - 48, H - 300, w / 2 + 48, H) + P((0, H - 200), (48, H - 270), (w, H - 100), (w - 48, H - 30)) + P((0, H - 100), (48, H - 30), (w, H - 200), (w - 48, H - 270)), w)
    deg = [(48, H - 230), (212, H - 230), (212, H), (48, H)]
    g["\u00b0"] = (P((0, H - 190), (50, H - 240), (190, H - 240), (240, H - 190), (240, H - 50), (190, H), (50, H), (0, H - 50))
                   + [hole([(80, H - 160), (160, H - 160), (160, H - 80), (80, H - 80)])], 240)
    w = 600
    g["#"] = (D(90, 0, 170, H, 100) + D(330, 0, 410, H, 100) + R(0, 140, w - 20, 240) + R(20, H - 240, w, H - 140), w)
    sq = P((0, 0), (250, 0), (250, 270), (0, 270)) + [hole([(85, 85), (165, 85), (165, 185), (85, 185)])]
    g["%"] = (move(sq, 0, H - 270) + move(sq, 430, 0) + D(180, 0, 400, H, 95), 680)
    s, sw = letters()["S"]
    g["$"] = (s + R(sw / 2 - 46, H - 10, sw / 2 + 46, H + 80) + R(sw / 2 - 46, -80, sw / 2 + 46, 10), sw)
    w = 640
    g["&"] = (S([(w - 94, 40), (150, H - 200), (150, H - 110), (199, TOP), (330, TOP), (380, H - 112), (380, H - 190), (h, 214), (h, 130), (130, BOT), (330, BOT), (w - 80, 300)]), w)
    w = 720
    g["@"] = (S([(w - 120, BOT), (h + 105, BOT), (h, BOT + 105), (h, TOP - 105), (h + 105, TOP), (w - h - 105, TOP), (w - h, TOP - 105), (w - h, 214), (w - 300, 214)]) + P((250, 160), (450, 160), (450, H - 190), (250, H - 190)) + [hole([(340, 245), (375, 245), (375, H - 275), (340, H - 275)])], w)
    w = 560
    g["\u00a3"] = (S([(w - 30, H - 130), (w - 100, TOP), (270, TOP), (190, TOP - 80), (190, BOT), ]) + R(0, 0, w, T) + R(40, MID - 50, 400, MID + 50), w)
    c = letters()["C"]
    g["\u20ac"] = (move(c[0], 70) + R(0, MID + 26, 420, MID + 112) + R(0, MID - 112, 420, MID - 26), c[1] + 70)
    return g


# Accents: centred on x=0, sitting on y=0, at most 110 tall
ACCENTS = {
    0x300: P((-110, 112), (0, 112), (80, 0), (-10, 0)),
    0x301: P((110, 112), (0, 112), (-80, 0), (10, 0)),
    0x302: P((-150, 0), (-50, 112), (50, 112), (150, 0), (50, 0), (0, 52), (-50, 0)),
    0x30c: P((-150, 112), (-50, 0), (50, 0), (150, 112), (50, 112), (0, 60), (-50, 112)),
    0x303: P((-160, 0), (-160, 100), (-10, 100), (60, 70), (75, 112), (160, 112), (160, 12), (10, 12), (-60, 42), (-75, 0)),
    0x308: R(-150, 0, -45, 105) + R(45, 0, 150, 105),
    0x304: R(-150, 10, 150, 95),
    0x306: P((-150, 112), (-150, 50), (-90, 0), (90, 0), (150, 50), (150, 112), (65, 112), (65, 74), (-65, 74), (-65, 112)),
    0x307: R(-55, 0, 55, 108),
    0x30a: P((-85, 0), (85, 0), (85, 125), (-85, 125)) + [hole([(-30, 40), (30, 40), (30, 85), (-30, 85)])],
    0x30b: P((0, 112), (-90, 112), (-140, 0), (-60, 0)) + P((150, 112), (60, 112), (10, 0), (90, 0)),
}
BELOW = {
    0x327: P((-45, 10), (50, 10), (50, -50), (90, -90), (50, -160), (-90, -160), (-90, -95), (-5, -95), (-45, -50)),
    0x328: P((-20, 10), (80, 10), (20, -80), (90, -80), (90, -160), (-40, -160), (-80, -110)),
    0x326: P((-45, -40), (60, -40), (10, -170), (-70, -170)),
}


def build(path, bold=False):
    glyphs, cmap = {".notdef": (C([(h, BOT), (400, BOT), (400, TOP), (h, TOP)]), 460, 41)}, {}

    def add(cp, contours, width, side):
        name = f"uni{cp:04X}"
        glyphs[name] = (contours, width, side)
        cmap[cp] = name

    plain = letters(bold)
    fat = embolden if bold else (lambda cs, w, grow=None: (cs, w))
    base = {ch: fat(*v) for ch, v in plain.items()}
    accents, below = ACCENTS, BELOW
    if bold:
        accents = {m: move(thicken(cs, 14, 5), 0, 5) for m, cs in ACCENTS.items()}
        below = {m: thicken(cs, 14, 5) for m, cs in BELOW.items()}
    big = lambda cs: [[(x * CAP, y * CAP - 20) for x, y in p] for p in cs]
    # Tight sides where the shape is open or slanted, wider next to a straight stem
    tight = set("ATVWXYZJ")
    side = lambda ch: 34 if ch in tight else 52

    def letter(cp, ch, upper, marks=()):
        cs, w = base[ch]
        cs = [list(p) for p in cs]
        for m in marks:
            if m in ACCENTS:
                cs += move(accents[m], w / 2, H + 40)
            else:
                cs += move(below[m], w / 2)
        if upper:
            if marks and any(m in ACCENTS for m in marks):
                k = big(base[ch][0])
                for m in marks:
                    k += move(accents[m], w * CAP / 2, 685) if m in ACCENTS else move(below[m], w * CAP / 2, -20)
                cs = k
            else:
                cs = big(cs)
            w *= CAP
        add(cp, cs, w, side(ch))

    for ch in base:
        letter(ord(ch), ch, True)
        letter(ord(ch.lower()), ch, False)
    for cp in list(range(0xC0, 0x180)) + [0x218, 0x219, 0x21A, 0x21B]:
        ch = chr(cp)
        d = unicodedata.normalize("NFD", ch)
        if len(d) > 1 and d[0].isascii() and all(ord(m) in ACCENTS or ord(m) in BELOW for m in d[1:]):
            letter(cp, d[0].upper(), d[0].isupper(), [ord(m) for m in d[1:]])
    add(0x131, base["I"][0], base["I"][1], side("I"))

    def special(up, low, cs, w):
        cs, w = fat(cs, w)
        add(low, cs, w, 45)
        if up:
            add(up, big(cs), w * CAP, 45)

    a, e, o = plain["A"], plain["E"], plain["O"]
    special(0xC6, 0xE6, P((0, 0), (dw(232, H), 0), (232 + dw(232, H), H), (232, H)) + R(170, 110, 440, 226) + move(e[0], 370), 370 + e[1])
    special(0x152, 0x153, S([(560, TOP), (h + 105, TOP), (h, TOP - 105), (h, BOT + 105), (h + 105, BOT), (560, BOT)]) + move(e[0], 440), 440 + e[1])
    special(0xD8, 0xF8, o[0] + D(60, -30, 460, H + 30, 80), o[1])
    special(0xD0, 0xF0, move(plain["D"][0], 40) + R(0, MID - 50, 320, MID + 50), plain["D"][1] + 40)
    special(0x141, 0x142, move(plain["L"][0], 60) + P((0, 210), (0, 310), (320, 420), (320, 320)), plain["L"][1] + 60)
    special(0xDE, 0xFE, R(0, 0, T, H) + move(C([(h, 150), (400, 150), (460, 210), (460, 404), (400, 464), (h, 464)]), 0), 522)
    s, sp = plain["S"], 130 if bold else 60
    special(0x1E9E, 0xDF, s[0] + move(s[0], s[1] + sp), 2 * s[1] + sp)

    for cp, parts in ((0xFB00, "FF"), (0xFB01, "FI"), (0xFB02, "FL"), (0xFB03, "FFI"), (0xFB04, "FFL")):
        cs, x = [], 0
        for ch in parts:
            cs += move(base[ch][0], x)
            x += base[ch][1] + 2 * side(ch)
        add(cp, cs, x - 2 * side(parts[-1]), 52)

    for ch, v in figures(bold).items():
        add(ord(ch), *fat(*v), 50)
    for ch, v in punctuation(bold).items():
        add(ord(ch), *fat(*v, BOLD_MARKS), 50)
    for cp, w in ((0x20, 420), (0xA0, 420), (0x2002, 512), (0x2003, 1024), (0x2009, 210), (0x200A, 100), (0x202F, 210), (0x200B, 0)):
        add(cp, [], w, 0)

    pens, metrics = {}, {}
    for name, (cs, w, sb) in glyphs.items():
        pen = TTGlyphPen(None)
        for p in cs:
            q = [(round(x + sb), round(y)) for x, y in p]
            q = [v for i, v in enumerate(q) if v != q[i - 1]]
            pen.moveTo(q[0])
            for v in q[1:]:
                pen.lineTo(v)
            pen.closePath()
        gl = pen.glyph()
        if cs:
            gl.flags[0] |= 0x40  # contours overlap
        pens[name] = gl
        metrics[name] = [round(w + 2 * sb), 0]

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(pens)
    for name in metrics:
        gl = fb.font["glyf"][name]
        metrics[name][1] = gl.xMin if gl.numberOfContours else 0
    fb.setupHorizontalMetrics({k: tuple(v) for k, v in metrics.items()})
    fb.setupHorizontalHeader(ascent=799, descent=-215, lineGap=102)
    style = "Bold" if bold else "Regular"
    fb.setupNameTable({"familyName": "Alphabesh", "styleName": style, "fullName": f"Alphabesh {style}", "psName": f"Alphabesh-{style}",
                       "uniqueFontIdentifier": "Alphabesh Bold 1.1" if bold else "Alphabesh 1.1", "version": "Version 1.1",
                       "copyright": "Copyright (c) 2026, bajosoto (https://github.com/bajosoto/alphabesh)",
                       "description": "The normal alphabet drawn in the style of Aurebesh.",
                       "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
                                             "This license is available with a FAQ at: https://openfontlicense.org",
                       "licenseInfoURL": "https://openfontlicense.org"})
    fb.setupOS2(sTypoAscender=799, sTypoDescender=-215, sTypoLineGap=102, usWinAscent=830, usWinDescent=215,
                sxHeight=H, sCapHeight=655, usWeightClass=700 if bold else 400, fsSelection=0x20 if bold else 0x40)
    fb.font["head"].macStyle = 1 if bold else 0
    fb.setupPost()
    fb.save(path)
    print(f"{path}: {len(cmap)} characters")


if __name__ == "__main__":
    build(sys.argv[-1], bold="--bold" in sys.argv[1:-1])
