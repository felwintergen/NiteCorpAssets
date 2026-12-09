"""Drawing kit for the NiteCorp badge-style title serif: glyphs are lists of filled / cut polygons in font units (y up).
Original work, no outside font data."""
import math
import numpy as np
from scipy.interpolate import splprep, splev

class G:
    def __init__(s): s.ops = []
    def add(s, pts): s.ops.append((1, [(float(x), float(y)) for x, y in pts])); return s
    def cut(s, pts): s.ops.append((0, [(float(x), float(y)) for x, y in pts])); return s
    def rect(s, x0, y0, x1, y1): return s.add([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    def cutrect(s, x0, y0, x1, y1): return s.cut([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    def put(s, o, fn=None):
        for k, p in o.ops: s.ops.append((k, [fn(x, y) for x, y in p] if fn else p))
        return s
    def xf(s, fn):
        g = G(); g.put(s, fn); return g

def mirror_x(g, w): return g.xf(lambda x, y: (w - x, y))
def rot180(g, cx, cy): return g.xf(lambda x, y: (2 * cx - x, 2 * cy - y))
def scaled(g, k, dx=0, dy=0): return g.xf(lambda x, y: (x * k + dx, y * k + dy))
def moved(g, dx=0, dy=0): return g.xf(lambda x, y: (x + dx, y + dy))

def sell(cx, cy, rx, ry, a0, a1, p=2.3, n=72):
    """points on a superellipse from angle a0 to a1 (degrees)"""
    out = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n); c, s = math.cos(a), math.sin(a)
        out.append((cx + rx * math.copysign(abs(c) ** (2 / p), c), cy + ry * math.copysign(abs(s) ** (2 / p), s)))
    return out

def sell_y(cx, cy, rx, ry, x, sign=1, p=2.3):
    u = min(1.0, abs(x - cx) / rx)
    return cy + sign * ry * (1 - u ** p) ** (1 / p)

def sell_x(cx, cy, rx, ry, y, sign=1, p=2.3):
    u = min(1.0, abs(y - cy) / ry)
    return cx + sign * rx * (1 - u ** p) ** (1 / p)

def qbez(a, c, b, n=16):
    return [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * c[1] + t * t * b[1])
            for t in [k / n for k in range(n + 1)]]

def clip(pts, p, n):
    """keep the part of polygon pts on the side of the line through p where (q-p).n >= 0"""
    out = []
    def side(q): return (q[0] - p[0]) * n[0] + (q[1] - p[1]) * n[1]
    for i in range(len(pts)):
        a, b = pts[i - 1], pts[i]; sa, sb = side(a), side(b)
        if sa >= 0: out.append(a)
        if (sa >= 0) != (sb >= 0):
            t = sa / (sa - sb); out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out

def left_of(pts, a, b):
    """keep what lies to the left of the directed line a->b"""
    return clip(pts, a, (-(b[1] - a[1]), b[0] - a[0]))

def wedge(x0, x1, y, up=True, l=40, r=40, h=80, tip=14, sl=0.0, k=0.36):
    """a wedge serif on the end of a stem that spans x0..x1 and ends at y; the stem runs upward (up) or downward from y.
    l / r: how far the serif reaches past each side; h: how far up the stem the bracket runs; sl: the stem's lean (dx/dy)."""
    d = 1 if up else -1
    X = lambda x, yy: x + sl * (yy - y)
    A = (X(x0, y + d * h), y + d * h); B = (X(x1, y + d * h), y + d * h)
    pts = [A]
    if l > 0:
        P = (x0 - l, y + d * tip); M = ((A[0] + P[0]) / 2, (A[1] + P[1]) / 2); K = (X(x0, y + d * tip), y + d * tip)
        c = (M[0] + 2 * k * (K[0] - M[0]), M[1] + 2 * k * (K[1] - M[1]))
        pts += qbez(A, c, P)[1:] + [(x0 - l, y)]
    else: pts += [(x0, y)]
    if r > 0:
        P = (x1 + r, y + d * tip); M = ((B[0] + P[0]) / 2, (B[1] + P[1]) / 2); K = (X(x1, y + d * tip), y + d * tip)
        c = (M[0] + 2 * k * (K[0] - M[0]), M[1] + 2 * k * (K[1] - M[1]))
        pts += [(x1 + r, y)] + qbez(P, c, B)
    else: pts += [(x1, y), B]
    return pts

def swap(pts): return [(y, x) for x, y in pts]

def spline(pts, n=220):
    """smooth curve through (x, y, w) points; returns n+1 samples"""
    a = np.array(pts, float)
    k = min(3, len(pts) - 1)
    tck, u = splprep([a[:, 0], a[:, 1], a[:, 2]], s=0, k=k)
    x, y, w = splev(np.linspace(0, 1, n + 1), tck)
    return list(zip(x, y, w))

def ribbon(g, samples):
    """fill a ribbon along (x, y, w) samples, cut square to the line at both ends"""
    P = samples; n = len(P); L, R = [], []
    for i, (x, y, w) in enumerate(P):
        a = P[max(0, i - 1)]; b = P[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln, dx / ln
        L.append((x + nx * w / 2, y + ny * w / 2)); R.append((x - nx * w / 2, y - ny * w / 2))
    for i in range(n - 1): g.add([L[i], L[i + 1], R[i + 1], R[i]])
    return g

def stroke(g, pts, n=220): return ribbon(g, spline(pts, n))

def arcpts(cx, cy, rx, ry, a0, a1, tk, hl, n=9, p=1.5, w0=None, w1=None):
    """(x, y, w) points along an ellipse arc; upright parts get tk, level parts get hl"""
    out = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        tx, ty = -rx * math.sin(a), ry * math.cos(a); ln = math.hypot(tx, ty) or 1
        out.append([cx + rx * math.cos(a), cy + ry * math.sin(a), hl + (tk - hl) * abs(ty / ln) ** p])
    if w0 is not None: out[0][2] = w0
    if w1 is not None: out[-1][2] = w1
    return [tuple(q) for q in out]

def disc(g, cx, cy, r, n=64): return g.add(sell(cx, cy, r, r, 0, 360, 2.0, n))
