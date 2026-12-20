"""(2.9.0) Specimen designs: backgrounds, textures, patterns, borders and accents for the family specimen (Chief 2026-12-19:
"fontkit can produce better specimens, backgrounds/textures/patterns, borders, designs, etc and can export them in full and
reduced version for zip at the same time").

Each family keeps its own theme (family.THEMES); a design only swaps the parts asked for, from the command line
(`fontkit.py family <font> --bg paper --pattern hex --border ornate --accent stamp`) or from font.json "specimen" (so the same
design comes back on every rebuild). `fontkit.py designs` lists every choice. All of it is drawn as vectors, except the
textures, which are drawn once as a picture in a few tones of the page colour (so the reduced copy stays small).

  bg       solid | gradient | vignette | diagonal | spotlight | paper | concrete | canvas | brushed | carbon | grain | marble | wood | linen
           | leather | denim | felt | parchment | slate | sand
  pattern  none | hatch | topo | lattice | waves | dots | grid | hex | chevron | stripes | crosshatch | circuit | halftone | blueprint |
           diamonds | triangles | zigzag | plaid | herringbone | brick | fishscale | crosses | rings | sunburst | checker | polka |
           basketweave | bubbles | truchet | contour | confetti
  border   none | double | corners | rules | ornate | dashed | ticket | thick | brackets | film | inset
  accent   none | band | slash | stamp | ribbon
"""
import math, random
from io import BytesIO

BGS = ['solid', 'gradient', 'vignette', 'paper', 'concrete', 'canvas', 'brushed', 'carbon', 'grain',
       'marble', 'wood', 'linen', 'leather', 'denim', 'felt', 'parchment', 'slate', 'sand', 'diagonal', 'spotlight']   # (2.10.0) +11
PATTERNS = ['none', 'hatch', 'topo', 'lattice', 'waves', 'dots', 'grid', 'hex', 'chevron', 'stripes', 'crosshatch', 'circuit', 'halftone', 'blueprint',
            'diamonds', 'triangles', 'zigzag', 'plaid', 'herringbone', 'brick', 'fishscale', 'crosses', 'rings', 'sunburst', 'checker',
            'polka', 'basketweave', 'bubbles', 'truchet', 'contour', 'confetti']   # (2.10.0) +17
BORDERS = ['none', 'double', 'corners', 'rules', 'ornate', 'dashed', 'ticket', 'thick', 'brackets', 'film', 'inset']
ACCENTS = ['none', 'band', 'slash', 'stamp', 'ribbon']
OLD_PATTERNS = ('hatch', 'topo', 'lattice', 'waves')      # drawn by family._frame, as before 2.9.0
OLD_BORDERS = ('none', 'double', 'corners', 'rules')


def rgb(t): return tuple(v / 255.0 for v in t)
def mix(a, b, k): return tuple(round(a[i] + (b[i] - a[i]) * k) for i in range(3))
def lum(c): return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def toward(bg, k):
    """a tone k of the way from bg toward white (dark pages) or black (light pages): the pattern colour"""
    return mix(bg, (255, 255, 255) if lum(bg) < 128 else (0, 0, 0), k)


def check(kind, value):
    allowed = {'bg': BGS, 'pattern': PATTERNS, 'border': BORDERS, 'accent': ACCENTS}[kind]
    if value not in allowed: raise SystemExit('unknown %s %r: one of %s' % (kind, value, ', '.join(allowed)))
    return value


# ---------- backgrounds ----------

def _texture(kind, w, h, bg, seed=11):
    """a texture picture in a few tones of bg (so it compresses well), w x h pixels"""
    from PIL import Image, ImageFilter
    import numpy as np
    rnd = np.random.RandomState(seed)
    if kind == 'paper':
        n = rnd.rand(h // 4, w // 4); im = Image.fromarray((n * 255).astype('uint8')).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))
        a = np.asarray(im, float) / 255; fib = (rnd.rand(h, w) > 0.996) * 0.5; a = a * 0.8 + fib
    elif kind == 'concrete':
        a = np.zeros((h, w))
        for s, wt in ((64, 0.5), (16, 0.3), (4, 0.2)):
            n = rnd.rand(max(1, h // s), max(1, w // s)); a += wt * np.asarray(Image.fromarray((n * 255).astype('uint8')).resize((w, h), Image.BICUBIC), float) / 255
        a += (rnd.rand(h, w) > 0.985) * 0.6
    elif kind == 'canvas':
        y, x = np.mgrid[0:h, 0:w]; a = 0.5 + 0.25 * np.sin(x * 2 * math.pi / 6) * np.sin(y * 2 * math.pi / 6) + 0.15 * rnd.rand(h, w)
    elif kind == 'brushed':
        n = rnd.rand(h, 1) * np.ones((1, w)); n = n * 0.7 + 0.3 * rnd.rand(h, w); im = Image.fromarray((n * 255).astype('uint8')).filter(ImageFilter.BoxBlur(1))
        a = np.asarray(im, float) / 255
    elif kind == 'carbon':
        y, x = np.mgrid[0:h, 0:w]; t = 10
        a = np.where(((x // t) + (y // t)) % 2 == 0, (x % t) / t, (y % t) / t) * 0.8 + 0.2
    elif kind == 'marble':                                 # (2.10.0) veins: a sine bent by smooth noise
        y, x = np.mgrid[0:h, 0:w]; n = np.zeros((h, w))
        for s_, wt in ((96, 1.0), (32, 0.5), (12, 0.25)):
            m = rnd.rand(max(1, h // s_), max(1, w // s_)); n += wt * np.asarray(Image.fromarray((m * 255).astype('uint8')).resize((w, h), Image.BICUBIC), float) / 255
        a = np.abs(np.sin((x + y) / 60.0 + n * 6.0)) ** 0.35
    elif kind == 'wood':                                   # rings with a little wobble
        y, x = np.mgrid[0:h, 0:w]; m = rnd.rand(h // 40 + 1, w // 40 + 1)
        n = np.asarray(Image.fromarray((m * 255).astype('uint8')).resize((w, h), Image.BICUBIC), float) / 255
        a = (np.sin(np.sqrt(((x - w * 0.3) * 0.25) ** 2 + (y - h * 1.4) ** 2) / 9.0 + n * 4.0) + 1) / 2
    elif kind == 'linen':                                  # fine threads both ways
        a = 0.5 * (rnd.rand(h, 1) * np.ones((1, w))) + 0.5 * (np.ones((h, 1)) * rnd.rand(1, w)); a = a * 0.8 + 0.2 * rnd.rand(h, w)
    elif kind == 'leather':                                # pebbled cells
        a = np.full((h, w), 1.0); y, x = np.mgrid[0:h, 0:w]; pts = rnd.rand(int(w * h / 180), 2) * (w, h)
        from scipy.spatial import cKDTree
        d, _ = cKDTree(pts).query(np.c_[x.ravel(), y.ravel()]); a = d.reshape(h, w); a = np.clip(a / 8.0, 0, 1)
    elif kind == 'denim':                                  # diagonal twill
        y, x = np.mgrid[0:h, 0:w]; a = ((x + y) % 4 < 2) * 0.6 + 0.4 * rnd.rand(h, w)
    elif kind == 'felt':                                   # soft fuzz
        a = np.asarray(Image.fromarray((rnd.rand(h, w) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2)), float) / 255
    elif kind == 'parchment':                              # blotches and a darker edge
        m = rnd.rand(h // 50 + 1, w // 50 + 1); n = np.asarray(Image.fromarray((m * 255).astype('uint8')).resize((w, h), Image.BICUBIC), float) / 255
        y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w - x) / (w * 0.15), np.minimum(y, h - y) / (h * 0.15)).clip(0, 1); a = n * 0.6 + e * 0.4
    elif kind == 'slate':                                  # layered bands
        y, x = np.mgrid[0:h, 0:w]; m = rnd.rand(h // 6 + 1, 1) * np.ones((1, w // 120 + 1))
        a = np.asarray(Image.fromarray((m * 255).astype('uint8')).resize((w, h), Image.BICUBIC), float) / 255 * 0.8 + 0.2 * rnd.rand(h, w)
    elif kind == 'sand':                                   # speckle
        a = (rnd.rand(h, w) > 0.93) * 0.7 + 0.3 * rnd.rand(h, w)
    else:                                                  # grain
        a = rnd.rand(h, w)
    a = (a - a.min()) / max(a.max() - a.min(), 1e-6)
    lv = 5; a = np.floor(a * lv) / (lv - 1)                 # a few tones only
    light = toward(bg, 0.07); dark = mix(bg, (0, 0, 0), 0.10)
    out = np.zeros((h, w, 3), 'uint8')
    for i in range(3): out[..., i] = np.clip(dark[i] + (light[i] - dark[i]) * a, 0, 255)
    return Image.fromarray(out)


def background(c, T, W, H):
    kind = T.get('bg_kind', 'solid'); bg = T['bg']
    c.setFillColorRGB(*rgb(bg)); c.rect(0, 0, W, H, stroke=0, fill=1)
    if kind == 'solid': return
    if kind == 'gradient':
        c.saveState(); p = c.beginPath(); p.rect(0, 0, W, H); c.clipPath(p, stroke=0)
        from reportlab.lib.colors import Color
        top, bot = toward(bg, 0.10), mix(bg, (0, 0, 0), 0.12)
        c.linearGradient(0, H, 0, 0, (Color(*rgb(top)), Color(*rgb(bot))), extend=True); c.restoreState(); return
    if kind in ('diagonal', 'spotlight'):                 # (2.10.0)
        c.saveState(); p = c.beginPath(); p.rect(0, 0, W, H); c.clipPath(p, stroke=0)
        from reportlab.lib.colors import Color
        if kind == 'diagonal': c.linearGradient(0, H, W, 0, (Color(*rgb(toward(bg, 0.12))), Color(*rgb(mix(bg, (0, 0, 0), 0.18)))), extend=True)
        else: c.radialGradient(W / 2, H * 1.05, max(W, H) * 0.95, (Color(*rgb(toward(bg, 0.16))), Color(*rgb(bg)), Color(*rgb(mix(bg, (0, 0, 0), 0.2)))), (0, 0.5, 1), extend=True)
        c.restoreState(); return
    if kind == 'vignette':
        c.saveState(); p = c.beginPath(); p.rect(0, 0, W, H); c.clipPath(p, stroke=0)
        from reportlab.lib.colors import Color
        c.radialGradient(W / 2, H * 0.55, max(W, H) * 0.75, (Color(*rgb(toward(bg, 0.08))), Color(*rgb(bg)), Color(*rgb(mix(bg, (0, 0, 0), 0.28)))), (0, 0.55, 1), extend=True)
        c.restoreState(); return
    from reportlab.lib.utils import ImageReader
    im = _texture(kind, 900, int(900 * H / W), bg); b = BytesIO(); im.save(b, 'PNG'); b.seek(0)
    c.drawImage(ImageReader(b), 0, 0, W, H)


# ---------- patterns (low contrast, behind everything) ----------

def pattern(c, T, W, H):
    pat = T.get('pattern')
    if not pat: return
    kind, col = pat
    if kind in OLD_PATTERNS or kind == 'none': return
    col = col or toward(T['bg'], 0.06)
    c.saveState(); c.setStrokeColorRGB(*rgb(col)); c.setFillColorRGB(*rgb(col))
    k = T.get('pattern_scale', 1)                          # (2.10.0) resize: the pattern drawn bigger or smaller, still filling the page
    if k != 1: c.scale(k, k); W, H = W / k, H / k
    if kind == 'dots':
        for y in range(0, int(H) + 18, 18):
            for x in range(9 if (y // 18) % 2 else 0, int(W) + 18, 18): c.circle(x, y, 1.6, stroke=0, fill=1)
    elif kind == 'grid':
        c.setLineWidth(0.5)
        for x in range(0, int(W) + 1, 20): c.line(x, 0, x, H)
        for y in range(0, int(H) + 1, 20): c.line(0, y, W, y)
    elif kind == 'blueprint':
        for step, lw in ((12, 0.3), (60, 0.9)):
            c.setLineWidth(lw)
            for x in range(0, int(W) + 1, step): c.line(x, 0, x, H)
            for y in range(0, int(H) + 1, step): c.line(0, y, W, y)
    elif kind == 'hex':
        r = 16; c.setLineWidth(0.8); dx = r * math.sqrt(3)
        for row in range(-1, int(H / (1.5 * r)) + 2):
            for col_ in range(-1, int(W / dx) + 2):
                cx = col_ * dx + (dx / 2 if row % 2 else 0); cy = row * 1.5 * r; p = c.beginPath()
                for k in range(7):
                    a = math.pi / 6 + k * math.pi / 3; (p.moveTo if k == 0 else p.lineTo)(cx + r * math.cos(a), cy + r * math.sin(a))
                c.drawPath(p, stroke=1, fill=0)
    elif kind == 'chevron':
        c.setLineWidth(2.2)
        for y in range(-20, int(H) + 20, 18):
            p = c.beginPath(); p.moveTo(-20, y)
            for x in range(-20, int(W) + 40, 20): p.lineTo(x + 10, y + (8 if (x // 20) % 2 == 0 else 0))
            c.drawPath(p, stroke=1, fill=0)
    elif kind == 'stripes':
        c.setLineWidth(9)
        for k in range(-int(H), int(W), 26): c.line(k, 0, k + H, H)
    elif kind == 'crosshatch':
        c.setLineWidth(0.5)
        for k in range(-int(H), int(W) + int(H), 12): c.line(k, 0, k + H, H); c.line(k, H, k + H, 0)
    elif kind == 'circuit':
        rnd = random.Random(5); c.setLineWidth(1.1); s = 24
        for _ in range(int(W * H / 2600)):
            x, y = rnd.randrange(0, int(W), s), rnd.randrange(0, int(H), s); p = c.beginPath(); p.moveTo(x, y)
            for _ in range(rnd.randint(2, 4)):
                d = rnd.choice(((s, 0), (-s, 0), (0, s), (0, -s), (s, s), (-s, s))); x += d[0]; y += d[1]; p.lineTo(x, y)
            c.drawPath(p, stroke=1, fill=0); c.circle(x, y, 2.4, stroke=1, fill=0)
    elif kind == 'halftone':
        for y in range(0, int(H) + 14, 14):
            for x in range(0, int(W) + 14, 14):
                k = 0.5 + 0.5 * math.sin(x / W * 3.2 + y / H * 2.1) * math.cos(y / H * 3.0)
                r = 0.4 + 3.6 * k
                if r > 0.5: c.circle(x + (7 if (y // 14) % 2 else 0), y, r, stroke=0, fill=1)
    elif kind == 'diamonds':                               # (2.10.0) the 17 new patterns
        c.setLineWidth(0.7); s_ = 22
        for y in range(0, int(H) + s_, s_):
            for x in range(0, int(W) + s_, s_):
                q = c.beginPath(); q.moveTo(x, y - 7); q.lineTo(x + 7, y); q.lineTo(x, y + 7); q.lineTo(x - 7, y); q.close(); c.drawPath(q, stroke=1, fill=0)
    elif kind == 'triangles':
        c.setLineWidth(0.7); s_ = 26; hh = s_ * 0.866
        for row in range(-1, int(H / hh) + 2):
            y = row * hh
            for k in range(-1, int(W / s_) + 2):
                x = k * s_ + (s_ / 2 if row % 2 else 0); q = c.beginPath(); q.moveTo(x, y); q.lineTo(x + s_, y); q.lineTo(x + s_ / 2, y + hh); q.close(); c.drawPath(q, stroke=1, fill=0)
    elif kind == 'zigzag':
        c.setLineWidth(1.6)
        for y in range(-10, int(H) + 20, 16):
            p = c.beginPath(); p.moveTo(0, y)
            for x in range(0, int(W) + 20, 12): p.lineTo(x, y + (6 if (x // 12) % 2 else 0))
            c.drawPath(p, stroke=1, fill=0)
    elif kind == 'plaid':
        for step, lw in ((48, 6), (48, 1.2)):
            c.setLineWidth(lw)
            for x in range(0, int(W) + step, step): c.line(x + (0 if lw > 2 else 12), 0, x + (0 if lw > 2 else 12), H)
            for y in range(0, int(H) + step, step): c.line(0, y + (0 if lw > 2 else 12), W, y + (0 if lw > 2 else 12))
    elif kind == 'herringbone':
        c.setLineWidth(1.0); s_ = 14
        for col_ in range(0, int(W / s_) + 2):
            x = col_ * s_
            for y in range(-s_, int(H) + s_, s_): c.line(x, y, x + s_, y + (s_ if col_ % 2 else -s_) * 0.7 + (s_ * 0.7 if col_ % 2 == 0 else 0))
    elif kind == 'brick':
        c.setLineWidth(0.7); bw, bh = 36, 14
        for row in range(0, int(H / bh) + 1):
            y = row * bh; c.line(0, y, W, y)
            for x in range(-bw, int(W) + bw, bw): xx = x + (bw / 2 if row % 2 else 0); c.line(xx, y, xx, y + bh)
    elif kind == 'fishscale':
        c.setLineWidth(0.9); r = 12
        for row, y in enumerate(range(0, int(H) + r, r)):
            for x in range(-r + (r if row % 2 else 0), int(W) + 2 * r, 2 * r): c.arc(x - r, y - r, x + r, y + r, 180, 180)
    elif kind == 'crosses':
        c.setLineWidth(1.2)
        for y in range(0, int(H) + 24, 24):
            for x in range(12 if (y // 24) % 2 else 0, int(W) + 24, 24): c.line(x - 4, y, x + 4, y); c.line(x, y - 4, x, y + 4)
    elif kind == 'rings':
        c.setLineWidth(0.8)
        for r in range(12, int(math.hypot(W, H)), 14): c.circle(W * 0.78, H * 0.22, r, stroke=1, fill=0)
    elif kind == 'sunburst':
        c.setLineWidth(4)
        for k in range(0, 360, 6):
            a = math.radians(k); c.line(W / 2, -H * 0.2, W / 2 + math.cos(a) * W * 2, -H * 0.2 + math.sin(a) * W * 2)
    elif kind == 'checker':
        s_ = 18
        for y in range(0, int(H) + s_, s_):
            for x in range(0, int(W) + s_, s_):
                if (x // s_ + y // s_) % 2 == 0: c.rect(x, y, s_, s_, stroke=0, fill=1)
    elif kind == 'polka':
        for y in range(0, int(H) + 40, 40):
            for x in range(20 if (y // 40) % 2 else 0, int(W) + 40, 40): c.circle(x, y, 6, stroke=0, fill=1)
    elif kind == 'basketweave':
        s_ = 24; c.setLineWidth(0.8)
        for y in range(0, int(H) + s_, s_):
            for x in range(0, int(W) + s_, s_):
                if (x // s_ + y // s_) % 2: [c.line(x + k * s_ / 4, y, x + k * s_ / 4, y + s_) for k in range(1, 4)]
                else: [c.line(x, y + k * s_ / 4, x + s_, y + k * s_ / 4) for k in range(1, 4)]
    elif kind == 'bubbles':
        rnd = random.Random(9); c.setLineWidth(0.9)
        for _ in range(int(W * H / 1800)): c.circle(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, 14), stroke=1, fill=0)
    elif kind == 'truchet':
        rnd = random.Random(3); s_ = 20; c.setLineWidth(1.0)
        for y in range(0, int(H) + s_, s_):
            for x in range(0, int(W) + s_, s_):
                if rnd.random() < 0.5: c.arc(x - s_ / 2, y - s_ / 2, x + s_ / 2, y + s_ / 2, 0, 90); c.arc(x + s_ / 2, y + s_ / 2, x + 1.5 * s_, y + 1.5 * s_, 180, 90)
                else: c.arc(x + s_ / 2, y - s_ / 2, x + 1.5 * s_, y + s_ / 2, 90, 90); c.arc(x - s_ / 2, y + s_ / 2, x + s_ / 2, y + 1.5 * s_, 270, 90)
    elif kind == 'contour':
        c.setLineWidth(0.8)
        for y0 in range(-40, int(H) + 40, 12):
            p = c.beginPath(); p.moveTo(0, y0)
            for x in range(0, int(W) + 10, 8): p.lineTo(x, y0 + 9 * math.sin(x / 70.0 + y0 / 40.0) + 5 * math.sin(x / 23.0))
            c.drawPath(p, stroke=1, fill=0)
    elif kind == 'confetti':
        rnd = random.Random(21); c.setLineWidth(1.4)
        for _ in range(int(W * H / 700)):
            x, y, a = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(0, math.pi); c.line(x, y, x + 5 * math.cos(a), y + 5 * math.sin(a))
    c.restoreState()


# ---------- borders ----------

def border(c, T, W, H):
    kind = T['frame']
    if kind in OLD_BORDERS: return
    rule, acc = rgb(T['rule']), rgb(T['accent']); c.saveState(); c.setStrokeColorRGB(*rule)
    if kind == 'thick':
        c.setLineWidth(7); c.rect(17, 17, W - 34, H - 34)
    elif kind == 'inset':
        c.setLineWidth(0.6); c.rect(14, 14, W - 28, H - 28); c.setLineWidth(2.2); c.rect(20, 20, W - 40, H - 40); c.setLineWidth(0.6); c.rect(26, 26, W - 52, H - 52)
    elif kind == 'dashed':
        c.setLineWidth(1.2); c.setDash(6, 4); c.rect(18, 18, W - 36, H - 36)
    elif kind == 'ticket':
        r = 14; c.setLineWidth(1.2); p = c.beginPath(); x0, y0, x1, y1 = 18, 18, W - 18, H - 18
        p.moveTo(x0 + r, y0); p.lineTo(x1 - r, y0); p.arcTo(x1 - r, y0 - r, x1 + r, y0 + r, 180, -90); p.lineTo(x1, y1 - r)
        p.arcTo(x1 - r, y1 - r, x1 + r, y1 + r, 270, -90); p.lineTo(x0 + r, y1); p.arcTo(x0 - r, y1 - r, x0 + r, y1 + r, 0, -90)
        p.lineTo(x0, y0 + r); p.arcTo(x0 - r, y0 - r, x0 + r, y0 + r, 90, -90); p.close(); c.drawPath(p, stroke=1, fill=0)
        c.setDash(2, 3); c.setLineWidth(0.6); c.rect(24, 24, W - 48, H - 48)
    elif kind == 'brackets':
        c.setStrokeColorRGB(*acc); c.setLineWidth(2.2); L = 46
        for x, y, dx, dy in ((18, 18, 1, 1), (W - 18, 18, -1, 1), (18, H - 18, 1, -1), (W - 18, H - 18, -1, -1)):
            c.line(x, y, x + L * dx, y); c.line(x, y, x, y + L * dy); c.line(x + 6 * dx, y + 6 * dy, x + 20 * dx, y + 6 * dy); c.line(x + 6 * dx, y + 6 * dy, x + 6 * dx, y + 20 * dy)
    elif kind == 'film':
        c.setFillColorRGB(*rgb(mix(T['bg'], (0, 0, 0), 0.45))); c.rect(0, 0, W, 14, stroke=0, fill=1); c.rect(0, H - 14, W, 14, stroke=0, fill=1)
        c.setFillColorRGB(*rgb(toward(T['bg'], 0.25)))
        for x in range(8, int(W), 18):
            c.roundRect(x, 3, 9, 7, 1.5, stroke=0, fill=1); c.roundRect(x, H - 10, 9, 7, 1.5, stroke=0, fill=1)
    elif kind == 'ornate':
        c.setLineWidth(1.0); c.rect(18, 18, W - 36, H - 36); c.setLineWidth(0.4); c.rect(24, 24, W - 48, H - 48)
        c.setStrokeColorRGB(*acc); c.setFillColorRGB(*acc); c.setLineWidth(1.0)
        for x, y, sx, sy in ((24, 24, 1, 1), (W - 24, 24, -1, 1), (24, H - 24, 1, -1), (W - 24, H - 24, -1, -1)):
            p = c.beginPath(); p.moveTo(x, y + 30 * sy); p.curveTo(x + 4 * sx, y + 14 * sy, x + 14 * sx, y + 4 * sy, x + 30 * sx, y)
            c.drawPath(p, stroke=1, fill=0)
            p = c.beginPath(); p.moveTo(x + 6 * sx, y + 22 * sy); p.curveTo(x + 14 * sx, y + 22 * sy, x + 22 * sx, y + 14 * sy, x + 22 * sx, y + 6 * sy); c.drawPath(p, stroke=1, fill=0)
            c.circle(x + 9 * sx, y + 9 * sy, 2.2, stroke=0, fill=1)
        for (mx, my) in ((W / 2, 18), (W / 2, H - 18), (18, H / 2), (W - 18, H / 2)):   # small diamonds at the middle of each side
            q = c.beginPath(); q.moveTo(mx - 6, my); q.lineTo(mx, my + 6); q.lineTo(mx + 6, my); q.lineTo(mx, my - 6); q.close()
            c.setFillColorRGB(*rgb(T['bg'])); c.drawPath(q, stroke=1, fill=1)
    c.restoreState()


# ---------- accents ----------

def accent_under(c, T, W, H):
    """accents drawn under the text (band, slash)"""
    kind = T.get('accent_kind', 'none'); T = dict(T, accent=T.get('accent_col', T['accent']))
    if kind == 'band':
        c.setFillColorRGB(*rgb(T['panel'])); c.rect(0, H - 170, W, 170 - 10, stroke=0, fill=1)
        c.setFillColorRGB(*rgb(T['accent'])); c.rect(0, H - 172, W, 2.5, stroke=0, fill=1)
    elif kind == 'slash':
        c.saveState(); c.setFillColorRGB(*rgb(T['accent']))
        for off, w in ((0, 8), (13, 4)):
            p = c.beginPath(); a, b = 26 + off, 26 + off + w
            p.moveTo(0, H - a); p.lineTo(a, H); p.lineTo(b, H); p.lineTo(0, H - b); p.close(); c.drawPath(p, stroke=0, fill=1)
            p = c.beginPath(); p.moveTo(W, a); p.lineTo(W - a, 0); p.lineTo(W - b, 0); p.lineTo(W, b); p.close(); c.drawPath(p, stroke=0, fill=1)
        c.restoreState()


def accent_over(c, T, W, H, lab, meta, text):
    """accents drawn over the page (stamp, ribbon); text is family.text"""
    kind = T.get('accent_kind', 'none'); acc = rgb(T.get('accent_col', T['accent'])); ks = T.get('accent_scale', 1)
    if kind == 'stamp':
        cx, cy, r = W - 92, H - 106, 42 * ks; c.saveState(); c.setStrokeColorRGB(*acc); c.setFillColorRGB(*acc)
        c.setLineWidth(2.2 * ks); c.circle(cx, cy, r, stroke=1, fill=0); c.setLineWidth(0.8 * ks); c.circle(cx, cy, r - 6 * ks, stroke=1, fill=0); c.circle(cx, cy, r - 19 * ks, stroke=1, fill=0)
        ring = ' NITEFONTS \u2022 NITECORP, LLC \u2022'
        sz = 6.2 * ks; n = len(ring)
        for k, ch in enumerate(ring):                       # letters round the ring, upright to the centre
            a = math.pi / 2 - k * 2 * math.pi / n; x, y = cx + (r - 13 * ks) * math.cos(a), cy + (r - 13 * ks) * math.sin(a)
            c.saveState(); c.translate(x, y); c.rotate(math.degrees(a) - 90); text(c, lab, ch, 0, -sz * 0.35, sz, acc, 0, 'center'); c.restoreState()
        v = meta.get('version') or ''
        text(c, lab, 'v' + v if v else '\u2605', cx, cy - 3 * ks, (9 if v else 12) * ks, acc, 0.5, 'center', maxw=(r - 21 * ks) * 1.8)
        c.restoreState()
    elif kind == 'ribbon':
        c.saveState(); c.setFillColorRGB(*acc); a, b = 42, 64
        p = c.beginPath(); p.moveTo(W - b, H); p.lineTo(W - a, H); p.lineTo(W, H - a); p.lineTo(W, H - b); p.close(); c.drawPath(p, stroke=0, fill=1)
        c.translate(W - (a + b) / 4, H - (a + b) / 4); c.rotate(-45)
        text(c, lab, 'NITEFONTS', 0, -2.6, 7.5, rgb(T['bg']), 1.5, 'center'); c.restoreState()


def stamp_room(T):
    """how much the title must leave free on the right for an accent (points)"""
    return 110 * T.get('accent_scale', 1) if T.get('accent_kind') == 'stamp' else 0
