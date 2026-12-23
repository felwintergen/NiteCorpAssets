"""(2.5.0) Family specimen: one sheet for a whole font family, made to share (Chief 2026-12-18: "make better specimens for
families to share", all NiteCorp families, and "fontkit gets this ability").

Writes <Family>-family-specimen.pdf (page 1: every style of the family; then one page per style: the full character set and a
size waterfall) and <Family>-family-specimen.png (page 1, 2400 px wide). Every letter is drawn from the built .ttf (rule 17)
as vector outlines, with the font's own kerning, so the PDF prints crisp at any size. The labels are set in NiteType.
"""
import os, glob, math, subprocess, tempfile
from PIL import ImageFont
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from reportlab.pdfgen import canvas as rlcanvas
from . import design

W, H = 792.0, 612.0                                   # the page being drawn (points): US Letter landscape for the PDF, square for the PNG
LETTER, SQUARE = (792.0, 612.0), (720.0, 720.0)      # (2.6.0) the PNG is page 1 on a square page, 2400 x 2400 (Chief 2026-12-18)


def set_page(size):
    global W, H
    W, H = size
NAVY, DEEP, GOLD, PALE, DIM = (0.043, 0.086, 0.157), (0.067, 0.122, 0.208), (0.831, 0.686, 0.216), (0.886, 0.839, 0.706), (0.55, 0.56, 0.60)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABEL = os.path.join(os.path.dirname(HERE), 'fonts', 'NiteType', 'NiteType-Regular.ttf')   # (2.13.0) from NiteCorpAssets' fonts folder; the kit holds no fonts
MADE_WITH = 'Made with NiteCorp fontkit.'
PANGRAM = 'The quick brown fox jumps over the lazy dog'
PANGRAM_CAPS = 'THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG'
PUNCT = '.,:;!?\'"\u2018\u2019\u201c\u201d()[]{}<>-\u2013\u2014/\\|+=_*#%$&@^`~\u00a9\u00ae\u2122'


class Face:
    """A font, its outlines in font units and pair kerning (measured with RAQM at size = UPM, so units are exact)."""
    _cache = {}

    def __new__(cls, path):
        if path not in cls._cache:
            o = super().__new__(cls); o._load(path); cls._cache[path] = o
        return cls._cache[path]

    def _load(self, path):
        self.path = path; self.tt = TTFont(path); self.upm = self.tt['head'].unitsPerEm
        self.cmap = self.tt.getBestCmap(); self.gs = self.tt.getGlyphSet(); self.hmtx = self.tt['hmtx']
        self.pil = ImageFont.truetype(path, self.upm, layout_engine=ImageFont.Layout.RAQM)
        n = {r.nameID: str(r) for r in self.tt['name'].names if r.platformID == 3}
        self.names = n; self.full = n.get(4) or n.get(1) or os.path.basename(path)
        self.family = n.get(16) or n.get(1) or self.full; self.style = n.get(17) or n.get(2) or 'Regular'
        self.version = (n.get(5) or '').replace('Version ', '').split(';')[0].strip()
        o = self.tt['OS/2']; self.cap = getattr(o, 'sCapHeight', 0) or self._top('H') or self.upm * 0.7
        self.xh = getattr(o, 'sxHeight', 0) or self._top('x') or self.cap * 0.7
        self.has_lower = 'a' in self.has_chars('a') and self.cmap.get(ord('a')) != self.cmap.get(ord('A')) and not self._same('a', 'A')

    def _top(self, ch):
        g = self.cmap.get(ord(ch))
        if not g: return 0
        from fontTools.pens.boundsPen import BoundsPen
        b = BoundsPen(self.gs); self.gs[g].draw(b); return b.bounds[3] if b.bounds else 0

    def _same(self, a, b):
        from fontTools.pens.recordingPen import RecordingPen
        ra, rb = RecordingPen(), RecordingPen(); self.gs[self.cmap[ord(a)]].draw(ra); self.gs[self.cmap[ord(b)]].draw(rb)
        return ra.value == rb.value

    def has_chars(self, text):
        return ''.join(c for c in text if c == ' ' or ord(c) in self.cmap)

    def layout(self, text):
        """[(glyph, x)] in font units, kerning included, and the total advance."""
        text = self.has_chars(text); out = []
        for i, ch in enumerate(text):
            x = self.pil.getlength(text[:i + 1]) - self.pil.getlength(ch)
            out.append((self.cmap.get(ord(ch)), x))
        return out, (self.pil.getlength(text) if text else 0)

    def width(self, text, size, track=0):
        t = self.has_chars(text); return self.layout(t)[1] * size / self.upm + track * max(len(t) - 1, 0)


class _Pen(BasePen):
    def __init__(self, gs, path, x, y, s):
        super().__init__(gs); self.p, self.x, self.y, self.s = path, x, y, s
    def _t(self, pt): return self.x + pt[0] * self.s, self.y + pt[1] * self.s
    def _moveTo(self, pt): self.p.moveTo(*self._t(pt))
    def _lineTo(self, pt): self.p.lineTo(*self._t(pt))
    def _curveToOne(self, a, b, c): self.p.curveTo(*self._t(a), *self._t(b), *self._t(c))
    def _closePath(self): self.p.close()


EL = {}                                                # (2.10.0) the specimen's elements: shown, colour, size (Chief 2026-12-19:
ELEMENTS = ['background', 'pattern', 'border', 'accent', 'header', 'title', 'rule', 'labels', 'samples', 'glyphs', 'confusables', 'panel', 'footer']
#                                                        "elements of the specimen in fontkit: can be turned on/off, recolored, resized")
def on(name): return EL.get(name, {}).get('show', True)
def ecol(name, default):
    v = EL.get(name, {}).get('color'); return rgb(tuple(v)) if v else default
def esz(name, v): return v * float(EL.get(name, {}).get('scale', 1))


SHOWN = {}                                             # (2.6.1) glyphs drawn so far on the page, per font


def text(c, face, s, x, y, size, color, track=0, align='left', maxw=None, cut=False):
    """Draw text as outlines; y is the baseline. Shrinks to maxw. Returns (width drawn, size used)."""
    s = face.has_chars(s)
    SHOWN.setdefault(face.path, set()).update(face.cmap.get(ord(ch)) for ch in s if ch != ' ')
    if maxw and cut:                                       # keep the size, end the line at a word that fits
        while face.width(s, size, track) > maxw and ' ' in s: s = s.rsplit(' ', 1)[0].rstrip(',.;:')
    if maxw:
        while face.width(s, size, track) > maxw and size > 4: size *= 0.97
    w = face.width(s, size, track)
    if align == 'center': x -= w / 2
    elif align == 'right': x -= w
    sc = size / face.upm; glyphs, _ = face.layout(s); p = c.beginPath()
    for i, (g, gx) in enumerate(glyphs):
        if g: face.gs[g].draw(_Pen(face.gs, p, x + gx * sc + track * i, y, sc))
    c.setFillColorRGB(*color); c.drawPath(p, stroke=0, fill=1, fillMode=1)    # nonzero winding, as TrueType
    return w, size


def _sample(face, T=None):
    if T and T.get('sample'): return face.has_chars(T['sample'])
    return PANGRAM if face.has_lower else PANGRAM_CAPS


def rgb(t): return tuple(v / 255.0 for v in t)


# Each family keeps the colours and the look of its own specimen (Chief 2026-12-18: "they can keep their unique color schemes
# and layouts"). bg / ink (samples) / title / dim / rule / panel (confusables strip) / accent (small labels), the frame, and the
# family's own extra panel (Chief 2026-12-18: Militaire keeps its cream, NiteZen tea-house green, CorpGrid gray): CorpGrid's hazard stripe, Militaire's label colours, NiteZen's shop signs.
NAVYGOLD = dict(bg=(11, 22, 40), ink=(227, 215, 184), title=(197, 166, 64), dim=(140, 146, 160), rule=(197, 166, 64), panel=(33, 44, 62),
                accent=(197, 166, 64), frame='double', align='center', labels='own-lab')
THEMES = {
    'Valorious': dict(NAVYGOLD, pattern=('lattice', (21, 36, 62))),
    'CorpGrid': dict(bg=(46, 48, 52), ink=(242, 237, 225), title=(242, 237, 225), dim=(170, 173, 178), rule=(92, 96, 102), panel=(34, 36, 40),
                     accent=(228, 186, 82), frame='corners', grid=(56, 58, 63), maker_under=True, extra='hazard', labels='own'),
    'Militaire': dict(bg=(214, 204, 182), pattern=('topo', (201, 190, 166)), ink=(20, 20, 20), title=(20, 20, 20), dim=(90, 90, 90), rule=(40, 40, 40), panel=(194, 184, 160),
                      accent=(60, 60, 60), frame='rules', maker_under=True, extra='labels', labels='own'),
    'NiteZen': dict(bg=(22, 64, 47), ink=(240, 230, 190), title=(240, 230, 190), dim=(170, 186, 160), rule=(200, 170, 80), panel=(15, 48, 35), accent=(216, 186, 100), pattern=('waves', (28, 74, 55)),
                    frame='rules', maker_under=True, extra='signs', labels='own'),
    'NiteBlock': dict(bg=(255, 255, 255), ink=(0, 0, 0), title=(0, 0, 0), dim=(110, 110, 110), rule=(0, 0, 0), panel=(233, 233, 233),
                      accent=(90, 90, 90), frame='none', labels='own'),
    'NiteLetter': dict(bg=(255, 255, 255), ink=(0, 0, 0), title=(0, 0, 0), dim=(110, 110, 110), rule=(204, 204, 204), panel=(233, 233, 233),
                       accent=(128, 128, 128), frame='none', sample='NiteCorp\u2122  The quick brown fox jumps over the lazy dog'),
    'NiteType': dict(bg=(0, 0, 0), ink=(255, 255, 255), title=(255, 255, 255), dim=(155, 155, 155), rule=(65, 65, 65), panel=(22, 22, 22),
                     accent=(155, 155, 155), frame='none', sample='NiteCorp\u2122  The quick brown fox jumps over the lazy dog'),
    'NiteStone': dict(bg=(18, 22, 30), ink=(235, 235, 235), title=(235, 235, 235), dim=(154, 155, 156), rule=(40, 44, 52), panel=(40, 44, 52),
                      accent=(212, 203, 174), frame='none', sample='VERIDIAN POLICE  The quick brown fox jumps over the lazy dog'),
    'Vascaro': dict(bg=(255, 255, 255), ink=(0, 0, 0), title=(0, 0, 0), dim=(110, 110, 110), rule=(204, 203, 201), panel=(233, 233, 233),
                    accent=(139, 127, 100), frame='none', sample="Vascaro's Pizzeria  Fresh Slices  Main St  Open 24/7"),
}
# Veridian (2.9.1): the navy-and-gold look on a dark gray page (Chief 2026-12-19: "for veridian: i want canvas halftone ticket stamp
# specimen, dark gray background"; the design itself is in fonts/Veridian/font.json "specimen")
THEMES['Veridian'] = dict(NAVYGOLD, align='left', bg=(24, 25, 28), panel=(40, 42, 47), caps_beside=True)   # darker gray (Chief 2026-12-19: "darker gray")
for _n in ('Veridian Premium', 'Veridian Modified', 'Kirovna Serif'):
    THEMES[_n] = dict(bg=(236, 232, 222), ink=(20, 20, 20), title=(20, 20, 20), dim=(90, 90, 90), rule=(160, 158, 151), panel=(214, 210, 200),
                      accent=(64, 63, 62), frame='rules', labels='own')
THEMES['Kirovna Serif'] = dict(THEMES['Kirovna Serif'], bg=(236, 233, 226), panel=(214, 211, 204))
CONF_CAPS, CONF_LOW = 'B8  D0  O0Q  S5  I1  Z2  6G9  A4  E3', 'Il1|  rn m  cl d  vv w  O0o  a o  e c  g q  u v  h b'


def _frame(c, T, page, pages, lab, foot_l, foot_r):
    if on('background'): design.background(c, T, W, H)      # (2.9.0) solid, gradient, vignette or a texture
    else: c.setFillColorRGB(*rgb(T['bg'])); c.rect(0, 0, W, H, stroke=0, fill=1)
    pat = T.get('pattern') if on('pattern') else None
    if pat and pat[0] in design.OLD_PATTERNS:                                                # a simple background design, low contrast (Chief 2026-12-18)
        kind, col = pat; c.setStrokeColorRGB(*rgb(col)); c.saveState()
        if kind == 'hatch':                                # Militaire: diagonal stencil-tape lines
            c.setLineWidth(5)
            for k in range(-int(H), int(W), 22): c.line(k, 0, k + H, H)
        elif kind == 'topo':                               # Militaire: map contour lines
            import numpy as np
            from skimage import measure
            gx, gy = np.meshgrid(np.linspace(0, 1, 200), np.linspace(0, 0.773, 155)); rnd = np.random.RandomState(7); z = np.zeros_like(gx)
            for _ in range(9):
                fx, fy, ph, a = rnd.uniform(1.5, 5), rnd.uniform(1.5, 5), rnd.uniform(0, 6.3), rnd.uniform(0.5, 1)
                z += a * np.sin(fx * 6.28 * gx + ph) * np.cos(fy * 6.28 * gy + ph * 0.7)
            c.setLineWidth(0.9)
            for k, lv in enumerate(np.linspace(z.min(), z.max(), 26)[1:-1]):
                c.setLineWidth(1.6 if k % 5 == 0 else 0.8)
                for ct in measure.find_contours(z, lv):
                    p = c.beginPath(); pts = [(q[1] / 199 * W, q[0] / 154 * H) for q in ct]
                    p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; c.drawPath(p, stroke=1, fill=0)
        elif kind == 'lattice':                            # Valorious: an engraved diamond lattice
            c.setLineWidth(0.7)
            for k in range(-int(H), int(W) + int(H), 26): c.line(k, 0, k + H, H); c.line(k, H, k + H, 0)
        elif kind == 'waves':                              # NiteZen: rows of overlapping wave scales
            c.setLineWidth(1.3); r = 22
            for row, yy in enumerate(range(-r, int(H) + r, r // 2)):
                for xx in range(-2 * r + (r if row % 2 else 0), int(W) + 2 * r, 2 * r):
                    for rr in (r, r * 0.68, r * 0.36): c.arc(xx - rr, yy - rr, xx + rr, yy + rr, 0, 180)
        c.restoreState()
    if on('pattern'): design.pattern(c, T, W, H)
    if on('accent'): design.accent_under(c, T, W, H)   # (2.9.0) the new patterns and the band / slash accents
    if T.get('grid'):
        c.setStrokeColorRGB(*rgb(T['grid'])); c.setLineWidth(0.4)
        for gx in range(0, int(W), 24): c.line(gx, 0, gx, H)
        for gy in range(0, int(H), 24): c.line(0, gy, W, gy)
    Tb = dict(T); bc = EL.get('border', {}).get('color')
    if bc: Tb['rule'] = Tb['accent'] = tuple(bc)
    if not on('border'): Tb['frame'] = 'none'
    c.setStrokeColorRGB(*rgb(Tb['rule']))
    if Tb['frame'] == 'double':
        c.setLineWidth(1.2); c.rect(18, 18, W - 36, H - 36); c.setLineWidth(0.4); c.rect(23, 23, W - 46, H - 46)
    elif Tb['frame'] == 'corners':
        c.setStrokeColorRGB(*rgb(Tb['accent'])); c.setLineWidth(1.5)
        for x, y, dx, dy in ((20, 20, 1, 1), (W - 20, 20, -1, 1), (20, H - 20, 1, -1), (W - 20, H - 20, -1, -1)):
            c.line(x, y, x + 26 * dx, y); c.line(x, y, x, y + 26 * dy)
    design.border(c, Tb, W, H)                             # (2.9.0) the new borders
    if T.get('accent_kind') == 'ribbon' and on('accent'): design.accent_over(c, T, W, H, lab, {}, text)
    if on('rule'): c.setStrokeColorRGB(*ecol('rule', rgb(T['rule']))); c.setLineWidth(0.6 if T['frame'] != 'rules' else 1.2); c.line(40, 52, W - 40, 52)
    if not on('footer'): return
    # (2.9.3) the bottom line: left, middle and right all the left text's size, colour and spacing, on one baseline (Chief
    # 2026-12-19: "top text and bottom text: same size/color and lined up with left top/bottom text by default")
    col = ecol('footer', rgb(T['accent'] if T['frame'] != 'none' else T['ink'])); tr = 1.2; sz = esz('footer', 8.5)
    right = foot_r + ('   \u2022   %d / %d' % (page, pages) if pages > 1 else '')
    while sz > 5:                                          # one size for all three, the largest that fits without touching
        wl, wm, wr = (lab.width(t, sz, tr) for t in (foot_l, MADE_WITH, right))
        if 40 + wl + 14 <= W / 2 - wm / 2 and W / 2 + wm / 2 + 14 <= W - 40 - wr: break
        sz -= 0.25
    text(c, lab, foot_l, 40, 36, sz, col, tr)
    text(c, lab, MADE_WITH, W / 2, 36, sz, col, tr, 'center')   # (2.9.1) "Made with NiteCorp fontkit." (Chief 2026-12-19)
    text(c, lab, right, W - 40, 36, sz, col, tr, 'right')


def _confusables(c, T, faces, lab, y_top):
    """The CONFUSABLES strip, one line per style, as on every font's own specimen. Returns its height."""
    h = 16 + 14 * len(faces)
    if not on('confusables'): return 0
    c.setFillColorRGB(*rgb(T['panel'])); c.rect(40, y_top - h, W - 80, h, stroke=0, fill=1)
    text(c, lab, 'CONFUSABLES', 48, y_top - 10, 6, rgb(T['dim']), 1)
    for k, f in enumerate(faces):
        y = y_top - 22 - k * 14
        text(c, lab, (f.full[:-8] if f.full.endswith(' Regular') else f.full), 48, y, 6.5, rgb(T['dim']), 0.2, maxw=110)
        t = CONF_CAPS + ('      ' + CONF_LOW if f.has_lower else '')
        text(c, f, t, 170, y, esz('confusables', 10), ecol('confusables', rgb(T['ink'])), 0.5, maxw=W - 220)
    return h


def _extra(c, T, faces, lab, y_top, h):
    """The family's own panel, in its main style."""
    f = faces[0]; x = 40
    if not on('panel'): return
    if T.get('extra') == 'hazard':
        w = W - 80; c.saveState(); p = c.beginPath(); p.rect(x, y_top - 14, w, 14); c.clipPath(p, stroke=0)
        c.setFillColorRGB(*rgb((228, 186, 82))); c.rect(x, y_top - 14, w, 14, stroke=0, fill=1); c.setFillColorRGB(*rgb((26, 26, 28)))
        for sx in range(int(x) - 20, int(x + w) + 20, 20):
            q = c.beginPath(); q.moveTo(sx, y_top - 14); q.lineTo(sx + 10, y_top - 14); q.lineTo(sx + 24, y_top); q.lineTo(sx + 14, y_top); q.close(); c.drawPath(q, stroke=0, fill=1)
        c.restoreState()
        boxes = [((95, 101, 72), (235, 213, 158), 'NITECORP LOGISTICS  FRAGILE'), ((151, 156, 162), (26, 26, 28), 'LOCKER 07  ENTRY TEAM'), ((26, 26, 28), (228, 186, 82), 'KEEP CLEAR  VEHICLE BAY 3')]
        bw = (w - 20) / 3
        for k, (bg, ink, t) in enumerate(boxes):
            bx = x + k * (bw + 10); c.setFillColorRGB(*rgb(bg)); c.rect(bx, y_top - h, bw, h - 22, stroke=0, fill=1)
            text(c, f, t, bx + bw / 2, y_top - 22 - (h - 22) / 2 - 7, 18, rgb(ink), 1, 'center', maxw=bw - 16)
    elif T.get('extra') == 'labels':
        tiles = [((252, 204, 24), (20, 20, 20), 'FLASH GRENADE'), ((184, 34, 28), (250, 205, 195), 'TEAR GAS'), ((168, 52, 36), (250, 215, 200), 'CAUTION'), ((30, 72, 140), (215, 228, 250), 'TRAINING')]
        bw = (W - 80 - 30) / 4
        for k, (bg, ink, t) in enumerate(tiles):
            bx = x + k * (bw + 10); c.setFillColorRGB(*rgb(bg)); c.rect(bx, y_top - h, bw, h, stroke=0, fill=1)
            ff = faces[min(k, len(faces) - 1)]
            text(c, ff, t, bx + 8, y_top - 22, 17, rgb(ink), 0.5, maxw=bw - 16)
            text(c, ff, ['DISTRACTION DEVICE', 'RIOT CONTROL AGENT', 'KEEP AWAY FROM FACE', 'INERT PRACTICE DEVICE'][k], bx + 8, y_top - 38, 9, rgb(ink), 0.3, maxw=bw - 16)
            text(c, ff, 'LOT 26-11   PRODUCT OF NITECORP, LLC', bx + 8, y_top - h + 8, 6.5, rgb(ink), 0.3, maxw=bw - 16)
    elif T.get('extra') == 'signs':
        signs = [((106, 30, 26), (242, 210, 122), (216, 168, 64), 'RED LANTERN', 3), ((26, 26, 28), (255, 106, 74), (200, 58, 42), 'NOODLES', 2),
                 ((26, 26, 28), (242, 210, 122), (216, 168, 64), '1127', 1.2), ((20, 60, 44), (240, 230, 190), (200, 170, 80), 'TEA HOUSE', 2.4)]
        tot = sum(s[4] for s in signs); avail = W - 80 - 10 * (len(signs) - 1); bx = x
        for bg, ink, rim, t, wt in signs:
            bw = avail * wt / tot; c.setFillColorRGB(*rgb(bg)); c.rect(bx, y_top - h, bw, h, stroke=0, fill=1)
            c.setStrokeColorRGB(*rgb(rim)); c.setLineWidth(2.5); c.rect(bx + 4, y_top - h + 4, bw - 8, h - 8)
            text(c, f, t, bx + bw / 2, y_top - h / 2 - 9, 26, rgb(ink), 1, 'center', maxw=bw - 24); bx += bw + 10


def not_shown(f):
    """(2.6.1) the glyphs of f not already shown in the demonstrations above (Chief 2026-12-18: "gylph lists: only ones that arent
    shown in the above demonstrations")"""
    seen = SHOWN.get(f.path, set()); return [g for g in every_glyph(f) if g not in seen]


def every_glyph(f):
    """(2.6.0) every glyph in the font that has ink, in the font's own order (Chief 2026-12-18: "specimens should show every glyph in the font")"""
    from fontTools.pens.boundsPen import BoundsPen
    out = []
    for n in f.tt.getGlyphOrder():
        b = BoundsPen(f.gs); f.gs[n].draw(b)
        if b.bounds: out.append(n)
    return out


def glyph_grid(c, f, T, names, x0, ytop, w, h, label=None, lab=None, min_cell=0):
    """Every glyph in names, in a grid of square cells as big as fit in w x h. Returns how many were drawn (all, unless the cell would
    be smaller than min_cell: then as many as fit at min_cell, the rest go on the next page)."""
    if label and on('labels'): text(c, lab, label, x0, ytop - 8, esz('labels', 7), ecol('labels', rgb(T['accent'])), 1.4)
    if label: ytop -= 16; h -= 16
    if not on('glyphs'): return len(names)
    n = len(names); cell = 0
    for cols in range(1, n + 1):
        sz = w / cols
        if math.ceil(n / cols) * sz <= h: cell = sz; break
    if cell < min_cell:
        cell = min_cell; cols = int(w // cell); n = min(n, cols * int(h // cell))
    asc, desc = f.tt['hhea'].ascent, f.tt['hhea'].descent; k = cell * 0.74 / max(asc - desc, 1)
    from fontTools.pens.boundsPen import BoundsPen
    widest = 1
    for g in names[:n]:                                   # (2.7.0) one size for every glyph in the list, so a wide glyph is not
        b = BoundsPen(f.gs); f.gs[g].draw(b); widest = max(widest, b.bounds[2] - b.bounds[0])   # drawn smaller (its dots and
    k = min(k, cell * 0.86 / widest) * min(float(EL.get('glyphs', {}).get('scale', 1)), 1.15)                      # serifs sat lower than its neighbours'); Chief 2026-12-18
    c.setStrokeColorRGB(*rgb(T['panel'])); c.setLineWidth(0.5)
    for i, g in enumerate(names[:n]):
        cx, cy = x0 + (i % cols) * cell, ytop - (i // cols + 1) * cell
        c.rect(cx + 0.5, cy + 0.5, cell - 1, cell - 1, stroke=1, fill=0)
        adv = f.hmtx[g][0] if g in f.hmtx.metrics else f.upm / 2
        from fontTools.pens.boundsPen import BoundsPen
        b = BoundsPen(f.gs); f.gs[g].draw(b); bx0, _, bx1, _ = b.bounds
        kk = k
        p = c.beginPath(); f.gs[g].draw(_Pen(f.gs, p, cx + cell / 2 - (bx0 + bx1) / 2 * kk, cy + cell * 0.13 - desc * kk, kk))
        c.setFillColorRGB(*ecol('glyphs', rgb(T['ink']))); c.drawPath(p, stroke=0, fill=1, fillMode=1)
    return n


def overview(c, faces, meta, lab, pages, T, grid=False):
    fam = meta['family']; head = faces[0]; n = len(faces)
    _frame(c, T, 1, pages, lab, meta['maker'], meta['license'])
    acc, ink, dim = rgb(T['accent']), rgb(T['ink']), rgb(T['dim'])
    hc, hs = ecol('header', acc), esz('header', 9)
    if on('header'): text(c, lab, 'FONT FAMILY', 40, H - 52, hs, hc, 2.2)
    info = '%s   \u2022   %d STYLE%s' % (('VERSION ' + meta['version']) if meta['version'] else '', n, '' if n == 1 else 'S')
    if on('header'): text(c, lab, info.strip(' \u2022'), W - 40 - (26 if T.get('accent_kind') == 'ribbon' else 0), H - 52, hs, hc, 2.2, 'right')   # (2.9.3) as the left text
    room = design.stamp_room(T) if on('accent') else 0
    tc, ts = ecol('title', rgb(T['title'])), esz('title', 64)
    if on('title'):
        if T.get('align') == 'center': text(c, head, fam.upper() if not head.has_lower else fam, (W - room) / 2, H - 128, ts, tc, 6, 'center', maxw=W - 80 - room)
        else: text(c, head, fam, 40, H - 128, ts, tc, 0, maxw=W - 80 - room)
        if T.get('maker_under'): text(c, head, meta['maker'], 42, H - 148, 11, acc, 1, maxw=W / 2)
    if on('rule'): c.setStrokeColorRGB(*ecol('rule', rgb(T['rule']))); c.setLineWidth(1.2 if T['frame'] == 'rules' else 0.6); c.line(40, H - 162, W - 40, H - 162)
    top, bot = H - 176, 66
    pending = None
    if grid:                                               # (2.6.0) the square PNG: the main style's other glyphs under the styles
        fixed = (16 + 14 * n + 10 + (84 if T.get('extra') else 0)) if n <= 3 else 0
        gh = (top - bot - fixed) * 0.52; pending = (bot + fixed + gh + 8, gh)
        if n <= 3:
            bot += _confusables(c, T, faces, lab, bot + 16 + 14 * n) + 10
            if T.get('extra'): eh = 70; _extra(c, T, faces, lab, bot + eh, eh); bot += eh + 14
        bot += gh + 12
        SHOWN.clear()                                      # only what the style rows above show counts
    elif n <= 3:                                             # room for the family's own panel and the confusables strip
        bot += _confusables(c, T, faces, lab, bot + 16 + 14 * n) + 10
        if T.get('extra'): eh = 70; _extra(c, T, faces, lab, bot + eh, eh); bot += eh + 14
    row = (top - bot) / n
    for i, f in enumerate(faces):
        y0 = top - i * row
        tag = (f.full[:-8] if f.full.endswith(' Regular') else f.full).upper()
        if on('labels'): text(c, lab, tag, 40, y0 - 11, esz('labels', 7.5), ecol('labels', acc), 1.4, maxw=W - 80)
        ink = ecol('samples', rgb(T['ink'])); big0 = None
        caps, low, figs = f.has_chars('ABCDEFGHIJKLMNOPQRSTUVWXYZ'), f.has_chars('abcdefghijklmnopqrstuvwxyz') if f.has_lower else '', f.has_chars('0123456789')
        extra = [l for l in (caps, low, figs + '  ' + f.has_chars('&@$%#?!')) if l.strip()]
        big = min(row * 0.46, 54)
        if row > 140: big = min(row * 0.24, 60)
        big = esz('samples', big)
        if 140 < row <= 220: extra = [caps, (low + '  ' if low else '') + figs]
        yb = y0 - 13 - big * f.cap / f.upm * 1.18 - 4
        if not on('samples'): pass
        elif T.get('caps_beside') and f.has_lower:          # (2.9.2) the sentence in lowercase and in capitals side by side, a divider
            half = (W - 80 - 24) / 2                       # between (Chief 2026-12-19: "veridian specimen: have capitalized sentences
            low = _sample(f, T); caps = f.has_chars(low.upper())   # next to the lowercase ones, separated by divider")
            sz = big                                        # one size for both halves, the largest that fits each
            while (f.width(low, sz) > half or f.width(caps, sz) > half) and sz > 4: sz *= 0.97
            text(c, f, low, 40, yb, sz, ink, 0); text(c, f, caps, 40 + half + 24, yb, sz, ink, 0)
            c.setStrokeColorRGB(*rgb(T['rule'])); c.setLineWidth(0.8)
            mx = 40 + half + 12; c.line(mx, yb - sz * 0.25, mx, yb + sz * f.cap / f.upm * 1.1)
        else:
            text(c, f, _sample(f, T), 40, yb, big, ink, 0, maxw=W - 80)
        if not on('samples'): pass
        elif row > 140:
            room = yb - (y0 - row + 14); step = room / len(extra); sz = min(step * 0.62 * f.upm / max(f.cap, 1), 40)
            for k, l in enumerate(extra): text(c, f, l, 40, yb - step * (k + 1) + step * 0.2, sz, dim, 1, maxw=W - 80)
        elif row > 70:
            small = min(row * 0.17, 15)
            text(c, f, caps + '  ' + (low + '  ' if low else '') + figs, 40, yb - small * 1.55, small, dim, 0.3, maxw=W - 80)
        if i < n - 1 and on('rule'):
            c.setStrokeColorRGB(*ecol('rule', rgb(T['panel']))); c.setLineWidth(0.8); c.line(40, y0 - row + 4, W - 40, y0 - row + 4)
    if pending:
        g = not_shown(head)
        if g:
            lbl = 'MORE GLYPHS  \u2022  %s  \u2022  %d NOT SHOWN ABOVE' % ((head.full[:-8] if head.full.endswith(' Regular') else head.full).upper(), len(g))
            glyph_grid(c, head, T, g, 40, pending[0], W - 80, pending[1], lbl, lab)
    if T.get('accent_kind') == 'stamp' and on('accent'): design.accent_over(c, T, W, H, lab, meta, text)


def style_pages(c, f, meta, lab, page, pages, T):
    """(2.6.0) A style's pages fill the whole page (Chief 2026-12-18: "pdf pages can take up one whole page"): every glyph in the
    font in a grid, then the sizes and the CONFUSABLES strip. Returns how many pages it used."""
    acc, ink, dim = rgb(T['accent']), rgb(T['ink']), rgb(T['dim'])
    used = 0; first = True; names = None
    while first or names:
        _frame(c, T, page + used, pages, lab, meta['maker'], meta['license'])
        name = (f.full[:-8] if f.full.endswith(' Regular') else f.full).upper()
        if on('header'):
            text(c, lab, name + ('' if first else '  (CONTINUED)'), 40, H - 52, esz('header', 9), ecol('header', acc), 2.2, maxw=W / 2)
            text(c, lab, meta['family'].upper() + ('  ' + meta['version'] if meta['version'] else ''), W - 40, H - 52, esz('header', 9), ecol('header', acc), 2.2, 'right')   # (2.9.3) as the left text
        foot = 66 + 30 + 132                                  # the sizes band and the confusables strip under the grid
        gtop = H - 66
        if first:                                             # (2.6.1) the demonstrations: capitals, lowercase, figures and marks
            SHOWN.clear()
            demo = [f.has_chars('ABCDEFGHIJKLMNOPQRSTUVWXYZ'), f.has_chars('abcdefghijklmnopqrstuvwxyz') if f.has_lower else '',
                    f.has_chars('0123456789') + '  ' + f.has_chars('.,:;!?\'"-()&@#$%/*+=')]
            for line in [d for d in demo if d.strip()]:
                if on('samples'): _, used_sz = text(c, f, line, 40, gtop - 30 * f.cap / f.upm - 6, esz('samples', 30), ecol('samples', ink), 2, maxw=W - 80)
                gtop -= 30 * f.cap / f.upm + 20
            names = not_shown(f); gtop -= 6
        if names:
            label = 'MORE GLYPHS  \u2022  %d NOT SHOWN ABOVE' % len(names) if first else 'MORE GLYPHS (CONTINUED)'
            k = glyph_grid(c, f, T, names, 40, gtop, W - 80, gtop - foot - 10, label, lab, min_cell=26)
            names = names[k:]
        y = foot - 6
        if on('labels'): text(c, lab, 'SIZES', 40, y, esz('labels', 7.5), ecol('labels', acc), 1.6)
        s = f.has_chars('Veridian Police, a tactical game by NiteCorp. ' + PANGRAM + '.') if f.has_lower else f.has_chars('VERIDIAN POLICE, A TACTICAL GAME BY NITECORP. ' + PANGRAM_CAPS + '.')
        y -= 6
        for size in (30, 20, 13, 9):
            y -= size * f.cap / f.upm * 1.2 + 6
            if on('samples'): text(c, lab, '%d pt' % size, 40, y, 7, dim, 0.4); text(c, f, s, 80, y, size, ecol('samples', ink), 0, maxw=W - 120, cut=True)
        _confusables(c, T, [f], lab, 96)
        c.showPage(); used += 1; first = False
    return used


def order(faces):
    """Main styles before variants (True, Rough...), and in each group the regular weight first, then heavier, then lighter."""
    fam = os.path.commonprefix([f.full for f in faces]).strip()
    def key(f):
        words = f.full[len(fam):].split(); w = f.tt['OS/2'].usWeightClass
        variant = any(x in ('True', 'Rough', 'Grunge', 'Vigilant') for x in words)   # Vigilant: Veridian's serif styles, after Regular and Bold
        return (variant, 0 if w == 400 else (1 if w > 400 else 2), w if w > 400 else -w)
    return sorted(faces, key=key)


def make(ttfs, out_dir, meta):
    """ttfs: the family's .ttf files, main style first. meta: family, version, maker, license, description."""
    faces = order([Face(p) for p in ttfs]); T = dict(dict(NAVYGOLD, align='left'), **THEMES.get(meta['family'], {})) if meta.get('theme', True) else dict(NAVYGOLD)
    d = meta.get('design') or {}                           # (2.9.0) a design: only the parts asked for change the family's theme
    if d.get('bg'): T['bg_kind'] = design.check('bg', d['bg'])
    if d.get('pattern'): T['pattern'] = None if design.check('pattern', d['pattern']) == 'none' else (d['pattern'], None if d['pattern'] not in design.OLD_PATTERNS else design.toward(T['bg'], 0.06))
    if d.get('border'): T['frame'] = design.check('border', d['border'])
    if d.get('accent'): T['accent_kind'] = design.check('accent', d['accent'])
    EL.clear(); EL.update({k: v for k, v in (d.get('elements') or {}).items()})
    for k in EL:
        if k not in ELEMENTS: raise SystemExit('unknown specimen element %r: one of %s' % (k, ', '.join(ELEMENTS)))
    bgc = EL.get('background', {}).get('color')
    if bgc: T['bg'] = tuple(bgc)
    pc = EL.get('pattern', {})
    if T.get('pattern') and (pc.get('color') or pc.get('scale')): T['pattern'] = (T['pattern'][0], tuple(pc['color']) if pc.get('color') else T['pattern'][1]); T['pattern_scale'] = float(pc.get('scale', 1))
    if EL.get('accent', {}).get('color'): T['accent_col'] = tuple(EL['accent']['color'])
    T['accent_scale'] = float(EL.get('accent', {}).get('scale', 1))
    lab = faces[0] if T.get('labels') == 'own' else Face(LABEL if os.path.exists(LABEL) else ttfs[0])
    lf = d.get('label')                                    # (2.9.4) the label font can be changed (Chief 2026-12-19: "labels are
    if lf:                                                 # changeable if wanted"): "own" = the family's main style, "nitetype" =
        if lf == 'own': lab = faces[0]                     # the default, a font in NiteCorpAssets' fonts folder, or a .ttf file
        elif lf.lower() == 'nitetype': lab = Face(LABEL)
        else:
            cand = [lf] if lf.lower().endswith('.ttf') else sorted(glob.glob(os.path.join(os.path.dirname(HERE), 'fonts', lf, '*.ttf')))
            cand = [p for p in cand if os.path.exists(p)]
            if not cand: raise SystemExit('label font %r not found: "own", "nitetype", a font in NiteCorpAssets\' fonts folder or a .ttf file' % lf)
            reg = [p for p in cand if 'regular' in os.path.basename(p).lower()]
            lab = Face((reg or cand)[0])
    base = ''.join(ch for ch in meta['family'] if ch.isalnum() or ch in '-_')
    pdf = os.path.join(out_dir, base + '-family-specimen.pdf'); png = os.path.join(out_dir, base + '-family-specimen.png')
    set_page(LETTER)
    from io import BytesIO                                 # count the pages first (a big font can run to two)
    probe = rlcanvas.Canvas(BytesIO(), pagesize=(W, H)); per = [style_pages(probe, f, meta, lab, 0, 0, T) for f in faces]
    pages = 1 + sum(per)
    c = rlcanvas.Canvas(pdf, pagesize=(W, H)); c.setTitle(meta['family'] + ' font family specimen'); c.setAuthor(meta['maker'].title())
    overview(c, faces, meta, lab, pages, T); c.showPage(); pg = 2
    for f in faces: pg += style_pages(c, f, meta, lab, pg, pages, T)
    c.save()
    set_page(SQUARE)                                       # the PNG: page 1 on a square page with every glyph of the main style
    with tempfile.TemporaryDirectory() as t:
        sq = os.path.join(t, 'sq.pdf'); c = rlcanvas.Canvas(sq, pagesize=(W, H)); overview(c, faces, meta, lab, 1, T, grid=True); c.showPage(); c.save()
        subprocess.run(['pdftoppm', '-png', '-scale-to-x', '2400', '-scale-to-y', '2400', sq, os.path.join(t, 'p')], check=True)
        os.replace(glob.glob(os.path.join(t, 'p*.png'))[0], png)
    set_page(LETTER)
    from . import shrink
    small = shrink.reduce(png)                             # (2.9.0) the reduced copy for the zip, made from the full version
    print('family specimen ->', pdf); print('family specimen ->', png); print('family specimen (zip copy) ->', small)
    return pdf, png
