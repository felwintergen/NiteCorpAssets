"""Targeted edits to an existing .ttf. Each writes a NEW file and changes only what it names (rule 11)."""
import os
from fontTools.ttLib import TTFont
from . import policy as hardrules

def _open(path, source_license=None):
    """open a font for editing only if its license fits the kit (rule 1): NiteCorp's own (NiteLicense 1.3), CC0, public domain or CC BY"""
    f = TTFont(path); nm = {n.nameID: str(n) for n in f['name'].names}
    text = ' '.join(nm.get(i, '') for i in (0, 13, 14)).lower() + ' ' + (source_license or '').lower()
    if f['OS/2'].fsType != 0: raise SystemExit('refused (rule 2): this font restricts embedding')
    for b in hardrules.BANNED_LICENSES:
        if b == 'All rights reserved' and 'nitecorp' in text and 'nitelicense' in text: continue   # NiteLicense's own notice (2.8.0)
        if b.lower() in text: raise SystemExit('refused (rule 29): this font is under "%s"; the kit never edits it' % b)
    ours = 'nitecorp' in text and ('nitelicense' in text or 'cc by 4.0' in text)
    ok = ours or any(k in text for k in ('nitelicense', 'cc0', 'public domain', 'creativecommons.org/publicdomain', 'cc by 4.0', 'creativecommons.org/licenses/by/4.0'))
    if not ok: raise SystemExit('refused (rule 1): no NiteLicense, CC BY, CC0 or public domain license found in this font. If its license file says '
                                'one of those, pass --source-license "CC0 1.0" (or "Public domain", "CC BY 4.0") after checking it.')
    return f

def _out(path, out):
    out = out or os.path.splitext(path)[0] + '.edited.ttf'
    if os.path.abspath(out) == os.path.abspath(path): raise SystemExit('edits never write over the file they were given (rule 11): pass another --out')
    return out

def _setname(f, nid, s):
    for n in f['name'].names:
        if n.nameID == nid: f['name'].setName(s, nid, n.platformID, n.platEncID, n.langID)
    if not any(n.nameID == nid for n in f['name'].names): f['name'].setName(s, nid, 3, 1, 0x409)

def rename(path, family, out=None, sl=None):
    f = _open(path, sl); nm = {n.nameID: str(n) for n in f['name'].names}; style = nm.get(17) or 'Regular'
    full = family if style == 'Regular' else family + ' ' + style; ver = nm.get(5, '').replace('Version ', '')
    for nid, s in ((1, full), (4, full), (6, full.replace(' ', '-') if style != 'Regular' else family.replace(' ', '') + '-Regular'),
                   (3, 'NiteCorp, LLC: %s: %s' % (full, ver))): _setname(f, nid, s)
    if 16 in nm: _setname(f, 16, family)
    o = _out(path, out); f.save(o); print('renamed to', full, '->', o, '(rule 20: rename the folder, README, license file, credits too)')

def set_version(path, version, out=None, sl=None):
    f = _open(path, sl); nm = {n.nameID: str(n) for n in f['name'].names}
    _setname(f, 5, 'Version ' + version); _setname(f, 3, 'NiteCorp, LLC: %s: %s' % (nm.get(4, ''), version)); f['head'].fontRevision = float(version)
    o = _out(path, out); f.save(o); print('version', version, '->', o, '(rule 8: every style in the family gets the same number)')

def respace(path, gap, out=None, sl=None):
    """every glyph gets the same side bearing (half the gap) on both sides"""
    f = _open(path, sl); glyf, hm = f['glyf'], f['hmtx']; sb = gap // 2; n = 0
    for gn in f.getGlyphOrder():
        g = glyf[gn]
        if g.numberOfContours <= 0: continue
        dx = sb - g.xMin
        if dx: g.coordinates.translate((dx, 0)); g.recalcBounds(glyf)
        hm[gn] = (g.xMax + sb, sb); n += 1
    o = _out(path, out); f.save(o); print('respaced', n, 'glyphs to a', sb * 2, 'unit gap ->', o)

def center_hyphen(path, out=None, sl=None):
    f = _open(path, sl); glyf = f['glyf']; cm = f.getBestCmap(); cap = f['OS/2'].sCapHeight
    for code in (0x2D, 0x2013, 0x2014):
        if code in cm:
            g = glyf[cm[code]]; dy = round(cap / 2 - (g.yMin + g.yMax) / 2)
            if dy: g.coordinates.translate((0, dy)); g.recalcBounds(glyf)
    o = _out(path, out); f.save(o); print('dashes centered on the capitals ->', o)

def notdef(path, out=None, sl=None):
    """the NiteCorp .notdef: a box with the font's own "?" inside (Chief 2026-12-12)"""
    from . import notdef as nd
    f = _open(path, sl); used = nd.apply(f); o = _out(path, out); f.save(o)
    print('.notdef is a box with the font\'s "?" inside ->' if used else '.notdef is a plain box (the font has no "?") ->', o)

def set_nitelicense(path, out=None, sl=None, version=None):
    """(2.8.0) NiteLicense 1.3 names (Chief 2026-12-19): our own fonts only; with version, also the version (name IDs 3 and 5, head)"""
    f = _open(path, sl)
    _setname(f, 0, hardrules.NITE_COPYRIGHT); _setname(f, 7, hardrules.NITE_TRADEMARK); _setname(f, 13, hardrules.NITE_TEXT); _setname(f, 14, hardrules.NITE_URL); f['OS/2'].fsType = 0
    if version:
        old = {n.nameID: str(n) for n in f['name'].names}.get(5, '').replace('Version ', '')
        for n in f['name'].names:
            if n.nameID == 5: n.string = 'Version ' + version
            if n.nameID == 3 and old: n.string = str(n).replace(old, version)
        f['head'].fontRevision = float(version)
    o = _out(path, out); f.save(o); print(hardrules.NITE_LICENSE + ', embedding allowed' + (', version ' + version if version else '') + ' ->', o)

def set_cc_by(path, out=None, sl=None):
    f = _open(path, sl)
    _setname(f, 13, 'This Font Software is licensed under the Creative Commons Attribution 4.0 International License (CC BY 4.0). Attribution: NiteCorp, LLC.')
    _setname(f, 14, hardrules.CC_BY_URL); f['OS/2'].fsType = 0
    o = _out(path, out); f.save(o); print('CC BY 4.0, embedding allowed ->', o, '(rule 4: only for fonts that are ours to license; a CC BY font from someone else keeps its own credit)')


# ---- line up and kerning for the glyphs you choose (same method as the app)
def _lines(f):
    os2 = f['OS/2']; cm = f.getBestCmap(); glyf = f['glyf']
    def top(ch, low=False):
        g = cm.get(ord(ch)); 
        if not g or glyf[g].numberOfContours <= 0: return None
        glyf[g].recalcBounds(glyf); return glyf[g].yMin if low else glyf[g].yMax
    cap = os2.sCapHeight or top('H') or 700; xh = os2.sxHeight or top('x') or 500
    return {'base': 0, 'cap': cap, 'xh': xh, 'asc': top('l') or top('b') or round(cap * 1.06), 'desc': top('p', True) or -round(cap * .3)}

OWN = [('ABCDEFGHIJKLMNOPRSTUVWXYZ0123456789!?&%#\u00a9\u00ae', 'base', 'cap'), ('Q', None, 'cap'), ('acemnorsuvwxz', 'base', 'xh'),
       ('bdfhkli', 'base', 'asc'), ('gpqy', 'desc', 'xh'), ('j', 'desc', 'asc'), ('t', 'base', None)]

def set_chars(spec):
    """code points of 'set:latin+greek', 'set:keyboards' (every keyboard set) or 'set:all' (keyboards and emoji)"""
    import json, os
    data = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'app', 'charsets.json'), encoding='utf8'))
    ids = spec.split(':', 1)[1].split('+'); names = [s['id'] for s in data['sets']]
    if 'all' in ids: ids = names
    elif 'keyboards' in ids: ids = [i for i in names if i != 'emoji'] + [i for i in ids if i != 'keyboards']
    bad = [i for i in ids if i not in names]
    if bad: raise SystemExit('unknown set: ' + ', '.join(bad) + ' (sets: ' + ', '.join(names) + ', keyboards, all)')
    out = set()
    for s in data['sets']:
        if s['id'] in ids:
            for a, b in s['ranges']: out.update(range(a, b + 1))
    return sorted(out)

def _pick(f, chars):
    """the glyphs you choose as (character, glyph name); ALL means every glyph with an outline; set:NAME a character set"""
    cm = f.getBestCmap(); glyf = f['glyf']; out = []; seen = set()
    src = sorted(cm) if chars == 'ALL' else set_chars(chars) if chars.startswith('set:') else [ord(c) for c in chars]
    for cp in src:
        gn = cm.get(cp)
        if gn and gn not in seen and glyf[gn].numberOfContours > 0: seen.add(gn); out.append((chr(cp), gn))
    return out

def line_up(path, chars, lo=None, hi=None, out=None, sl=None):
    """stretch each chosen glyph up or down so its bottom and top sit on the lines; widths and gaps stay"""
    f = _open(path, sl); glyf = f['glyf']; cm = f.getBestCmap(); L = _lines(f); n = 0; skipped = []
    for v in (lo, hi):
        if v and v not in L: raise SystemExit('unknown line "%s" (lines: %s)' % (v, ', '.join(L)))
    picked = _pick(f, chars); have = {c for c, _ in picked}
    skipped = [] if chars == 'ALL' or chars.startswith('set:') else [c for c in chars if c not in have]
    for ch, gn in picked:
        g = glyf[gn]
        own = next(((a, b) for cs, a, b in OWN if ch in cs), (None, None))
        l = L[lo] if lo else (L[own[0]] if own[0] else None); h = L[hi] if hi else (L[own[1]] if own[1] else None)
        if l is None and h is None or (l is not None and h is not None and l >= h): skipped.append(ch); continue
        g.recalcBounds(glyf); y0, y1 = g.yMin, g.yMax; c = g.coordinates
        if l is not None and h is not None and y1 > y0:
            k = (h - l) / (y1 - y0)
            for i in range(len(c)):
                y = round(l + (c[i][1] - y0) * k); c[i] = (c[i][0], l if c[i][1] == y0 else h if c[i][1] == y1 else y)
        else:
            dy = (l - y0) if l is not None else (h - y1); c.translate((0, dy))
        g.recalcBounds(glyf); n += 1
    o = _out(path, out); f.save(o)
    print('lined up', n, 'glyph(s) ->', o + ('; left as they were: ' + ' '.join(skipped) if skipped else ''))

from fktool.spacing import MINGAP

def _edges(f, gn, ys):
    from fontTools.pens.basePen import BasePen
    segs = []
    class P(BasePen):
        def _moveTo(self, p): self.s = self.c = p
        def _lineTo(self, p): segs.append((self.c, p)); self.c = p
        def _curveToOne(self, a, b, p):
            c0 = self.c
            for t in range(1, 9):
                u = t / 8; q = tuple((1-u)**3*c0[i] + 3*(1-u)**2*u*a[i] + 3*(1-u)*u*u*b[i] + u**3*p[i] for i in (0, 1)); segs.append((self.c, q)); self.c = q
        def _qCurveToOne(self, a, p):
            c0 = self.c
            for t in range(1, 9):
                u = t / 8; q = tuple((1-u)**2*c0[i] + 2*u*(1-u)*a[i] + u*u*p[i] for i in (0, 1)); segs.append((self.c, q)); self.c = q
        def _closePath(self):
            if self.c != self.s: segs.append((self.c, self.s))
    f.getGlyphSet()[gn].draw(P(f.getGlyphSet()))
    out = []
    for y in ys:
        xs = [a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]) for a, b in segs if (a[1] <= y < b[1]) or (b[1] <= y < a[1])]
        out.append((min(xs), max(xs)) if xs else None)
    return out

def _look_gap(f, a, b, sb, L):
    ys = [L['desc'] + (k + .5) * (L['asc'] - L['desc']) / 40 for k in range(40)]
    ea, eb = _edges(f, a, ys), _edges(f, b, ys); adv = f['hmtx'][a][0]; cap = sb * 2 * 2.5; glyf = f['glyf']
    ga, gb = glyf[a], glyf[b]; ga.recalcBounds(glyf); gb.recalcBounds(glyf); tot = n = 0
    for k in range(40):
        if not ea[k] and not eb[k]: continue
        if ea[k] and eb[k]: d = adv + eb[k][0] - ea[k][1]
        else: d = max(adv + (eb[k][0] if eb[k] else gb.xMin) - (ea[k][1] if ea[k] else ga.xMax), cap * .8)
        tot += min(d, cap); n += 1
    return tot / n if n else sb * 2

def auto_kern(path, chars, strength=1.0, out=None, sl=None, mingap=None):
    """kern every pair among the chosen glyphs so each looks as far apart as H H (n n with a lowercase letter): the spacing
    check's own measure (2026-12-12), so a pair this sets passes it; never closer than the check's touch limit"""
    from fktool import spacing as S
    import numpy as np
    f = _open(path, sl); cm = f.getBestCmap(); gs_ = f.getGlyphSet(); os2 = f['OS/2']
    XH, CAP = getattr(os2, 'sxHeight', 480) or 480, getattr(os2, 'sCapHeight', 700) or 700
    cd = S.cap_depth(f)
    picked = [(c, gn) for c, gn in _pick(f, chars)]
    need = {c for c, _ in picked} | {c for c in 'Hn' if ord(c) in cm}
    P = {c: S._profile(f, gs_, cm[ord(c)]) for c in need}
    def avg(a, b, D=None):
        D = D or S.depth(a, b, cd); top = XH if (a.islower() or b.islower()) else CAP; Ra, La = P[a][1], P[b][0]
        ra, lb = (min(Ra.values()) if Ra else 0), (min(La.values()) if La else 0)
        return float(np.mean([min(Ra.get(y, 1e9), ra + D) + min(La.get(y, 1e9), lb + D) for y in range(0, int(top) + 1, S.ROW)]))
    T_UP = avg('H', 'H', S.DEPTH) if 'H' in P else 88; T_CAP = avg('H', 'H', cd) if 'H' in P else 88
    T_LO = avg('n', 'n') if 'n' in P else T_UP
    sub = _kern0(f); n = 0; upm = f['head'].unitsPerEm
    for a, ga in picked:
        for b, gb in picked:
            if not P[a][1] or not P[b][0]: continue
            t = T_LO if (a.islower() or b.islower()) else T_CAP if (a.isupper() and b.isupper()) else T_UP
            v = (t - avg(a, b)) * strength
            Ra, Lb = P[a][1], P[b][0]
            close = min([Ra[y] + Lb[y2] for y in Ra for y2 in range(y - S.WIN, y + S.WIN + 1, S.ROW) if y2 in Lb] or [1e9])
            v = max(v, (mingap or MINGAP) - close)                   # never closer than the touch limit (or a wider one asked for, 2.11.0)
            v = int(round(max(-upm * .15, min(upm * .05, v))))
            if abs(v) < 4: sub.kernTable.pop((ga, gb), None)
            else: sub.kernTable[(ga, gb)] = v; n += 1
    _gpos(f); o = _out(path, out); f.save(o); print('kerned', n, 'pair(s) among', len(picked), 'glyph(s) ->', o)

def _kern0(f):
    """the font's format 0 kern subtable, made if missing"""
    from fontTools.ttLib import newTable
    from fontTools.ttLib.tables._k_e_r_n import KernTable_format_0
    if 'kern' in f: kt = f['kern']; sub = next((t for t in kt.kernTables if getattr(t, 'format', 0) == 0), None)
    else: kt = newTable('kern'); kt.version = 0; kt.kernTables = []; f['kern'] = kt; sub = None
    if sub is None:
        sub = KernTable_format_0(); sub.version = 0; sub.coverage = 1; sub.format = 0; sub.kernTable = {}; kt.kernTables.append(sub)
        if 'GPOS' in f:                                          # a font kerned only in GPOS keeps its pairs (they were dropped when the
            from fktool.spacing import _kerns                    # GPOS was rewritten from the kern table alone, 2026-12-12)
            sub.kernTable.update(_kerns(f))
    return sub

def transform(path, chars, dx=0, dy=0, rot=0.0, scale=100.0, keep_gap=True, out=None, sl=None):
    """move (units), rotate (degrees, about each glyph's middle) and scale (%) the glyphs you choose"""
    import math
    if scale <= 0: raise SystemExit('scale must be above 0')
    f = _open(path, sl); glyf, hm = f['glyf'], f['hmtx']; k = scale / 100; a = math.radians(rot); cs, sn = math.cos(a), math.sin(a); n = 0
    ref = f.getBestCmap().get(ord('H')); sb = None
    if ref and glyf[ref].numberOfContours > 0: glyf[ref].recalcBounds(glyf); sb = glyf[ref].xMin
    for _, gn in _pick(f, chars):
        g = glyf[gn]; g.recalcBounds(glyf); cx, cy = (g.xMin + g.xMax) / 2, (g.yMin + g.yMax) / 2; c = g.coordinates; adv, lsb = hm[gn]
        for i in range(len(c)):
            x, y = (c[i][0] - cx) * k, (c[i][1] - cy) * k
            c[i] = (round(cx + x * cs - y * sn), round(cy + x * sn + y * cs))
        g.recalcBounds(glyf)
        if (rot or k != 1) and keep_gap and sb is not None:
            g.coordinates.translate((sb - g.xMin, 0)); g.recalcBounds(glyf); adv = g.xMax + sb
        elif k != 1: adv = round(adv * k)
        if dx or dy: g.coordinates.translate((dx, dy)); g.recalcBounds(glyf)
        hm[gn] = (adv, g.xMin); n += 1
    o = _out(path, out); f.save(o); print('changed', n, 'glyph(s) ->', o)

def set_kern(path, chars, value, out=None, sl=None):
    """give every pair among the glyphs you choose one kerning value (0 removes it); a two-letter pair sets just that pair"""
    f = _open(path, sl); sub = _kern0(f); gs = [gn for _, gn in _pick(f, chars)]; v = round(value); n = 0
    pairs = [(gs[0], gs[1])] if chars != 'ALL' and not chars.startswith('set:') and len(chars) == 2 and len(gs) == 2 else [(a, b) for a in gs for b in gs]
    for p in pairs:
        if v: sub.kernTable[p] = v
        else: sub.kernTable.pop(p, None)
        n += 1
    _gpos(f); o = _out(path, out); f.save(o); print('set', n, 'pair(s) to', v, '->', o)

def _gpos(f):
    """write the kern table's pairs as a GPOS 'kern' feature too (DFLT and latn); a GPOS with other features is left alone"""
    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
    if 'GPOS' in f:
        tags = {r.FeatureTag for r in (f['GPOS'].table.FeatureList.FeatureRecord if f['GPOS'].table.FeatureList else [])}
        if tags - {'kern'}: print('GPOS left as it was (it has other features:', ' '.join(sorted(tags - {'kern'})) + ')'); return
        del f['GPOS']
    pairs = _kern0(f).kernTable if 'kern' in f else {}
    if not pairs: return
    body = '\n'.join('  pos %s %s %d;' % (a, b, v) for (a, b), v in sorted(pairs.items()))
    addOpenTypeFeaturesFromString(f, 'languagesystem DFLT dflt;\nlanguagesystem latn dflt;\nfeature kern {\n' + body + '\n} kern;\n', tables=['GPOS'])

def add_set(path, spec, out=None, sl=None):
    """add an empty glyph for every character of the sets that the font does not have yet"""
    from fontTools.ttLib.tables._g_l_y_f import Glyph
    from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
    f = _open(path, sl); cm = f.getBestCmap(); glyf, hm = f['glyf'], f['hmtx']; upm = f['head'].unitsPerEm
    ref = cm.get(ord('H')); sb = 40
    if ref and glyf[ref].numberOfContours > 0: glyf[ref].recalcBounds(glyf); sb = glyf[ref].xMin
    order = f.getGlyphOrder(); names = set(order); new = {}
    for cp in set_chars(spec if spec.startswith('set:') else 'set:' + spec):
        if cp in cm: continue
        gn = ('uni%04X' % cp) if cp <= 0xFFFF else ('u%X' % cp)
        while gn in names: gn += '.1'
        names.add(gn); order.append(gn); glyf.glyphs[gn] = Glyph()
        hm.metrics[gn] = (upm if cp == 0x3000 else upm // 4 if cp in (0x20, 0xA0) else sb * 2, 0); new[cp] = gn
    f.setGlyphOrder(order); glyf.glyphOrder = order
    if 'post' in f and f['post'].formatType == 2.0: f['post'].extraNames = []; f['post'].mapping = {}
    tabs = f['cmap'].tables
    if any(cp > 0xFFFF for cp in new) and not any(t.format == 12 for t in tabs):
        for pid, eid in ((0, 4), (3, 10)):
            t = CmapSubtable.newSubtable(12); t.platformID, t.platEncID, t.language = pid, eid, 0; t.cmap = dict(cm); tabs.append(t)
    for t in tabs:
        if t.format == 12 or (t.format == 4 and t.platformID in (0, 3)):
            for cp, gn in new.items():
                if t.format == 12 or cp <= 0xFFFF: t.cmap[cp] = gn
    f['maxp'].numGlyphs = len(order)
    o = _out(path, out); f.save(o); print('added', len(new), 'empty glyph(s) ->', o)
