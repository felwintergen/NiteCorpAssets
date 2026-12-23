"""Spacing audit (Chief 2026-12-12: "fix issues like in the word jumps - detect issues with words like this"):
every pair of the chosen glyphs, with the font's own kerning applied, is checked for
  TOUCH  ink of the two closer than MINGAP (less 2 units for rounding) anywhere (serifs or curves nearly meeting, as u-m and m-p in "jumps"), and
  UNEVEN the pair looking more than TOL units tighter or looser than H H (capitals) or n n (with a lowercase letter);
         a pair that is loose only because it already sits at the touch limit (e.g. f before T) is not counted.
Prints the worst pairs and a total; exit code 1 when any pair fails, so it can gate a build."""
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

ROW, WIN, DEPTH = 4, 60, 90          # same measures as the NiteLetter build's optical kerning
MINGAP, TOL = 34, 15
CAPDEPTH = DEPTH     # two capitals: how deep open sides count. A font can set its own "cap_depth" in its font.json:
                     # NiteType 70 (Chief 2026-12-12: "fix kerning for capitals"), so A V, T A, L T ... no longer close up until
                     # their slab serifs pass each other. Read by the spacing check and auto-kern alike.
def depth(a, b, cd=None): return (cd or CAPDEPTH) if (a.isupper() and b.isupper()) else DEPTH

def cap_depth(f):
    """the font's own capital depth from its font.json in the font library (FONTKIT_FONTS; matched on the family name, longest match), else DEPTH"""
    import json, os
    fam = f['name'].getDebugName(1) or ''; best, cd = '', DEPTH
    from . import common; root = common.library() or ''   # (2.13.0) the kit holds no fonts
    for d in (os.listdir(root) if os.path.isdir(root) else []):
        try: c = json.load(open(os.path.join(root, d, 'font.json')))
        except Exception: continue
        n = c.get('family', '')
        if n and (fam == n or fam.startswith(n + ' ')) and len(n) > len(best): best, cd = n, c.get('cap_depth', DEPTH)
    return cd
DEFAULT = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'

def _segs(gs, gn):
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
    gs[gn].draw(P(gs))
    return segs

def _profile(f, gs, gn):
    """left and right ink edge per row (y: x), as distances from the advance box"""
    adv = f['hmtx'][gn][0]; segs = _segs(gs, gn); L, R = {}, {}
    for y in range(-260, 900, ROW):
        xs = [a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]) for a, b in segs if (a[1] <= y < b[1]) or (b[1] <= y < a[1])]
        if xs: L[y] = min(xs); R[y] = adv - max(xs)
    return L, R

def _kerns(f):
    k = {}
    if 'kern' in f:
        for t in f['kern'].kernTables: k.update(getattr(t, 'kernTable', {}))
    if 'GPOS' in f and not k:
        for lk in f['GPOS'].table.LookupList.Lookup:
            for st in lk.SubTable:
                if getattr(st, 'Format', 0) == 1 and hasattr(st, 'PairSet'):
                    for g1, ps in zip(st.Coverage.glyphs, st.PairSet):
                        for r in ps.PairValueRecord:
                            v = getattr(r.Value1, 'XAdvance', 0) if r.Value1 else 0
                            if v: k[(g1, r.SecondGlyph)] = v
    return k

def audit(path, chars=DEFAULT, show=30, mingap=MINGAP, tol=TOL, pairs=None, dismissed=None):
    f = TTFont(path); cm = f.getBestCmap(); gs = f.getGlyphSet(); kern = _kerns(f); cd = cap_depth(f)
    os2 = f['OS/2']; XH, CAP = getattr(os2, 'sxHeight', 480) or 480, getattr(os2, 'sCapHeight', 700) or 700
    chs = [c for c in chars if ord(c) in cm]; P = {c: _profile(f, gs, cm[ord(c)]) for c in chs}
    def lsb(c): return min(P[c][0].values()) if P[c][0] else 0
    def rsb(c): return min(P[c][1].values()) if P[c][1] else 0
    def avg(a, b, D=None):
        D = D or depth(a, b, cd); top = XH if (a.islower() or b.islower()) else CAP; Ra, La = P[a][1], P[b][0]; ra, lb = rsb(a), lsb(b)
        return float(np.mean([min(Ra.get(y, 1e9), ra + D) + min(La.get(y, 1e9), lb + D) for y in range(0, int(top) + 1, ROW)]))
    T_UP = avg('H', 'H', DEPTH) if 'H' in P else 88; T_LO = avg('n', 'n') if 'n' in P else 88
    T_CAP = avg('H', 'H', cd) if 'H' in P else 88
    bad = []
    todo = [(a, b) for a, b in pairs if a in P and b in P] if pairs else [(a, b) for a in chs for b in chs]
    for a, b in todo:
            k = kern.get((cm[ord(a)], cm[ord(b)]), 0); Ra, Lb = P[a][1], P[b][0]
            close = min([Ra[y] + Lb[y2] for y in Ra for y2 in range(y - WIN, y + WIN + 1, ROW) if y2 in Lb] or [1e9]) + k
            dev = avg(a, b) + k - (T_LO if (a.islower() or b.islower()) else T_CAP if (a.isupper() and b.isupper()) else T_UP)
            why = []
            if close < mingap - 2: why.append('TOUCH %d' % round(close))      # 2 units for rounding between drawing and file
            blocked = dev > 0 and close <= mingap + 4                           # loose only because it can't come closer without touching
            if abs(dev) > tol and not blocked: why.append('UNEVEN %+d' % round(dev))
            if why: bad.append((max(mingap - close, abs(dev) - tol), a + b, ', '.join(why)))
    dz = [b for b in bad if dismissed and 'spacing ' + b[1] in dismissed]     # (2.7.0) flags Chief dismissed stay out of the count
    bad = [b for b in bad if b not in dz]
    bad.sort(reverse=True)
    if dz: print('  dismissed: %s (font.json "dismissed")' % ', '.join(b[1] for b in dz))
    print('%s: %d pairs checked, %d fail (touch under %d, or more than %d off the H H / n n look); kerning pairs in font: %d'
          % (path.split('/')[-1], len(todo), len(bad), mingap, tol, len(kern)))
    for _, p, w in bad[:show]: print('  %-3s %s' % (p, w))
    return len(bad)

def words(path, text):
    """the pairs inside the given words, checked the same way (e.g. "jumps")"""
    ws = [w for w in text.split() if w]; chs = ''.join(sorted(set(c for c in text if c.isalnum()) | {'H', 'n'}))
    pairs = sorted({(w[i], w[i + 1]) for w in ws for i in range(len(w) - 1)})
    return audit(path, chs, show=999, pairs=pairs)
