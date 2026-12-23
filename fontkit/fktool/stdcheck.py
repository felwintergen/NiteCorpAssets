"""Standard checker: font standards outside the kit's rules. It only warns (WARN); `check`, export and `pack` never wait on it.

Three checks (Chief 2026-12-12):
  keyboard  every character of the standard USA keyboard (printable ASCII, U+0020..U+007E)
  weight    the weight number matches the style name; custom (non-standard) styles and the base style are exempt.
            The base style is Regular or the first style of its family.
  settings  font settings that should be filled in: underline, style flags, cap / x-height, basic names
  metrics   metric flags and line metrics: typo metrics flag, Windows lines cover every glyph, the three line sets agree
"""
import os, glob, json
from fontTools.ttLib import TTFont

US_KEYBOARD = ''.join(chr(c) for c in range(0x20, 0x7F))
WEIGHTS = {'thin': 100, 'hairline': 100, 'extralight': 200, 'ultralight': 200, 'light': 300, 'regular': 400, 'normal': 400, 'book': 400,
           'medium': 500, 'semibold': 600, 'demibold': 600, 'bold': 700, 'extrabold': 800, 'ultrabold': 800, 'black': 900, 'heavy': 900}
SLANTS = ('italic', 'oblique')

def style_weight(style):
    """The weight a standard style name stands for, or None for a custom (non-standard) style."""
    s = (style or 'Regular').lower().replace(' ', '').replace('-', '')
    for sl in SLANTS:
        if s.endswith(sl): s = s[:-len(sl)] or 'regular'
    return WEIGHTS.get(s)

def is_base(style, first):
    return (style or 'Regular').strip().lower() == 'regular' or bool(first)

def weight_finding(style, weight, first):
    want = style_weight(style)
    if want is None: return None                          # custom style: exempt
    if is_base(style, first): return None                 # base style: exempt
    if weight != want: return 'weight is %d but the style "%s" is %d' % (weight, style, want)
    return None

def first_style(path, cfg):
    """True when this is the first style of its family: font.json "first_style" when set; otherwise when it is the only font of
    its family in the font library (FONTKIT_FONTS); for a bare .ttf, the only file of its family in its folder."""
    if cfg is not None:
        if 'first_style' in cfg: return bool(cfg['first_style'])
        from . import common
        fam = [c for c in (common.config(d) for d in common.library_dirs()) if c['family'] == cfg['family']]
        return len(fam) <= 1
    fam = family_of(TTFont(path)); d = os.path.dirname(os.path.abspath(path))
    return sum(1 for o in glob.glob(os.path.join(d, '*.ttf')) if family_of(TTFont(o)) == fam) <= 1

def nm(f): return {n.nameID: str(n) for n in f['name'].names if n.platformID == 3}
def family_of(f): n = nm(f); return n.get(16) or n.get(1, '')
def style_of(f): n = nm(f); return n.get(17) or n.get(2) or 'Regular'

def check(path, cfg=None):
    f = TTFont(path); out = []; add = lambda kind, msg: out.append((kind, msg))
    cm = f.getBestCmap() or {}
    miss = [ch for ch in US_KEYBOARD if ord(ch) not in cm]
    if miss: add('keyboard', 'missing USA keyboard characters: ' + ' '.join('space' if c == ' ' else c for c in miss))
    os2 = f['OS/2']; style = style_of(f)
    w = weight_finding(style, os2.usWeightClass, first_style(path, cfg))
    if w: add('weight', w)
    post = f['post']
    if not post.underlineThickness: add('settings', 'no underline thickness (post.underlineThickness is 0)')
    if not post.underlinePosition: add('settings', 'no underline position (post.underlinePosition is 0)')
    fs = os2.fsSelection
    if not fs & (1 | 1 << 5 | 1 << 6): add('settings', 'no style flag set (fsSelection has none of Regular, Bold, Italic)')
    if os2.version < 2 or not getattr(os2, 'sCapHeight', 0): add('settings', 'no cap height in OS/2')
    if os2.version < 2 or not getattr(os2, 'sxHeight', 0): add('settings', 'no x-height in OS/2')
    out += metrics(f)
    n = nm(f)
    for i, what in ((1, 'family'), (2, 'style'), (4, 'full name'), (5, 'version'), (6, 'PostScript name')):
        if not n.get(i): add('settings', 'no %s name (name ID %d)' % (what, i))
    return out

def metrics(f):
    """Metric flags and line metrics (Chief 2026-12-12: "add to standard checker: metric flags")."""
    out = []; add = lambda msg: out.append(('metrics', msg)); os2 = f['OS/2']; hh = f['hhea']; hd = f['head']
    if not os2.fsSelection & 1 << 7: add('typo metrics flag not set (fsSelection USE_TYPO_METRICS): line height can differ between programs')
    if os2.usWinAscent < hd.yMax: add('Windows top line %d is below the tallest glyph %d: tops can be cut off on Windows' % (os2.usWinAscent, hd.yMax))
    if os2.usWinDescent < -hd.yMin: add('Windows bottom line %d is above the lowest glyph %d: bottoms can be cut off on Windows' % (-os2.usWinDescent, hd.yMin))
    if (hh.ascent, hh.descent, hh.lineGap) != (os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap):
        add('Mac lines (hhea %d/%d/%d) and typo lines (%d/%d/%d) differ: line height can differ between Mac and Windows'
            % (hh.ascent, hh.descent, hh.lineGap, os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap))
    if not os2.fsSelection & 1 << 7 and (os2.usWinAscent, os2.usWinDescent) != (os2.sTypoAscender, -os2.sTypoDescender):
        add('without the typo flag Windows uses its own lines (%d/%d), not the typo lines (%d/%d)' % (os2.usWinAscent, -os2.usWinDescent, os2.sTypoAscender, os2.sTypoDescender))
    if hd.flags & 1 == 0: add('baseline flag not set (head.flags bit 0: baseline at y=0)')
    return out

def report(findings):
    for kind, msg in findings: print('  WARN %-9s %s' % (kind, msg))
    print('  %d warning%s (standard checker: warnings only, nothing is held back)' % (len(findings), '' if len(findings) == 1 else 's'))
