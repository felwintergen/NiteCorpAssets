"""Targeted edits to an existing .ttf. Each writes a NEW file and changes only what it names (rule 11)."""
import os
from fontTools.ttLib import TTFont
from . import policy as hardrules

def _open(path, source_license=None):
    """open a font for editing only if its license keeps the kit CC BY (rule 1)"""
    f = TTFont(path); nm = {n.nameID: str(n) for n in f['name'].names}
    text = ' '.join(nm.get(i, '') for i in (0, 13, 14)).lower() + ' ' + (source_license or '').lower()
    if f['OS/2'].fsType != 0: raise SystemExit('refused (rule 2): this font restricts embedding')
    for b in hardrules.BANNED_LICENSES:
        if b.lower() in text: raise SystemExit('refused (rule 29): this font is under "%s"; the kit never edits it' % b)
    ours = 'nitecorp' in text and 'cc by 4.0' in text
    ok = ours or any(k in text for k in ('cc0', 'public domain', 'creativecommons.org/publicdomain', 'cc by 4.0', 'creativecommons.org/licenses/by/4.0'))
    if not ok: raise SystemExit('refused (rule 1): no CC BY, CC0 or public domain license found in this font. If its license file says '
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

def set_cc_by(path, out=None, sl=None):
    f = _open(path, sl)
    _setname(f, 13, 'This Font Software is licensed under the Creative Commons Attribution 4.0 International License (CC BY 4.0). Attribution: NiteCorp, LLC.')
    _setname(f, 14, hardrules.CC_BY_URL); f['OS/2'].fsType = 0
    o = _out(path, out); f.save(o); print('CC BY 4.0, embedding allowed ->', o, '(rule 4: only for fonts that are ours to license; a CC BY font from someone else keeps its own credit)')
