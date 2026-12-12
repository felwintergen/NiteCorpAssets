"""The NiteCorp .notdef (Chief 2026-12-12): a box with the font's own "?" inside it, in the font's style.

The box is 420 wide and cap-height tall with a 50-unit wall (the kit's old plain box), all at 1000 units per em and scaled to the font's own; the "?" is the font's own glyph,
scaled to 70% of the box's inside height and centered in it. A font without a "?" keeps the plain box.
"""
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

ADV, X0, W, WALL, FILL = 540, 60, 420, 50, 0.70

def box(cap, u=1.0):
    """outer wall clockwise, inner wall counter-clockwise (the hole)"""
    x0, w, wall = round(X0 * u), round(W * u), round(WALL * u)
    outer = [(x0, 0), (x0, cap), (x0 + w, cap), (x0 + w, 0)]
    inner = [(x0 + wall, wall), (x0 + w - wall, wall), (x0 + w - wall, cap - wall), (x0 + wall, cap - wall)]
    return outer, inner

def fit(qb, cap, u=1.0):
    """scale and offset that put a "?" with bounds qb in the middle of the box's inside"""
    x0, y0, x1, y1 = qb; ih = cap - 2 * WALL * u; iw = (W - 2 * WALL) * u
    s = min(FILL * ih / (y1 - y0), 0.9 * iw / (x1 - x0))
    cx, cy = (X0 + W / 2) * u, cap / 2
    return s, cx - s * (x0 + x1) / 2, cy - s * (y0 + y1) / 2

def apply(f, cap=None):
    """rebuild .notdef in a fontTools TTFont from its own "?"; returns True when the "?" was used"""
    u = f['head'].unitsPerEm / 1000; cap = cap or getattr(f['OS/2'], 'sCapHeight', 0) or round(700 * u)
    gs = f.getGlyphSet(); cm = f.getBestCmap(); q = cm.get(ord('?'))
    pen = TTGlyphPen(gs)
    for c in box(cap, u):
        pen.moveTo(c[0]); [pen.lineTo(p) for p in c[1:]]; pen.closePath()
    used = False
    if q and q in gs:
        bp = BoundsPen(gs); gs[q].draw(bp)
        if bp.bounds:
            s, dx, dy = fit(bp.bounds, cap, u); gs[q].draw(TransformPen(pen, (s, 0, 0, s, dx, dy))); used = True
    g = pen.glyph(); f['glyf']['.notdef'] = g; g.recalcBounds(f['glyf'])
    f['hmtx']['.notdef'] = (round(ADV * u), g.xMin if g.numberOfContours else 0)
    return used
