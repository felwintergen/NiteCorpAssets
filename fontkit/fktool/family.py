"""(2.5.0) Family specimen: one sheet for a whole font family, made to share (Chief 2026-12-18: "make better specimens for
families to share", all NiteCorp families, and "fontkit gets this ability").

Writes <Family>-family-specimen.pdf (page 1: every style of the family; then one page per style: the full character set and a
size waterfall) and <Family>-family-specimen.png (page 1, 2400 px wide). Every letter is drawn from the built .ttf (rule 17)
as vector outlines, with the font's own kerning, so the PDF prints crisp at any size. The labels are set in NiteType.
"""
import os, glob, subprocess, tempfile
from PIL import ImageFont
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from reportlab.pdfgen import canvas as rlcanvas

W, H = 792.0, 612.0                                   # US Letter, landscape (points)
NAVY, DEEP, GOLD, PALE, DIM = (0.043, 0.086, 0.157), (0.067, 0.122, 0.208), (0.831, 0.686, 0.216), (0.886, 0.839, 0.706), (0.55, 0.56, 0.60)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABEL = os.path.join(HERE, 'fonts', 'NiteType', 'NiteType-Regular.ttf')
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


def text(c, face, s, x, y, size, color, track=0, align='left', maxw=None, cut=False):
    """Draw text as outlines; y is the baseline. Shrinks to maxw. Returns (width drawn, size used)."""
    s = face.has_chars(s)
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


def _sample(face):
    return PANGRAM if face.has_lower else PANGRAM_CAPS


def _frame(c, family, page, pages, lab, foot_l, foot_r):
    c.setFillColorRGB(*NAVY); c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setStrokeColorRGB(*GOLD); c.setLineWidth(1.2); c.rect(18, 18, W - 36, H - 36); c.setLineWidth(0.4); c.rect(23, 23, W - 46, H - 46)
    c.setLineWidth(0.6); c.line(40, 52, W - 40, 52)
    text(c, lab, foot_l, 40, 36, 8.5, GOLD, 1.2)
    text(c, lab, foot_r + ('   \u2022   %d / %d' % (page, pages) if pages > 1 else ''), W - 40, 36, 7.5, PALE, 0.5, 'right', maxw=W / 2 - 40)


def overview(c, faces, meta, lab, pages):
    fam = meta['family']; head = faces[0]
    _frame(c, fam, 1, pages, lab, meta['maker'], meta['license'])
    text(c, lab, 'FONT FAMILY', 40, H - 52, 9, GOLD, 2.2)
    info = '%s   \u2022   %d STYLE%s' % (('VERSION ' + meta['version']) if meta['version'] else '', len(faces), '' if len(faces) == 1 else 'S')
    text(c, lab, info.strip(' \u2022'), W - 40, H - 52, 9, PALE, 1.2, 'right')
    _, sz = text(c, head, fam, 40, H - 128, 64, GOLD, 0, maxw=W - 80)
    c.setStrokeColorRGB(*GOLD); c.setLineWidth(0.6); c.line(40, H - 162, W - 40, H - 162)
    top, bot = H - 176, 66; n = len(faces); row = (top - bot) / n
    for i, f in enumerate(faces):
        y0 = top - i * row                                     # top of the row
        tag = (f.full[:-8] if f.full.endswith(' Regular') else f.full).upper()
        text(c, lab, tag, 40, y0 - 11, 7.5, GOLD, 1.4, maxw=W - 80)
        caps, low, figs = f.has_chars('ABCDEFGHIJKLMNOPQRSTUVWXYZ'), f.has_chars('abcdefghijklmnopqrstuvwxyz') if f.has_lower else '', f.has_chars('0123456789')
        extra = [l for l in (caps, low, figs + '  ' + f.has_chars('&@$%#?!')) if l.strip()]
        big = min(row * 0.46, 54)
        if row > 140: big = min(row * 0.24, 60)
        if 140 < row <= 220: extra = [caps, (low + '  ' if low else '') + figs]                       # few styles: the sample plus the full alphabet, bigger
        yb = y0 - 13 - big * f.cap / f.upm * 1.18 - 4
        text(c, f, f.has_chars(_sample(f)), 40, yb, big, PALE, 0, maxw=W - 80)
        if row > 140:
            room = yb - (y0 - row + 14); step = room / len(extra); sz = min(step * 0.62 * f.upm / max(f.cap, 1), 40)
            for k, l in enumerate(extra): text(c, f, l, 40, yb - step * (k + 1) + step * 0.2, sz, DIM, 1, maxw=W - 80)
        elif row > 70:
            small = min(row * 0.17, 15)
            text(c, f, caps + '  ' + (low + '  ' if low else '') + figs, 40, yb - small * 1.55, small, DIM, 0.3, maxw=W - 80)
        if i < n - 1:
            c.setStrokeColorRGB(*DEEP); c.setLineWidth(0.8); c.line(40, y0 - row + 4, W - 40, y0 - row + 4)


def style_page(c, f, meta, lab, page, pages):
    _frame(c, meta['family'], page, pages, lab, meta['maker'], meta['license'])
    text(c, lab, (f.full[:-8] if f.full.endswith(' Regular') else f.full).upper(), 40, H - 52, 9, GOLD, 2.2, maxw=W / 2)
    text(c, lab, meta['family'].upper() + ('  ' + meta['version'] if meta['version'] else ''), W - 40, H - 52, 9, PALE, 1.2, 'right')
    # big pair on the left
    c.setFillColorRGB(*DEEP); c.rect(40, H - 330, 220, 260, stroke=0, fill=1)
    pair = f.has_chars('Aa' if f.has_lower else 'AG') or f.has_chars('A')
    text(c, f, pair, 150, H - 290, 150, GOLD, 0, 'center', maxw=200)
    # character set on the right
    x0, cw = 290, W - 330
    rows = [f.has_chars('ABCDEFGHIJKLMNOPQRSTUVWXYZ')]
    if f.has_lower: rows.append(f.has_chars('abcdefghijklmnopqrstuvwxyz'))
    rows += [f.has_chars('0123456789'), f.has_chars(PUNCT)]
    y = H - 100
    for r in rows:
        r = r.replace(' ', '')
        if not r: continue
        _, used = text(c, f, r, x0, y, 30, PALE, 3, maxw=cw)
        y -= max(used * 1.55, 26)
    # waterfall
    y = H - 352
    text(c, lab, 'SIZES', 40, y, 7.5, GOLD, 1.6); y -= 12
    s = f.has_chars('Veridian Police, a tactical game by NiteCorp. ' + _sample(f) + '.') if f.has_lower else f.has_chars('VERIDIAN POLICE, A TACTICAL GAME BY NITECORP. ' + PANGRAM_CAPS + '.')
    for size in (36, 24, 16, 11, 8):
        y -= size * f.cap / f.upm * 1.25 + 8
        if y < 66: break
        text(c, lab, '%d pt' % size, 40, y, 7, DIM, 0.4)
        text(c, f, s, 80, y, size, PALE, 0, maxw=W - 120, cut=True)


def order(faces):
    """Main styles before variants (True, Rough...), and in each group the regular weight first, then heavier, then lighter."""
    fam = os.path.commonprefix([f.full for f in faces]).strip()
    def key(f):
        words = f.full[len(fam):].split(); w = f.tt['OS/2'].usWeightClass
        variant = any(x in ('True', 'Rough', 'Grunge') for x in words)
        return (variant, 0 if w == 400 else (1 if w > 400 else 2), w if w > 400 else -w)
    return sorted(faces, key=key)


def make(ttfs, out_dir, meta):
    """ttfs: the family's .ttf files, main style first. meta: family, version, maker, license, description."""
    lab = Face(LABEL if os.path.exists(LABEL) else ttfs[0]); faces = order([Face(p) for p in ttfs])
    base = ''.join(ch for ch in meta['family'] if ch.isalnum() or ch in '-_')
    pdf = os.path.join(out_dir, base + '-family-specimen.pdf'); png = os.path.join(out_dir, base + '-family-specimen.png')
    pages = 1 + len(faces)
    c = rlcanvas.Canvas(pdf, pagesize=(W, H)); c.setTitle(meta['family'] + ' font family specimen'); c.setAuthor(meta['maker'].title())
    overview(c, faces, meta, lab, pages); c.showPage()
    for i, f in enumerate(faces): style_page(c, f, meta, lab, i + 2, pages); c.showPage()
    c.save()
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(['pdftoppm', '-png', '-f', '1', '-l', '1', '-scale-to-x', '2400', '-scale-to-y', '-1', pdf, os.path.join(t, 'p')], check=True)
        os.replace(glob.glob(os.path.join(t, 'p*.png'))[0], png)
    print('family specimen ->', pdf); print('family specimen ->', png)
    return pdf, png
