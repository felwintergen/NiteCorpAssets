"""Glyph drawings for the NiteCorp badge-style title serif (original, no outside font data).
Sturdy engraved capitals: upright strokes heavy, level strokes lighter, every stroke end a bracketed wedge serif."""
import math
from fktool.draw import *
import fktool.draw as _draw

_sell0 = _draw.sell
def sell(cx, cy, rx, ry, a0, a1, p=2.3, n=72):
    """(1.500, Chief 2026-12-20: "fix rough curves") every oval and arc is drawn with a point every 1.5 units or closer, not
    72 or 120 points round a whole letter, so no flat facets show on round letters"""
    n = max(n, int(abs(a1 - a0) / 360 * math.pi * (abs(rx) + abs(ry)) / 1.5) + 1)
    return _sell0(cx, cy, rx, ry, a0, a1, p, n)
_draw.sell = sell                                                   # the kit's own helpers (disc ...) use it too, for this font only

CAP, XH, ASC, DESC = 700, 500, 740, -210
TC, HL, THIN = 118, 60, 76          # capitals: stem, level line, light stem / diagonal
T, hl, thin = 106, 55, 68           # lowercase
S, SH, TIP = 42, 80, 14             # wedge serif: reach, bracket height, blunt tip
s_, sh_ = 38, 70                    # lowercase serif
OS = 0                              # round letters sit exactly on the lines, like the flat ones
BL = 100                            # arm beak length
FAR = 2000

# ------------------------------------------------------------------ parts
def stem(g, x, y0=0, y1=CAP, w=TC, foot='lr', head='lr', S=S, SH=SH):
    g.rect(x, y0, x + w, y1)
    if foot: g.add(wedge(x, x + w, y0, True, S if 'l' in foot else 0, S if 'r' in foot else 0, SH))
    if head: g.add(wedge(x, x + w, y1, False, S if 'l' in head else 0, S if 'r' in head else 0, SH))
    return g

def lstem(g, x, y0=0, y1=XH, foot='lr', head='l', w=T): return stem(g, x, y0, y1, w, foot, head, s_, sh_)

def armR(g, x, y0, y1, dn=0, up=0, h=BL):      # beak on the right end of a level arm
    return g.add(swap(wedge(y0, y1, x, False, dn, up, h)))
def armL(g, x, y0, y1, dn=0, up=0, h=BL):
    return g.add(swap(wedge(y0, y1, x, True, dn, up, h)))

def ring(g, cx, cy, rx, ry, tl, tr, ty, p=2.3):
    g.add(sell(cx, cy, rx, ry, 0, 360, p, 120))
    g.cut(sell(cx + (tl - tr) / 2, cy, rx - (tl + tr) / 2, ry - ty, 0, 360, p, 120))
    return (cx + (tl - tr) / 2, cy, rx - (tl + tr) / 2, ry - ty)

def bowl(g, xs, xi, xa, xm, y0, y1, tk, hl_):
    """right-hand bowl on a stem: level lines from xs, the curve starts at xa and reaches xm; xi = the stem's right edge"""
    cy = (y0 + y1) / 2; ry = (y1 - y0) / 2
    g.add([(xs, y0), (xa, y0)] + sell(xa, cy, xm - xa, ry, -90, 90) + [(xa, y1), (xs, y1)])
    g.cut([(xi, y0 + hl_), (xa, y0 + hl_)] + sell(xa, cy, xm - tk - xa, ry - hl_, -90, 90) + [(xa, y1 - hl_), (xi, y1 - hl_)])

def diag(g, x0, y0, x1, y1, wh):
    """a slanted stroke: left edge from (x0, y0) to (x1, y1), level width wh"""
    return g.add([(x0, y0), (x0 + wh, y0), (x1 + wh, y1), (x1, y1)])

def hw(w, dx, dy): return w * math.hypot(dx, dy) / abs(dy)      # level width of a slanted stroke of weight w

def vee(g, x0, W, k, tkL, tkR, y0, y1, heads=True, S=S, SH=SH, hl_='lr', hr_='lr'):
    """two strokes from the top corners (x0, y1) and (x0+W, y1) meeting at the bottom middle (flat 2k wide) at y0"""
    cx = x0 + W / 2; H = y1 - y0
    dl = cx - k - x0
    wl = hw(tkL, dl, H); wr = hw(tkR, dl, H)
    Lo = ((x0, y1), (cx - k, y0)); Ro = ((x0 + W, y1), (cx + k, y0))
    left = [(x0, y1), (x0 + wl, y1), (cx - k + wl, y0), (cx - k, y0)]
    right = [(x0 + W - wr, y1), (x0 + W, y1), (cx + k, y0), (cx + k - wr, y0)]
    g.add(left_of(left, Ro[1], Ro[0])); g.add(left_of(right, Lo[0], Lo[1]))
    if heads:
        if hl_: g.add(wedge(x0, x0 + wl, y1, False, S if 'l' in hl_ else 0, S if 'r' in hl_ else 0, SH, sl=-dl / H))
        if hr_: g.add(wedge(x0 + W - wr, x0 + W, y1, False, S if 'l' in hr_ else 0, S if 'r' in hr_ else 0, SH, sl=dl / H))
    return wl, wr

def beak_top(g, outer, inner, xc, dn, back=72, p=2.3):
    """serif on the top arm of a round letter cut at xc: drops dn below the arm, joins the inside curve back to the left"""
    yo = sell_y(*outer, xc, 1, p); yi = sell_y(*inner, xc, 1, p)
    xj = xc - back; yj = sell_y(*inner, xj, 1, p)
    tipp = (xc - TIP, yi - dn)
    g.add([(xc, yo - 1), (xc, yi - dn), tipp] + qbez(tipp, (xc - TIP - 8, yj - 10), (xj, yj))[1:] + [(xj, yj + 14), (xc - 10, yo - 1)])

def beak_bot(g, outer, inner, xc, up, back=60, p=2.3):
    yo = sell_y(*outer, xc, -1, p); yi = sell_y(*inner, xc, -1, p)
    xj = xc - back; yj = sell_y(*inner, xj, -1, p)
    tipp = (xc - TIP, yi + up)
    g.add([(xc, yo + 1), (xc, yi + up), tipp] + qbez(tipp, (xc - TIP - 8, yj + 10), (xj, yj))[1:] + [(xj, yj - 14), (xc - 10, yo + 1)])

def ess(g, W, H, tk, hl_, fl):
    """the S: one stroke, light over the top and bottom, heavy through the middle, flared ends"""
    top, bot = H - hl_ / 2 + OS, hl_ / 2 - OS
    k = H / 700.0
    pts = [(W * .905, H * .775, fl), (W * .78, H * .915, hl_ + 14), (W * .515, top, hl_), (W * .235, H * .915, hl_ + 16),
           (tk * .47 + 6, H * .745, tk * .86), (W * .26, H * .60, tk * .98), (W * .5, H * .5, tk + 6), (W * .74, H * .40, tk * .98),
           (W - tk * .47 - 2, H * .258, tk * .88), (W * .77, H * .088, hl_ + 16), (W * .485, bot, hl_), (W * .215, H * .082, hl_ + 14),
           (W * .085, H * .235, fl + 4)]
    stroke(g, pts, 300)
    return g



# ------------------------------------------------------------------ capitals
def cA():
    g = G(); W = 640; cx = W / 2; k = 54
    wl = hw(THIN, cx - k, CAP); wr = hw(TC + 2, cx - k, CAP)
    left = [(0, 0), (wl, 0), (cx - k + wl, CAP), (cx - k, CAP)]
    right = [(W - wr, 0), (W, 0), (cx + k, CAP), (cx + k - wr, CAP)]
    g.add(left_of(left, (W, 0), (cx + k, CAP))); g.add(left_of(right, (cx - k, CAP), (0, 0)))
    yb = 205; sl = (cx - k) / CAP
    g.rect(wl / 2 + sl * yb, yb, W - wr / 2 - sl * yb, yb + HL)
    g.add(wedge(0, wl, 0, True, S, S, SH, sl=sl)); g.add(wedge(W - wr, W, 0, True, S, S, SH, sl=-sl))
    return g

def cB():
    g = G()
    bowl(g, TC / 2, TC, 265, 505, 332, CAP, TC - 4, HL); bowl(g, TC / 2, TC, 275, 545, 0, 388, TC + 4, HL)
    return stem(g, 0, foot='l', head='l')

def cC(G_=False):
    g = G(); cx, cy, rx, ry = 335, CAP / 2, 335, CAP / 2 + OS
    outer = (cx, cy, rx, ry); inner = ring(g, cx, cy, rx, ry, TC + 8, HL + 4, HL)
    xc = cx + rx * .64
    if not G_:
        g.cutrect(xc, -100, FAR, CAP + 100)
        beak_top(g, outer, inner, xc, 100); beak_bot(g, outer, inner, xc, 62)
    else:
        g.cutrect(xc, 300, FAR, CAP + 100)
        beak_top(g, outer, inner, xc, 100)
        xs = cx + rx * .9 - TC
        g.rect(xs, 62, xs + TC, 300)
        g.cut(sell(cx, cy, rx, ry, -90, 0) + [(cx + rx + 80, cy), (cx + rx + 80, cy - ry - 80), (cx, cy - ry - 80)])
        g.add(wedge(xs, xs + TC, 300, False, 58, 26, 60))
    return g

def cD():
    g = G(); bowl(g, TC / 2, TC, 255, 610, 0, CAP, TC + 6, HL); return stem(g, 0, foot='l', head='l')

def cE(F=False):
    g = G()
    g.rect(0, CAP - HL, 455 if not F else 445, CAP); armR(g, 455 if not F else 445, CAP - HL, CAP, 104, 0)
    g.rect(0, 322, 340 if not F else 325, 378); armR(g, 340 if not F else 325, 322, 378, 48, 48, 62)
    if not F:
        g.rect(0, 0, 475, HL); armR(g, 475, 0, HL, 0, 122)
    return stem(g, 0, foot='l' if not F else 'lr', head='l')

def cF(): return cE(True)
def cG(): return cC(True)

def cH():
    g = G(); stem(g, 0); stem(g, 480); g.rect(TC - 2, 322, 482, 378); return g

def cI(): return stem(G(), 0)

def cJ():
    g = G(); xj = 215; yb = 192; rxo = 200; tl = 86
    cxo = xj + TC - rxo; xl = cxo - rxo
    g.add(sell(cxo, yb, rxo, yb + OS, 180, 360))
    g.cut(sell((xl + tl + xj) / 2, yb, (xj - xl - tl) / 2, yb + OS - HL, 180, 360))
    g.rect(xl, yb - 2, xl + tl, yb + 36); g.add(wedge(xl, xl + tl, yb + 36, False, 26, 26, 54))
    return stem(g, xj, yb - 2, CAP, foot=None, head='lr')

def cK():
    g = G()
    x1, y1 = 430, CAP; sl = 346 / 450.0; y0 = 150; x0 = x1 - sl * (y1 - y0); wh = hw(THIN, sl, 1)
    diag(g, x0, y0, x1, y1, wh)
    g.add(wedge(x1, x1 + wh, CAP, False, S, S, SH, sl=sl))
    xb = 470; dx, dy = -270, 410; wl = hw(TC, dx, dy); e = 1.5
    leg = [(xb, 0), (xb + wl, 0), (xb + wl + dx * e, dy * e), (xb + dx * e, dy * e)]
    g.add(left_of(leg, (x1 + wh / 2, y1), (x0 + wh / 2, y0)))
    g.add(wedge(xb, xb + wl, 0, True, 10, S, SH, sl=dx / dy))
    return stem(g, 0)

def cL():
    g = G(); g.rect(0, 0, 440, HL); armR(g, 440, 0, HL, 0, 124); return stem(g, 0, foot='l', head='lr')

def cM():
    g = G(); W = 770
    vee(g, 0, W, 46, TC, THIN, 0, CAP, heads=False)
    stem(g, 0, w=THIN, foot='lr', head='l'); stem(g, W - TC, foot='lr', head='r'); return g

def cN():
    g = G(); W = 610; wn = 132
    g.add([(0, CAP), (wn, CAP), (W, 0), (W - wn, 0)])
    stem(g, 0, w=THIN, foot='lr', head='l'); stem(g, W - THIN, w=THIN, foot=None, head='lr'); return g

def cO():
    g = G(); ring(g, 345, CAP / 2, 345, CAP / 2 + OS, TC + 8, TC + 8, HL); return g

def cP():
    g = G(); bowl(g, TC / 2, TC, 285, 535, 300, CAP, TC + 2, HL); return stem(g, 0, foot='lr', head='l')

def cQ():
    g = cO(); g.add([(450, 66), (572, 66), (712, -128), (590, -128)]); return g

def cR():
    g = G(); bowl(g, TC / 2, TC, 275, 520, 322, CAP, TC, HL)
    xb = 448; dx, dy = -205, 345; wl = hw(TC, dx, dy)
    g.add([(xb, 0), (xb + wl, 0), (xb + wl + dx, dy), (xb + dx, dy)])
    g.add(wedge(xb, xb + wl, 0, True, 10, S, SH, sl=dx / dy))
    return stem(g, 0, foot='lr', head='l')

def ess3(W, H, tk, lev, fl):
    """1.304 (Chief 2026-12-18: "make it styled after the other letters"): one stroke built from the font's own pieces: the
    top end is the 2's and 3's flared end turned to the right, the bottom bowl and its end are the 3's and 5's, and the spine is as
    heavy as the 2's. Drawn on the capital's 470 x 700 frame and scaled for the small s."""
    kx, ky = W / 470.0, H / 700.0; top, bot = H - lev / 2 + OS, lev / 2 - OS
    # 1.305 (Chief 2026-12-19: "fix S's being uneven"): the bottom half is the top half turned half a turn about the middle,
    # so both bowls, both ends and both sides of the spine match
    T_ = [(404, 560, fl), (350, 640, lev + 6), (230, None, lev), (106, 622, lev + 26), (58, 525, tk - 6), (112, 425, tk - 14)]
    P = T_ + [(235, 350, tk + 2)] + [(470 - x, -1 if y is None else 700 - y, w) for x, y, w in reversed(T_)]
    pts = [(x * kx, top if y is None else bot if y == -1 else y * ky, w) for x, y, w in P]
    # the stroke's edges, not its middle line, must meet the top and bottom lines: the smooth curve bulged past them and the
    # line clip cut it flat (Chief 2026-12-18: "fix it being cut off on top and bottom"); squeeze it until the ink spans 0..H
    smp = spline(pts, 300)
    for _ in range(6):
        y0, y1 = _ribbon_span(smp)
        if abs(y0) < 0.5 and abs(y1 - H) < 0.5: break
        a = H / (y1 - y0); smp = [(x, (y - y0) * a, w) for x, y, w in smp]
    g = G(); ribbon(g, smp); return g

def _ribbon_span(P):
    lo, hi = 1e9, -1e9
    for i, (x, y, w) in enumerate(P):
        a = P[max(0, i - 1)]; b = P[min(len(P) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; ln = math.hypot(dx, dy) or 1
        e = abs(dx / ln) * w / 2
        lo, hi = min(lo, y - e), max(hi, y + e)
    return lo, hi

def ess4(W, H, tl, ty, tk, xr, dn, back, ry=0.27, a1=196):
    """1.306 (Chief 2026-12-19: "make them uniform with the other letter style"): the S is built from the C's own parts: the top
    bowl is the C's ring (same thick left side, light top, same upright beak serif on the end) run on round the lower left, the
    bottom bowl is the same piece turned half a turn, and a heavy spine joins them"""
    ry = H * ry; cx, rx = W / 2, W / 2; cyT = H - ry
    outer = (cx, cyT, rx, ry); tr = ty + 4
    inner = (cx + (tl - tr) / 2, cyT, rx - (tl + tr) / 2, ry - ty)
    xc = cx + rx * xr
    o = [q for q in sell(*outer, 0, a1, 2.3, 300) if not (q[0] > xc and q[1] > cyT)]
    i = [q for q in sell(*inner, 0, a1, 2.3, 300) if not (q[0] > xc and q[1] > cyT)]
    half = G(); half.add([(xc, sell_y(*outer, xc, 1))] + o[1:] + i[::-1][:-1] + [(xc, sell_y(*inner, xc, 1))])
    beak_top(half, outer, inner, xc, dn, back)
    g = G(); g.put(half); g.put(rot180(half, W / 2, H / 2))
    def mid(a):
        p = sell(*outer, a, a + 1e-3, 2.3, 2)[0]; q = sell(*inner, a, a + 1e-3, 2.3, 2)[0]
        return ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, math.hypot(p[0] - q[0], p[1] - q[1]))
    # the spine follows the bowl's own middle line out of the curve (no corner where it joins), then crosses on a diagonal
    P = [mid(a1 - 50), mid(a1 - 30), mid(a1 - 10), mid(a1 + 8)]
    P = [(x, y, w * k) for (x, y, w), k in zip(P, (0.9, 0.94, 0.98, 1.0))]     # start inside the bowl: no nick on the outer edge
    P = P + [(W / 2, H / 2, tk)] + [(W - x, H - y, w) for x, y, w in reversed(P)]
    stroke(g, P, 300); return g

def _cub(a, b, c, d, n=90):
    return [((1-t)**3*a[0]+3*(1-t)**2*t*b[0]+3*(1-t)*t*t*c[0]+t**3*d[0], (1-t)**3*a[1]+3*(1-t)**2*t*b[1]+3*(1-t)*t*t*c[1]+t**3*d[1])
            for t in [i / n for i in range(1, n + 1)]]

def ess6(W, H, tl, ty, hs, tip):
    """1.306 (Chief 2026-12-19: "make it from scratch"): one outline drawn by hand, point by point: heavy sides, light top and
    bottom, an upright cut end with a beak like the C's, and a spine of even weight; the bottom half is the top half turned"""
    k = H / 700.0; q = W / 520.0; xc = W * .905; cx = W / 2; my = H / 2
    o0 = (xc, H - 50 * k)                         # top end, outer corner
    side = [o0]
    t0 = (cx - 6 * q, H); side += _cub(o0, (xc - 36 * q, H - 18 * k), (cx + 0.55 * (xc - cx), H), t0)                       # over the top
    l0 = (2, H - 175 * k); side += _cub(t0, (t0[0] - 0.56 * (t0[0] - 2), H), (2, l0[1] + 0.56 * (H - l0[1])), l0)                  # down the left
    lo = (cx, my - hs)                                                                          # spine, lower edge at the middle
    side += _cub(l0, (2, H - 285 * k), (cx - 150 * q, my + 42 * k - hs), lo)               # into the spine
    side += _cub(lo, (cx + 120 * q, my - hs - 33.6 * k),     # same heading out of the middle as in: no corner
                  (W - tl, my - hs - 40 * k), (W - tl, 175 * k))   # into the bottom bowl's inside
    b0 = side[-1]; side += _cub(b0, (W - tl, b0[1] - 0.56 * (b0[1] - ty)), (cx - 4 + 0.56 * (W - tl - cx + 4), ty), (cx - 4, ty))                    # inside of the bottom
    jx = W - (xc - 64 * q)
    side += _cub(side[-1], (cx - 70 * q, ty), (jx + 30 * q, ty + 6), (jx, ty + 18))                  # to the bottom beak's join
    # top end: from the beak's join on the inside down to the beak tip, then up the upright cut
    j = (W - jx, H - ty - 18)
    end = [j] + _cub(j, (xc - 30 * q, H - ty - 34), (xc - 14 * q, H - ty - 60 * k), (xc - 14 * q, tip))[1:] + [(xc, tip)]
    half = end + side
    pts = half + [(W - x, H - y) for x, y in half]
    return G().add(pts)

def ess7(W, H, tl, ty, tk, tip, ang=33):
    """1.306 (Chief 2026-12-19: "smoother", "shaped better"): the S as exact curves written straight into the font (no fill and
    trace, so no flat facets): heavy sides, light top and bottom, the C's upright end and beak, a spine of even weight at a
    steady slant that rolls into round counters (no corners where it meets them); the bottom half is the top half turned"""
    k = H / 700.0; q = W / 520.0; xc = W * .905; cx = W / 2; my = H / 2
    a = math.radians(ang); d = (math.cos(a), -math.sin(a)); hs = tk / (2 * math.cos(a))
    P = lambda x, y: (float(x), float(y))
    O0 = P(xc, H - 50 * k); T_ = P(cx - 6 * q, H); L = P(2, H - 168 * k); lo = P(cx, my - hs)
    R = P(W - tl, 140 * k); B = P(cx - 4 * q, ty); jx = W - (xc - 64 * q); Jb = P(jx, ty + 18 * k); J = P(W - jx, H - ty - 18 * k)
    h1 = 0.42 * math.hypot(lo[0] - L[0], lo[1] - L[1]); h2 = 0.48 * math.hypot(R[0] - lo[0], R[1] - lo[1])
    half = [('curve', P(xc - 30 * q, H - ty - 34 * k), P(xc - 14 * q, H - ty - 64 * k), P(xc - 14 * q, tip)),
            ('line', P(xc, tip)), ('line', O0),
            ('curve', P(xc - 36 * q, H - 18 * k), P(cx + 0.55 * (xc - cx), H), T_),
            ('curve', P(T_[0] - 0.56 * (T_[0] - 2), H), P(2, L[1] + 0.56 * (H - L[1])), L),
            ('curve', P(2, L[1] - 0.45 * (L[1] - lo[1])), P(lo[0] - h1 * d[0], lo[1] - h1 * d[1]), lo),
            ('curve', P(lo[0] + h2 * d[0], lo[1] + h2 * d[1]), P(W - tl, R[1] + 0.56 * (lo[1] - R[1])), R),
            ('curve', P(W - tl, R[1] - 0.56 * (R[1] - ty)), P(B[0] + 0.56 * (W - tl - B[0]), ty), B),
            ('curve', P(cx - 70 * q, ty), P(jx + 30 * q, ty + 6 * k), Jb)]
    rot = lambda p: (W - p[0], H - p[1])
    con = [('move', J)] + half + [(op[0],) + tuple(rot(p) for p in op[1:]) for op in half]
    con = _reverse(con)                              # outer contour clockwise
    g = G(); g.add(list(_samples(con))); g.exact = [con]; return g

def _samples(con):
    p0 = None
    for op in con:
        if op[0] == 'curve':
            for t in [i / 24 for i in range(1, 25)]:
                yield tuple((1-t)**3*p0[j] + 3*(1-t)**2*t*op[1][j] + 3*(1-t)*t*t*op[2][j] + t**3*op[3][j] for j in (0, 1))
            p0 = op[3]
        else: p0 = op[1]; yield p0

def _reverse(con):
    """the same closed contour run the other way"""
    pts = [con[0][1]]; segs = []
    for op in con[1:]:
        segs.append(op); pts.append(op[-1])
    pts.append(con[0][1]); out = [('move', con[0][1])]
    full = segs + ([] if segs[-1][-1] == con[0][1] else [('line', con[0][1])])
    starts = ([con[0][1]] + [op[-1] for op in segs])[:len(full)]
    for op, st in zip(reversed(full), reversed(starts)):
        if op[0] == 'curve': out.append(('curve', op[2], op[1], st))
        else: out.append(('line', st))
    return out[:-1] if out[-1][0] == 'line' and out[-1][-1] == out[0][1] else out

def cS(): return ess7(520, CAP, TC + 8, HL, TC + 8, 512)

def cT():
    g = G(); W = 590
    g.rect(0, CAP - HL, W, CAP); armL(g, 0, CAP - HL, CAP, 104, 0); armR(g, W, CAP - HL, CAP, 104, 0)
    return stem(g, (W - TC) / 2, head=None)

def cU():
    # 1.305 (Chief 2026-12-19: "fix the U's being uneven size"): both arms the same weight (the right arm was the thin one)
    g = G(); W = 600; r = 255
    g.rect(0, r, W, CAP); g.add(sell(W / 2, r, W / 2, r + OS, 180, 360))
    xi0, xi1 = TC, W - TC
    g.cutrect(xi0, r, xi1, CAP + 20); g.cut(sell((xi0 + xi1) / 2, r, (xi1 - xi0) / 2, r + OS - HL, 180, 360))
    g.add(wedge(0, TC, CAP, False, S, S, SH)); g.add(wedge(W - TC, W, CAP, False, S, S, SH)); return g

def cV():
    g = G(); vee(g, 0, 630, 46, TC + 2, THIN, 0, CAP); return g

def cW():
    g = G(); vee(g, 0, 480, 44, TC, THIN, 0, CAP, hr_=None); vee(g, 400, 480, 44, TC, THIN, 0, CAP, hl_=None); return g

def cX():
    g = G(); W = 610; a = 12; wt, wn = 130, 86
    diag(g, W - a - wt, 0, a, CAP, wt); diag(g, a, 0, W - a - wn, CAP, wn)
    st = (a - (W - a - wt)) / CAP; sn = (W - a - wn - a) / CAP
    g.add(wedge(a, a + wt, CAP, False, S, S, SH, sl=st)); g.add(wedge(W - a - wt, W - a, 0, True, S, S, SH, sl=st))
    g.add(wedge(W - a - wn, W - a, CAP, False, S, S, SH, sl=sn)); g.add(wedge(a, a + wn, 0, True, S, S, SH, sl=sn))
    return g

def cY():
    g = G(); W = 610; vee(g, 0, W, TC / 2, TC, THIN, 300, CAP); return stem(g, (W - TC) / 2, 0, 302, head=None)

def cZ():
    g = G(); W = 545; wz = 134
    g.rect(22, CAP - HL, W - 8, CAP); armL(g, 22, CAP - HL, CAP, 104, 0)
    g.rect(0, 0, W, HL); armR(g, W, 0, HL, 0, 122)
    diag(g, 0, 0, W - 8 - wz, CAP, wz); return g

# ------------------------------------------------------------------ lowercase
RX = 250
def _o(tl=T + 4, tr=T + 4): g = G(); return g, ring(g, RX, XH / 2, RX, XH / 2 + OS, tl, tr, hl)

def la():
    g = G(); xr = 300
    g.add(sell(180, 142, 172, 142, 0, 360)); g.cut(sell((96 + xr) / 2, 142, (xr - 96) / 2, 142 - hl, 0, 360))
    stroke(g, [(xr + T / 2, 200, T)] + arcpts(xr + T / 2 - 152, 318, 152, XH - hl / 2 + OS - 318, 0, 152, T, hl, 8, w1=98), 240)
    g.rect(xr, 0, xr + T, 320); g.add(wedge(xr, xr + T, 0, True, 0, s_, sh_)); return g

def lb():
    g, _ = _o(T, T + 4); return lstem(g, 0, 0, ASC, foot=None)

def lc():
    g = G(); outer = (RX - 5, XH / 2, RX - 5, XH / 2 + OS); inner = ring(g, *outer, T + 4, hl + 4, hl)
    xc = outer[0] + outer[2] * .62; g.cutrect(xc, -100, FAR, XH + 100)
    beak_top(g, outer, inner, xc, 78, 56); return g

def ld():
    g, _ = _o(T + 4, T); return lstem(g, 2 * RX - T, 0, ASC, foot='r')

def le():
    g = G(); cx = RX - 4; ring(g, cx, XH / 2, cx, XH / 2 + OS, T + 4, T - 8, hl); yb = 262
    g.cut([(cx - 20, yb), (FAR, yb), (FAR, 30), (cx + 40, 168)])
    g.rect(60, yb, 2 * cx - 50, yb + hl); return g

def lf():
    g = G()
    stroke(g, [(T / 2, 480, T), (T / 2, 560, T)] + arcpts(T / 2 + 138, 575, 138, ASC - hl / 2 - 575, 172, 34, T, hl, 8, w1=98), 240)
    g.rect(-66, XH - hl, T + 150, XH); return lstem(g, 0, 0, 560, foot='lr', head=None)

def lg():
    g, _ = _o(T + 4, T); xs = 2 * RX - T
    g.rect(xs, -70, xs + T, XH)
    stroke(g, [(xs + T / 2, 10, T), (xs + T / 2, -50, T)] + arcpts(xs + T / 2 - 172, -72, 172, -72 - (DESC + hl / 2), -6, -168, T, hl, 8, w1=96), 240)
    return g

def arch(g, a0, xin, xr, ya, top=XH + OS):
    ry = top - ya
    g.add(sell((a0 + xr + T) / 2, ya, (xr + T - a0) / 2, ry, 0, 180)); g.cut(sell((xin + xr) / 2, ya, (xr - xin) / 2, ry - hl, 0, 180))

def lh(tall=True):
    g = G(); arch(g, T - 46, T, 315, XH - 190); g.rect(315, 0, 315 + T, XH - 188)
    g.add(wedge(315, 315 + T, 0, True, s_, s_, sh_)); return lstem(g, 0, 0, ASC if tall else XH)

def li():
    g = lstem(G(), 0); disc(g, T / 2 - 2, ASC - 66, 66); return g

def lj():
    g = G(); xs = 130
    # 1.302 (Chief 2026-12-18: "j tail can get slightly longer if needed to not clip the i"): the hook drops 30 lower (to -240),
    # so it clears the i's foot serif when i j is kerned close; the full-width stem runs down to where the hook starts
    stroke(g, [(xs + T / 2, -40, T), (xs + T / 2, -50, T)] + arcpts(xs + T / 2 - 150, -86, 150, -86 - (DESC - 30 + hl / 2), -6, -170, T, hl, 8, w1=96), 240)
    lstem(g, xs, -60, XH, foot=None); disc(g, xs + T / 2 - 2, ASC - 66, 66); return g

def lk():
    g = G(); x1, y1 = 305, XH; sl = 222 / 340.0; y0 = 70; x0 = x1 - sl * (y1 - y0); wh = hw(thin, sl, 1)
    diag(g, x0, y0, x1, y1, wh); g.add(wedge(x1, x1 + wh, XH, False, s_, s_, sh_, sl=sl))
    xb = 318; dx, dy = -205, 320; wl = hw(T, dx, dy); e = 1.5
    g.add(left_of([(xb, 0), (xb + wl, 0), (xb + wl + dx * e, dy * e), (xb + dx * e, dy * e)], (x1 + wh / 2, y1), (x0 + wh / 2, y0)))
    g.add(wedge(xb, xb + wl, 0, True, 8, s_, sh_, sl=dx / dy)); return lstem(g, 0, 0, ASC)

def ll(): return lstem(G(), 0, 0, ASC)

def lm():
    g = G(); arch(g, T - 46, T, 295, XH - 190); arch(g, 295 + T - 46, 295 + T, 590, XH - 190)
    for x in (295, 590):
        g.rect(x, 0, x + T, XH - 188); g.add(wedge(x, x + T, 0, True, s_, s_, sh_))
    return lstem(g, 0)

def ln(): return lh(False)
def lo(): return _o()[0]

def lp():
    g, _ = _o(T, T + 4); return lstem(g, 0, DESC, XH)

def lq():
    g, _ = _o(T + 4, T); return lstem(g, 2 * RX - T, DESC, XH, head=None)

def lr():
    g = G()
    stroke(g, arcpts(T - 26 + 178, XH - 205, 178, 205 - hl / 2 + OS, 180, 52, T * .5, hl, 8, w0=46, w1=104), 240)
    return lstem(g, 0)

def ls():
    # 1.304 (Chief 2026-12-18: "make both lowercase and uppercase S from scratch", "make it styled after the other letters")
    # 1.306: built like the c (see ess4)
    return ess7(390, XH, T + 4, hl, T + 2, 372)

def lt():
    g = G()
    g.add([(0, 150), (T, 150), (T, XH + 150), (0, XH + 62)])
    g.rect(-72, XH - hl, T + 140, XH)
    stroke(g, [(T / 2, 240, T), (T / 2, 170, T)] + arcpts(T / 2 + 136, 158, 136, 158 - hl / 2 + OS, 184, 318, T, hl, 8, w1=44), 240)
    return g

def lu():
    g = G(); yb = 190
    g.add(sell((0 + 315 + 46) / 2, yb, (315 + 46) / 2, yb + OS, 180, 360)); g.cut(sell((T + 315) / 2, yb, (315 - T) / 2, yb + OS - hl, 180, 360))
    g.rect(0, yb - 2, T, XH); g.add(wedge(0, T, XH, False, s_, 0, sh_))
    return lstem(g, 315, 0, XH, foot='r', head='l')

def lv():
    g = G(); vee(g, 0, 480, 38, T, thin, 0, XH, S=s_, SH=sh_); return g

def lw():
    g = G(); vee(g, 0, 380, 36, T, thin, 0, XH, S=s_, SH=sh_, hr_=None); vee(g, 318, 380, 36, T, thin, 0, XH, S=s_, SH=sh_, hl_=None); return g

def lx():
    g = G(); W = 470; a = 10; wt, wn = 120, 78
    diag(g, W - a - wt, 0, a, XH, wt); diag(g, a, 0, W - a - wn, XH, wn)
    st = (a - (W - a - wt)) / XH; sn = (W - a - wn - a) / XH
    g.add(wedge(a, a + wt, XH, False, s_, s_, sh_, sl=st)); g.add(wedge(W - a - wt, W - a, 0, True, s_, s_, sh_, sl=st))
    g.add(wedge(W - a - wn, W - a, XH, False, s_, s_, sh_, sl=sn)); g.add(wedge(a, a + wn, 0, True, s_, s_, sh_, sl=sn))
    return g

def ly():
    g = G(); W = 480; k = 38; vee(g, 0, W, k, T, thin, 0, XH, S=s_, SH=sh_)
    cx = W / 2; sl = (W - cx - k) / XH; wr = hw(thin, cx - k, XH); xa = cx + k - wr / 2
    stroke(g, [(xa + sl * 60, 60, thin), (xa, 0, thin), (xa - sl * 95, -95, thin - 2), (xa - 92, -158, thin + 6), (xa - 185, -163, 92)], 200)
    return g

def lz():
    g = G(); W = 425; wz = 122
    g.rect(18, XH - hl, W - 6, XH); armL(g, 18, XH - hl, XH, 84, 0, 80)
    g.rect(0, 0, W, hl); armR(g, W, 0, hl, 0, 96, 80)
    diag(g, 0, 0, W - 6 - wz, XH, wz); return g

# ------------------------------------------------------------------ figures
# (1.500, Chief 2026-12-20: "standardize number sizes") 0 2 3 5 6 7 8 9 are all 500 wide in ink, like the 0; the 1 and the 4 keep their
# own widths. DK scales each figure's positions across, never its stroke weights, so every line keeps its weight.
DK = {'2': 500 / 482 * 500 / 496, '3': 500 / 520 * 500 / 504, '5': 500 / 528 * 500 / 506, '7': 500 / 472}
def _kx(pts, k): return [(x * k, y, w) for x, y, w in pts]
def d0():
    g = G(); ring(g, 250, CAP / 2, 250, CAP / 2 + OS, TC, TC, HL); return g

def d1():
    g = G(); x = 150
    g.add([(x + 4, CAP), (-6, CAP - 150), (22, CAP - 196), (x + 4, CAP - 108)])
    return stem(g, x, head=None)

def d2():
    g = G()
    k = DK['2']
    stroke(g, _kx([(62, 505, 104), (92, 610, 74), (245, CAP - HL / 2 + OS, HL), (395, 632, 96), (432, 520, TC + 2), (372, 380, 104),
               (235, 235, 92), (95, 95, 80), (48, 30, 72)], k), 300)
    g.rect(22 * k, 0, 480 * k, HL); armR(g, 480 * k, 0, HL, 0, 112); return g

def d3():
    g = G()
    k = DK['3']
    stroke(g, _kx([(66, 560, 100), (120, 650, 68), (245, CAP - HL / 2 + OS, HL), (378, 640, 92), (412, 535, TC - 6), (352, 420, 84), (215, 372, HL + 4)], k), 240)
    stroke(g, _kx([(215, 372, HL + 4), (372, 322, 88), (448, 200, TC + 4), (398, 70, 90), (245, HL / 2 - OS, HL), (105, 55, 70), (40, 160, 102)], k), 240)
    return g

def d4():
    g = G(); xs = 322
    g.add([(0, 204), (90, 204), (xs + 92, CAP), (xs + 2, CAP)])
    g.rect(0, 182, 545, 182 + HL); armR(g, 545, 182, 182 + HL, 42, 42, 56)
    g.rect(xs, 0, xs + TC, CAP); g.add(wedge(xs, xs + TC, 0, True, S, S, SH)); return g

def d5():
    g = G()
    k = DK['5']
    g.rect(96 * k, CAP - HL, 425 * k, CAP); armR(g, 425 * k, CAP - HL, CAP, 100, 0)
    g.rect(96 * k, 380, 96 * k + 96, CAP)                            # (Chief 2026-12-20: "make 5 thickness match better") heavier upright
    yt = 472                                                         # (Chief 2026-12-20: "make 5 more even") the bowl is now a band of one
    band(g, 243, yt / 2, 257, yt / 2, -152, 115, lev0=True)          # oval with the 3's walls (TC upright, HL level) and the 3's level-cut end,
    return g                                                         # leaving the upright's foot; its top end is hidden inside the upright

def d6():
    """(1.500) the 6 stands on the 0's centre line: the 0's oval for its back and top, its own full oval for the bowl (so the
    bowl's right side is one clean curve, Chief 2026-12-20: "fix cut off ends or curves not straight (9, 6, 2)"); the top end is
    cut level"""
    g = G(); cx, cy, rx, ry = 250, CAP / 2, 250, CAP / 2 + OS
    P6 = 2.3                                                       # the back's oval is the 0's
    irx, iry = rx - TC, ry - HL; aT = 40                           # the 0's counter; aT: angle of the stroke end
    Hb = 480; bcy, bry = Hb / 2, Hb / 2                            # the bowl: bottom on the baseline, top at Hb (Chief 2026-12-20: "6 and 9 straighter", "option C": taller bowl, was 440)
    a = 180.0                                                      # where the bowl's outside meets the 0's inner wall on the left
    while a > 90:
        q = sell(cx, bcy, rx, bry, a, a, 2.3, 1)[0]
        if q[0] >= sell_x(cx, cy, irx, iry, q[1], -1, P6) + 2: break
        a -= 0.5
    ym = sell(cx, bcy, rx, bry, a, a, 2.3, 1)[0][1]
    g.add(sell(cx, cy, rx, ry, 0, 360, P6)); g.add(sell(cx, bcy, rx, bry, -90, 90, 2.3))   # the 0's oval; the bowl's own right half
    O = sell(cx, cy, rx, ry, aT, aT, P6, 1)[0]                     # the end's outer point; the cut runs level from it
    inner = [q for q in sell(cx, cy, irx, iry, 0, 200, P6) if q[1] >= ym]
    inner = _level(inner, [O, O], False, False)
    k = next(n for n in range(1, len(inner)) if inner[n][1] >= O[1] > inner[n - 1][1] or inner[n][1] < O[1] <= inner[n - 1][1]) if False else None
    up = [q for q in inner if not (q[0] > cx and q[1] < O[1])]      # the counter's edge from the end's level round to the left
    xI = sell_x(cx, cy, irx, iry, O[1], 1, P6)
    top = sell(cx, bcy, rx, bry, a, 0, 2.3)
    g.cut([(xI, O[1])] + up + top + [(rx * 2 + 40, bcy), (rx * 2 + 40, O[1])])
    g.cut(sell(cx, bcy, irx, bry - HL, 0, 360, 2.3))
    return g

def d9(): return rot180(d6(), 250, CAP / 2)

def d7():
    g = G(); w7 = 128; k = DK['7']
    g.rect(0, CAP - HL, 472 * k, CAP); armL(g, 0, CAP - HL, CAP, 100, 0)
    diag(g, 132 * k, 0, 472 * k - w7, CAP, w7); return g

def d8():
    g = G(); g.add(sell(250, 192, 250, 192 + OS, 0, 360)); g.add(sell(250, 525, 210, 175, 0, 360))      # (1.500) 500 wide like the 0
    g.cut(sell(250, 192, 250 - TC - 2, 192 + OS - HL, 0, 360)); g.cut(sell(250, 525, 210 - TC + 8, 175 - HL, 0, 360))
    return g

# ------------------------------------------------------------------ punctuation
DOT = 68
def dot(g, x=DOT, y=DOT): return disc(g, x, y, DOT)
def p_period(): return dot(G())
def _comma(y=DOT):
    g = dot(G(), DOT, y); stroke(g, [(DOT + 30, y + 5, 70), (DOT + 34, y - 70, 52), (DOT - 22, y - 168, 18)], 60); return g
def p_comma(): return _comma()
def p_colon(): g = dot(G()); return dot(g, DOT, XH - DOT)
def p_semicolon(): g = _comma(); return dot(g, DOT, XH - DOT)
def p_exclam():
    g = G(); g.add([(6, CAP), (130, CAP), (92, 215), (44, 215)]); return dot(g)
def p_question():
    g = G()
    stroke(g, [(48, 520, 100), (92, 640, 68), (212, CAP - HL / 2 + OS, HL), (345, 635, 92), (382, 525, TC - 4), (322, 415, 90), (232, 320, 72), (212, 215, 64)], 260)
    return dot(g, 212, DOT)
def _tick(x=0): return [(x, ASC - 10), (x + 100, ASC - 10), (x + 72, ASC - 235), (x + 28, ASC - 235)]
def p_quotesingle(): return G().add(_tick())
def p_quotedbl(): return G().add(_tick()).add(_tick(160))
def _curl(x=0, flip=False):
    g = moved(_comma(), x, ASC - 78 - (DOT))
    return rot180(g, x + DOT, ASC - 150) if flip else g
def p_qr(): return _curl()
def p_ql(): return _curl(0, True)
def p_dqr(): return _curl().put(_curl(170))
def p_dql(): return _curl(0, True).put(_curl(170, True))
def p_parenleft():
    g = G(); import math as m
    pts = []
    for i in range(9):
        t = i / 8; a = m.radians(120 + 120 * t); pts.append((335 + 290 * m.cos(a), 310 + 520 * m.sin(a), 40 + 62 * m.sin(m.pi * t)))
    return stroke(g, pts, 160)
def p_parenright(): return mirror_x(p_parenleft(), 250)
def p_bracketleft():
    g = G(); g.rect(0, -150, 90, 770); g.rect(0, 770 - 52, 235, 770); g.rect(0, -150, 235, -98); return g
def p_bracketright(): return mirror_x(p_bracketleft(), 235)
def p_hyphen(): return G().rect(0, 318, 290, 382)
def p_endash(): return G().rect(0, 320, 480, 380)
def p_emdash(): return G().rect(0, 320, 820, 380)
def p_underscore(): return G().rect(0, -124, 520, -66)
def p_slash(): return G().add([(0, -80), (80, -80), (400, 760), (320, 760)])
def p_backslash(): return mirror_x(p_slash(), 400)
def p_bar(): return G().rect(0, -150, 72, 770)
def p_plus(): return G().rect(0, 318, 450, 382).rect(193, 125, 257, 575)
def p_equal(): return G().rect(0, 228, 450, 292).rect(0, 408, 450, 472)
def p_less(): return G().add([(450, 590), (450, 520), (120, 350), (450, 180), (450, 110), (0, 318), (0, 382)])
def p_greater(): return mirror_x(p_less(), 450)
def p_asterisk():
    g = G(); cx, cy, L, w = 190, 545, 185, 30
    for a in (90, 30, 150):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        g.add([(cx + c * L - s * w * .55, cy + s * L + c * w * .55), (cx + c * L + s * w * .55, cy + s * L - c * w * .55),
               (cx - c * L + s * w * .55, cy - s * L - c * w * .55), (cx - c * L - s * w * .55, cy - s * L + c * w * .55)])
        g.add([(cx + c * L - s * w, cy + s * L + c * w), (cx + c * L + s * w, cy + s * L - c * w), (cx, cy)])
        g.add([(cx - c * L - s * w, cy - s * L + c * w), (cx - c * L + s * w, cy - s * L - c * w), (cx, cy)])
    return g
def p_numbersign():
    g = G(); g.add([(98, 0), (168, 0), (258, CAP), (188, CAP)]); g.add([(322, 0), (392, 0), (482, CAP), (412, CAP)])
    g.rect(18, 205, 548, 265); g.rect(48, 435, 578, 495); return g
def p_percent():
    g = G(); ring(g, 128, 530, 128, 170, 70, 70, 46)
    g.add(sell(600, 170, 128, 170, 0, 360)); g.cut(sell(600, 170, 58, 124, 0, 360))
    g.add([(168, 0), (240, 0), (560, 700), (488, 700)]); return g
def p_ampersand():
    g = G()
    P = [(610, 14), (470, 160), (330, 335), (222, 470), (176, 572), (214, 655), (298, 684), (380, 648), (404, 562), (338, 452),
         (205, 352), (100, 245), (80, 142), (150, 52), (282, 20), (412, 66), (502, 190), (545, 320), (556, 392)]
    import numpy as np
    a = np.array(P, float); pts = []
    for i, (x, y) in enumerate(P):
        p0 = a[max(0, i - 1)]; p1 = a[min(len(P) - 1, i + 1)]; phi = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        pts.append((x, y, HL + (TC + 2 - HL) * abs(math.sin(phi - math.radians(25))) ** 2))
    stroke(g, pts, 420)
    g.rect(470, 392 - 4, 660, 392 + HL - 4); return g
def p_at():
    g = G(); cx, cy = 420, 255
    g.add(sell(cx, cy, 420, 440, 0, 360, 2.2)); g.cut(sell(cx, cy, 366, 390, 0, 360, 2.2))
    g.cut([(cx, cy - 60), (cx + 900, cy - 240), (cx + 420, cy - 900)])
    ring(g, cx - 14, cy, 172, 190, 84, 84, 46)
    g.rect(cx + 158 - 84, cy - 150, cx + 158, cy + 190)
    stroke(g, [(cx + 116, cy - 110, 84), (cx + 170, cy - 180, 60), (cx + 270, cy - 196, 50), (cx + 362, cy - 120, 52), (cx + 393, cy, 54), (cx + 393, cy + 60, 54)], 160)
    return g
def p_dollar():
    g = cS(); g.rect(260 - 30, -92, 260 + 30, CAP + 92)
    g.exact.append([('move', (230.0, -92.0)), ('line', (230.0, CAP + 92.0)), ('line', (290.0, CAP + 92.0)), ('line', (290.0, -92.0))]); return g
def _circled(inner, k, dx, dy):
    g = G(); R = 350
    g.add(sell(R, 350, R, R, 0, 360, 2.0, 160)); g.cut(sell(R, 350, R - 46, R - 46, 0, 360, 2.0, 160))
    return g.put(scaled(inner, k, dx, dy))
def p_copyright(): return _circled(cC(), 0.5, 350 - 0.5 * 290, 350 - 0.5 * 350)
def p_registered(): return _circled(cR(), 0.48, 350 - 0.48 * 270, 350 - 0.48 * 350)
def p_trademark():
    g = scaled(cT(), 0.42, 0, CAP - 0.42 * CAP); return g.put(scaled(cM(), 0.42, 0.42 * 590 + 60, CAP - 0.42 * CAP))
def p_bullet(): return disc(G(), 110, 350, 110)
# 1.300 (Chief 2026-12-18: "valorious: add any missing for entire standard USA keyboard"): ^ ` { } ~
def p_asciicircum(): return G().add([(0, 430), (84, 430), (185, 628), (286, 430), (370, 430), (220, CAP), (150, CAP)])
def p_grave(): return G().add([(0, ASC - 5), (104, ASC - 5), (175, ASC - 165), (128, ASC - 165)])
def p_braceleft():
    g = G(); M = 310
    stroke(g, [(250, 768, 36), (172, 735, 56), (140, 640, 74), (138, 470, 74), (110, 360, 56), (40, M, 34)], 160)
    stroke(g, [(40, M, 34), (110, 2 * M - 360, 56), (138, 2 * M - 470, 74), (140, 2 * M - 640, 74), (172, 2 * M - 735, 56), (250, 2 * M - 768, 36)], 160)
    return g
def p_braceright(): return mirror_x(p_braceleft(), 290)
def p_asciitilde(): return stroke(G(), [(0, 300, 52), (70, 370, 66), (170, 352, 70), (260, 300, 70), (360, 282, 66), (430, 352, 52)], 160)

# ------------------------------------------------------------------ figures, new set (1.600)
# (Chief 2026-12-20: "make a new set of numbers to fix issues") every round figure is built from one system: bands cut from ovals
# with the 0's walls (TC upright, HL level), every open end a straight radial cut like the 6's, every figure 500 wide in ink
# except the 1 and the 4. Bowls share centre lines, so the figures stand upright and line up.
def band(g, cx, cy, rx, ry, a0, a1, tk=TC, hl_=HL, lev0=False, lev1=False):
    """part of an oval ring from angle a0 to a1 (degrees, anticlockwise), cut square across at both ends; lev0 / lev1: that end is
    cut level instead (Chief 2026-12-20: "fix cut off ends"), the inner edge stopping where it crosses the end's level"""
    o = sell(cx, cy, rx, ry, a0, a1, 2.3); i = sell(cx, cy, rx - tk, ry - hl_, a1, a0, 2.3)
    return g.add(o + _level(i, o, lev0, lev1))

def _level(i, o, lev0, lev1):
    """the inner edge `i` (running from the a1 end to the a0 end) trimmed to level cuts through the outer ends o[-1] / o[0]"""
    def trim(pts, y):                     # keep pts from where they cross level y onwards; the first point lands on the level
        for k in range(1, len(pts)):
            (x0, y0), (x1, y1) = pts[k - 1], pts[k]
            if (y0 - y) * (y1 - y) <= 0 and y0 != y1:
                t = (y - y0) / (y1 - y0); return [(x0 + (x1 - x0) * t, y)] + pts[k:]
        return pts
    if lev1: i = trim(i, o[-1][1])
    if lev0: i = trim(i[::-1], o[0][1])[::-1]
    return i

def n2():
    g = G(); W = 500; yb = 318                                       # the bowl's bottom (left end of the diagonal)
    cx, rx, cy, ry = 244.5, 255.5, (yb + CAP) / 2 + 2, (CAP - yb) / 2 + 2   # ink 0-500
    band(g, cx, cy, rx, ry, -42, 162, lev1=True)                     # the top-left end cut level
    o = sell(cx, cy, rx, ry, -42, -42, 2.3, 1)[0]; i = sell(cx, cy, rx - TC, ry - HL, -42, -42, 2.3, 1)[0]
    o2 = sell(cx, cy, rx, ry, -30, -30, 2.3, 1)[0]
    g.add([i, o2, o, (136, HL), (0, HL)])                         # the diagonal, from the bowl's end straight on to the foot
    g.rect(0, 0, 500, HL); armR(g, 500, 0, HL, 0, 112)
    return g

def n3():
    """(Chief 2026-12-20: "straighten out the 3") both bowls on one upright centre line (the upper a little narrower, the same
    way the 8 is built), so the 3 stands straight; both open ends cut level"""
    g = G(); ym = 372; cx = 243                                      # the middle bar's top; the shared centre line
    band(g, cx, ym / 2, 257, ym / 2, -152, 92, lev0=True)           # lower bowl, open to the left (ink 0-500)
    band(g, cx, (ym - HL + CAP) / 2, 232, (CAP - ym + HL) / 2, -92, 152, lev1=True)   # upper bowl
    g.rect(185, ym - HL, cx + 6, ym)                                 # the middle bar's tongue to the left
    return g

def n5():
    """(Chief 2026-12-20: "make 5 more like others") the 5 is built like the 6: a TC upright on the left that runs straight down
    into the bowl's left wall at its widest point (no step, no notch), the bowl the 6's oval, open at the lower left with the 3's
    end; the top bar with its beak like the 7's"""
    g = G(); yt = 440; cy = yt / 2
    band(g, 250, cy, 250, yt / 2, -152, 180)                        # the bowl, from its open end round to the left wall's middle
    g.rect(0, cy, TC, CAP)                                           # the upright, the bowl's left wall carried straight up
    g.rect(0, CAP - HL, 476, CAP); armR(g, 476, CAP - HL, CAP, 100, 0)
    return g

def n7():
    g = G(); w7 = 126
    g.rect(0, CAP - HL, 500, CAP); armL(g, 0, CAP - HL, CAP, 100, 0)
    diag(g, 150, 0, 500 - w7, CAP - HL + 2, w7); g.rect(500 - w7, CAP - HL, 500, CAP)
    return g

def n0():
    """the 0 is the oval the whole set is cut from: a full band, walls TC upright and HL level"""
    g = G(); band(g, 250, CAP / 2, 250, CAP / 2 + OS, 0, 360); g.cut(sell(250, CAP / 2, 250 - TC, CAP / 2 + OS - HL, 0, 360, 2.3)); return g

def n1():
    """upright stem with the usual wedge foot; the flag is a short band of an oval bending down to the left, cut square across
    at its end like the 2's and 3's ends"""
    g = G(); x = 200
    band(g, x, CAP - 210, 200, 210, 90, 152, TC - 22, HL + 6)       # starts level with the stem's top, at its left edge
    return stem(g, x, head=None)

def n4():
    """closed 4: the diagonal has the 7's weight; the bar is a level HL bar with the arm beak; the stem is a TC upright"""
    g = G(); xs = 322; w = 126
    diag(g, 0, 182 + HL, xs + TC - w, CAP, w)
    g.rect(0, 182, 545, 182 + HL); armR(g, 545, 182, 182 + HL, 42, 42, 56)
    g.rect(xs, 0, xs + TC, CAP); g.add(wedge(xs, xs + TC, 0, True, S, S, SH)); return g

def n8():
    """two closed bowls on one centre line, the lower one the 3's, the upper one narrower; they share the middle bar"""
    g = G(); ym = 372
    g.add(sell(250, ym / 2, 250, ym / 2, 0, 360, 2.3)); g.cut(sell(250, ym / 2, 250 - TC, ym / 2 - HL, 0, 360, 2.3))
    cy, ry = (ym - HL + CAP) / 2, (CAP - ym + HL) / 2
    g.add(sell(250, cy, 222, ry, 0, 360, 2.3)); g.cut(sell(250, cy, 222 - TC + 6, ry - HL, 0, 360, 2.3))
    g.cut(sell(250, ym / 2, 250 - TC, ym / 2 - HL, 0, 360, 2.3))
    return g

NEWNUM = True                                                       # (Chief 2026-12-20: "all new", "Redraw all 10 figures")
if NEWNUM:
    d0, d2, d3, d4, d7, d8 = n0, n2, n3, n4, n7, n8                # the 1 and the 5 stay as in 1.500 (Chief 2026-12-20: "use the v1.5 1 and 5")

GLYPHS = {}
for ch, fn in zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', [cA, cB, cC, cD, cE, cF, cG, cH, cI, cJ, cK, cL, cM, cN, cO, cP, cQ, cR, cS, cT, cU, cV, cW, cX, cY, cZ]): GLYPHS[ch] = fn
for ch, fn in zip('abcdefghijklmnopqrstuvwxyz', [la, lb, lc, ld, le, lf, lg, lh, li, lj, lk, ll, lm, ln, lo, lp, lq, lr, ls, lt, lu, lv, lw, lx, ly, lz]): GLYPHS[ch] = fn
for ch, fn in zip('0123456789', [d0, d1, d2, d3, d4, d5, d6, d7, d8, d9]): GLYPHS[ch] = fn
for ch, fn in {'.': p_period, ',': p_comma, ':': p_colon, ';': p_semicolon, '!': p_exclam, '?': p_question, "'": p_quotesingle,
               '"': p_quotedbl, '(': p_parenleft, ')': p_parenright, '[': p_bracketleft, ']': p_bracketright, '-': p_hyphen,
               '_': p_underscore, '/': p_slash, '\\': p_backslash, '|': p_bar, '+': p_plus, '=': p_equal, '<': p_less, '>': p_greater,
               '*': p_asterisk, '#': p_numbersign, '%': p_percent, '&': p_ampersand, '@': p_at, '$': p_dollar,
               '©': p_copyright, '®': p_registered, '™': p_trademark, '–': p_endash, '—': p_emdash,
               '‘': p_ql, '’': p_qr, '“': p_dql, '”': p_dqr, '•': p_bullet, '^': p_asciicircum, '`': p_grave, '{': p_braceleft, '}': p_braceright, '~': p_asciitilde}.items(): GLYPHS[ch] = fn
