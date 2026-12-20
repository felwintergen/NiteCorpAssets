"""Builds a font: fills each glyph drawing, traces it back to clean outlines, writes the .ttf with fontTools."""
import os, json
import numpy as np, cv2
from skimage import measure
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.agl import UV2AGL
from . import common, policy as hardrules

X0, Y0, WU, HU = -260, -340, 1560, 1240      # drawing window, font units
PX, DS, SH, EPS = 8, 4, 4, 0.22              # fill at PX px/unit, reduce by DS, trace; outline tolerance in units

def raster(g):
    img = np.zeros((HU * PX, WU * PX), np.uint8)
    for kind, pts in g.ops:
        a = np.array([[(x - X0) * PX, (Y0 + HU - y) * PX] for x, y in pts]) * (1 << SH)
        cv2.fillPoly(img, [np.round(a).astype(np.int32)], 255 if kind else 0, lineType=cv2.LINE_8, shift=SH)
    return cv2.resize(img, (WU * PX // DS, HU * PX // DS), interpolation=cv2.INTER_AREA)

def trace(img, eps=None, sdev=1.5):
    k = PX / DS; out = []; eps = EPS if eps is None else eps
    for c in measure.find_contours(img.astype(np.float32), 127.5):
        pts = np.stack([X0 + (c[:, 1] + 0.5) / k, Y0 + HU - (c[:, 0] + 0.5) / k], 1).astype(np.float32)
        p = [(float(x), float(y)) for x, y in cv2.approxPolyDP(pts.reshape(-1, 1, 2), eps, True)[:, 0, :]]
        if len(p) < 3: continue
        p = straighten(p, max_dev=sdev)
        if abs(sum(p[i][0] * p[i - 1][1] - p[i - 1][0] * p[i][1] for i in range(len(p))) / 2) < 6: continue
        out.append(p)
    return out

def straighten(p, min_len=40, max_dev=1.5):
    """(2.7.0) an edge that is nearly upright or level comes out exactly upright or level (Chief 2026-12-18: "make sure all glyphs
    arent rotated/tilted at all"): tracing can leave a hair of tilt; real slants (more than max_dev degrees) are kept"""
    import math
    p = [list(q) for q in p]
    for _ in range(2):
        for i in range(len(p)):
            a, b = p[i - 1], p[i]; dx, dy = b[0] - a[0], b[1] - a[1]
            if math.hypot(dx, dy) < min_len or not dx or not dy: continue
            if abs(math.degrees(math.atan2(abs(dx), abs(dy)))) <= max_dev: m = (a[0] + b[0]) / 2; a[0] = b[0] = m
            elif abs(math.degrees(math.atan2(abs(dy), abs(dx)))) <= max_dev: m = (a[1] + b[1]) / 2; a[1] = b[1] = m
    return [tuple(q) for q in p]

def _even(run, step):
    """(2.11.0) the points of a curved run, re-spaced evenly along it (every `step` units), so no two control points crowd
    together and bend the curve in a bump (Chief 2026-12-20: "fix bumpy curves")"""
    import math
    L = [0.0]
    for a, b in zip(run, run[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    n = max(1, round(L[-1] / step)); out = []; j = 0
    for k in range(1, n):
        t = L[-1] * k / n
        while L[j + 1] < t: j += 1
        u = (t - L[j]) / max(L[j + 1] - L[j], 1e-9); a, b = run[j], run[j + 1]
        out.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
    return out

def _smooth(pen, r, corner=32, long=34, step=None):
    """(2.7.1) font.json "smooth": glyphs whose traced edge is written as true curves, not short straight lines (Chief
    2026-12-19: "make it smoother"): each soft point becomes a curve control point, so the edge bends evenly through it;
    corners (a turn of more than `corner` degrees) and the ends of long straight edges stay sharp"""
    import math
    n = len(r)
    def turn(i):
        a, b, d = r[i - 1], r[i], r[(i + 1) % n]
        t = math.degrees(math.atan2(d[1] - b[1], d[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0]))
        return abs((t + 180) % 360 - 180)
    def seg(i, j): return math.hypot(r[j][0] - r[i][0], r[j][1] - r[i][1])
    hard = [turn(i) > corner or seg(i - 1, i) > long or seg(i, (i + 1) % n) > long for i in range(n)]
    if not any(hard): hard[0] = True
    s0 = hard.index(True); order = [(s0 + k) % n for k in range(n)] + [s0]
    pen.moveTo(r[s0]); offs = []; prev = r[s0]
    for i in order[1:]:
        if hard[i]:
            if offs and step: offs = _even([prev] + offs + [r[i]], step) or offs
            pen.qCurveTo(*offs, r[i]) if offs else pen.lineTo(r[i]); offs = []; prev = r[i]
        else: offs.append(r[i])
    pen.closePath()

def _exact_pts(cs):
    for con in cs:
        p0 = None
        for op in con:
            if op[0] == 'curve':
                a, b, d = op[1], op[2], op[3]
                for i in range(1, 33):
                    t = i / 32; yield tuple((1-t)**3*p0[j] + 3*(1-t)**2*t*a[j] + 3*(1-t)*t*t*b[j] + t**3*d[j] for j in (0, 1))
                p0 = d
            else: p0 = op[1]; yield p0

def _undouble(gl):
    """drop an on-curve point that repeats the one before it (two curve ends that round to the same unit; rule 14)"""
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    c, f, e = list(gl.coordinates), list(gl.flags), list(gl.endPtsOfContours); keep = []; s0 = 0; ends = []
    for end in e:
        idx = list(range(s0, end + 1)); kept = []
        for j, i in enumerate(idx):
            p = idx[j - 1]
            if c[i] == c[p] and f[i] & 1 and f[p] & 1 and len(idx) - (j + 1 - len(kept)) > 3: continue
            kept.append(i)
        keep += kept; ends.append(len(keep) - 1); s0 = end + 1
    gl.coordinates = GlyphCoordinates([c[i] for i in keep]); gl.flags = bytearray(f[i] for i in keep); gl.endPtsOfContours = ends
    return gl

def _exact_x(cs):
    xs = [p[0] for p in _exact_pts(cs)]; return min(xs), max(xs)

def _exact_draw(pen, cs, dx):
    """contours of ('move', p) / ('line', p) / ('curve', c1, c2, p), drawn outer clockwise"""
    sh = lambda p: (p[0] + dx, p[1])
    for con in cs:
        # start just after a straight edge, so that edge is the one closePath draws and no point is written twice (rule 14)
        segs = con[1:]; starts = [con[0][1]] + [op[-1] for op in segs[:-1]]
        if segs and segs[-1][-1] != con[0][1]: segs = segs + [('line', con[0][1])]; starts = starts + [segs[-2][-1]]
        k = max([i for i, op in enumerate(segs) if op[0] == 'line'], default=None)
        if k is not None:
            order = segs[k + 1:] + segs[:k]; con = [('move', segs[k][-1])] + order
        for op in con:
            if op[0] == 'move': pen.moveTo(sh(op[1]))
            elif op[0] == 'line': pen.lineTo(sh(op[1]))
            else: pen.curveTo(sh(op[1]), sh(op[2]), sh(op[3]))
        pen.closePath()

def orient(cs):
    """outer contours clockwise, holes counter-clockwise"""
    def inside(p, poly):
        x, y, c = p[0], p[1], False
        for i in range(len(poly)):
            (x1, y1), (x2, y2) = poly[i - 1], poly[i]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
        return c
    res = []
    for k, c in enumerate(cs):
        depth = sum(inside(c[0], o) for j, o in enumerate(cs) if j != k)
        area = sum(c[i][0] * c[i - 1][1] - c[i - 1][0] * c[i][1] for i in range(len(c))) / 2
        res.append(c[::-1] if (area > 0) != (depth % 2 == 0) else c)
    return res

def gname(ch): return UV2AGL.get(ord(ch), 'uni%04X' % ord(ch))

def license_names(c):
    if c['license'] == 'nitelicense-1.3':
        return (hardrules.NITE_COPYRIGHT, hardrules.NITE_TEXT, hardrules.NITE_URL)
    raise SystemExit('font.json license must be nitelicense-1.3: the kit makes NiteLicense 1.3 fonts only (rules 1 and 4; was CC BY 4.0 until 2026-12-19)')

def build(name, only=None):
    c = common.config(name)
    if c.get('prebuilt'): raise SystemExit('%s came into the kit already built (no drawing script): change it with the `edit` commands or the app' % name)
    F = common.load_glyphs(c); cache_p = os.path.join(c['dir'], 'build', 'outlines.json')
    os.makedirs(os.path.dirname(cache_p), exist_ok=True)
    cache = json.load(open(cache_p)) if only and os.path.exists(cache_p) else {}
    glyphs = {}
    for ch, fn in F.GLYPHS.items():
        if only and ch not in only and ch in cache: glyphs[ch] = cache[ch]; continue
        g = fn()
        if getattr(g, 'exact', None):        # (2.7.2) a glyph drawn as exact curves is written as it is: no fill, no tracing
            glyphs[ch] = {'exact': g.exact}; continue
        img = raster(g); k = PX // DS
        for chars, (lo, hi) in c.get('clip', {}).items():          # cut anything poking past the glyph's own lines (rule 12)
            if ch in chars:
                if hi is not None: img[:max(0, (Y0 + HU - hi) * k), :] = 0
                if lo is not None: img[(Y0 + HU - lo) * k:, :] = 0
        glyphs[ch] = orient(trace(img, c.get('trace_eps'), c.get('straighten_dev', 1.5)))   # (2.11.0) font.json "trace_eps": a looser outline tolerance, so curves written with "smooth" bend evenly instead of following the pixel steps (Chief 2026-12-20: "fix rough curves")
    json.dump(glyphs, open(cache_p, 'w'))
    SB = c['side_bearing']; order = ['.notdef', 'space'] + [gname(ch) for ch in F.GLYPHS]
    cmap = {32: 'space', 0xA0: 'space'}; pens, metrics = {}, {}
    for ch, cs in glyphs.items():
        cmap[ord(ch)] = gname(ch)
        if isinstance(cs, dict):
            xmin, xmax = _exact_x(cs['exact']); lsb = SB + c['lsb_extra'].get(ch, 0); dx = lsb - xmin
            pen = TTGlyphPen(None); _exact_draw(Cu2QuPen(pen, 0.4), cs['exact'], dx)
            pens[gname(ch)] = _undouble(pen.glyph()); metrics[gname(ch)] = (round(xmax - xmin + lsb + SB + c['rsb_extra'].get(ch, 0)), lsb)
            continue
        xs = [x for q in cs for x, _ in q]; xmin, xmax = min(xs), max(xs)
        lsb = SB + c['lsb_extra'].get(ch, 0); dx = lsb - xmin; pen = TTGlyphPen(None)
        for q in cs:
            r = []
            for x, y in q:
                p = (round(x + dx), round(y))
                if not r or r[-1] != p: r.append(p)
            if len(r) > 1 and r[0] == r[-1]: r.pop()
            if len(r) < 3: continue
            if ch in c.get('smooth', ''): _smooth(pen, r, c.get('smooth_corner', 32), c.get('smooth_long', 34), c.get('smooth_step')); continue   # (2.11.0) font.json "smooth_corner" / "smooth_long"
            pen.moveTo(r[0]); [pen.lineTo(p) for p in r[1:]]; pen.closePath()
        pens[gname(ch)] = pen.glyph(); metrics[gname(ch)] = (round(xmax - xmin + lsb + SB + c['rsb_extra'].get(ch, 0)), lsb)
    pen = TTGlyphPen(None)
    for i, (x, y, w, h) in enumerate(((60, 0, 420, c['cap']), (110, 50, 320, c['cap'] - 100))):
        pts = [(x, y), (x, y + h), (x + w, y + h), (x + w, y)]
        if i: pts = pts[::-1]
        pen.moveTo(pts[0]); [pen.lineTo(q) for q in pts[1:]]; pen.closePath()
    pens['.notdef'] = pen.glyph(); metrics['.notdef'] = (540, 60)
    pens['space'] = TTGlyphPen(None).glyph(); metrics['space'] = (c['space'], 0)
    fam, sty, ver = c['family'], c['style'], c['version']; full = fam if sty == 'Regular' else fam + ' ' + sty
    cr, lic, url = license_names(c)
    fb = FontBuilder(c['upm'], isTTF=True)
    fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(pens); fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=c['ascent'], descent=c['descent'])
    fb.setupNameTable({'familyName': full, 'styleName': 'Regular', 'uniqueFontIdentifier': 'NiteCorp, LLC: %s: %s' % (full, ver),
                       'fullName': full, 'psName': full.replace(' ', '-') if sty != 'Regular' else fam.replace(' ', '') + '-Regular',
                       'version': 'Version ' + ver, 'copyright': cr, 'manufacturer': 'NiteCorp, LLC', 'designer': 'NiteCorp, LLC',
                       'description': c['description'], 'licenseDescription': lic, 'licenseInfoURL': url, 'trademark': hardrules.NITE_TRADEMARK,
                       **({'typographicFamily': fam, 'typographicSubfamily': sty} if sty != 'Regular' else {})})
    fb.setupOS2(sTypoAscender=c['ascent'], sTypoDescender=c['descent'], sTypoLineGap=0, usWinAscent=c['ascent'] + 20,
                usWinDescent=-c['descent'] + 20, sxHeight=c['xheight'], sCapHeight=c['cap'], achVendID='NITE', fsType=0,
                usWeightClass=c['weight_class'])
    fb.setupPost(); fb.font['head'].fontRevision = float(ver)
    from . import notdef; notdef.apply(fb.font, c['cap'])           # the NiteCorp .notdef: a box with this font's "?" inside
    out = common.ttf_path(c); fb.save(out)
    print('built', os.path.relpath(out, common.ROOT), 'version', ver, '-', len(order), 'glyphs,', sum(len(q) for cs in glyphs.values() for q in cs), 'points')
    ak = c.get('auto_kern')                                # (2.6.1) kerning that is part of the font, made on every build
    if ak:
        from fktool import edit
        for grp in [ak['glyphs']] + list(ak.get('also', [])):     # (2.11.0) "also": more groups, each kerned among itself (e.g. the figures)
            tmp = out + '.kern.ttf'; edit.auto_kern(out, grp, ak.get('strength', 100) / 100.0, tmp, mingap=None if grp == ak['glyphs'] else ak.get('also_mingap')); os.replace(tmp, out)
    kp = {k: v for k, v in (c.get('kern_pairs') or {}).items() if k != 'why'}   # (2.6.2) pairs set by eye, after auto_kern
    if kp:
        from fontTools.ttLib import TTFont
        from fktool import edit
        f = TTFont(out); cm = f.getBestCmap(); sub = edit._kern0(f)
        for pr, v in kp.items(): sub.kernTable[(cm[ord(pr[0])], cm[ord(pr[1])])] = int(v)
        edit._gpos(f); f.save(out + '.kp.ttf'); os.replace(out + '.kp.ttf', out); print('set', len(kp), 'kern pair(s) from font.json')
    return out
