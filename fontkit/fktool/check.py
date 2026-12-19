"""Rule checks on a built font. Each finding names the kit rule it comes from. FAIL stops `pack`; NOTE is for a person to look at."""
import os, glob, re
from fontTools.ttLib import TTFont
from . import policy as hardrules
from . import common

FLAT_CAPS, FLAT_LC, FLAT_XH = 'BDEFHIKLMNPRTXZ', 'hiklmnrvwxz', 'vwxz'
FULL_SET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,:;!?\'"()-/&'

def names(f): return {n.nameID: str(n) for n in f['name'].names if n.platformID == 3}

def check_ttf(path, cfg=None, others=()):
    f = TTFont(path); out = []; nm = names(f); os2 = f['OS/2']; glyf = f['glyf']; cm = f.getBestCmap(); hm = f['hmtx']
    def add(rule, level, msg): out.append((rule, level, msg))
    fcfg = dict(cfg, styles=(cfg.get('file_styles') or {}).get(os.path.basename(path), cfg.get('styles', []))) if cfg else None
    skip = hardrules.ignored(fcfg)                    # styles (per file when set) and ignore boxes (Chief 2026-12-12)
    for k, why in skip.items(): add(12 if k != 'gaps' else 13, 'NOTE', 'not checked: %s (%s)' % (hardrules.IGNORE[k], why))
    tol = round(hardrules.OVERSHOOT_TOL * f['head'].unitsPerEm) if 'overshoot' in skip else 0
    if os2.fsType != 0: add(2, 'FAIL', 'embedding is restricted (fsType %d, must be 0)' % os2.fsType)
    fam = nm.get(16) or nm.get(1, '')
    for b in hardrules.BANNED_FONTS:
        if b.lower() in fam.lower(): add(3, 'FAIL', 'family name "%s" is or holds a banned font name (%s)' % (fam, b))
    lic = (nm.get(13, '') + ' ' + nm.get(14, '')).lower()
    ours = 'nitecorp' in nm.get(0, '').lower() or 'nitecorp' in nm.get(8, '').lower()
    if ours:
        if 'nitelicense 1.3' not in lic or hardrules.NITE_URL not in nm.get(14, ''): add(4, 'FAIL', 'NiteCorp font without the NiteLicense 1.3 license text and link')
        if 'attribution: nitecorp, llc' not in lic: add(4, 'FAIL', 'license text lacks "Attribution: NiteCorp, LLC"')
    alltext = (nm.get(0, '') + ' ' + lic).lower()
    for b in hardrules.BANNED_LICENSES:
        if ours and 'nitelicense' in alltext and b == 'All rights reserved': continue   # NiteLicense's own notice (2.8.0)
        if b.lower() in alltext: add(29, 'FAIL', 'license "%s" is kept out of the kit' % b)
    if not ours: add(1, 'NOTE', 'not a NiteCorp font: it may be in the kit only under %s' % ', '.join(hardrules.ALLOWED_LICENSES))
    for i, s in nm.items():
        if re.search(r'licen[c]e', s, re.I): add(15, 'FAIL', 'name record %d spells "licence"' % i)
    ver = nm.get(5, '').replace('Version ', '')
    if cfg and not cfg.get('files') and ver != cfg['version']: add(8, 'FAIL', 'font says version %s, font.json says %s' % (ver, cfg['version']))
    fam_of = lambda n: n.get(16) or n.get(1, '')
    for o in others:
        on = names(TTFont(o)); ov = on.get(5, '').replace('Version ', '')
        if fam_of(on) == fam_of(nm) and ov != ver:   # one version per family: only styles of the same family are compared
            add(8, 'FAIL', 'family styles differ in version: %s is %s, %s is %s' % (os.path.basename(path), ver, os.path.basename(o), ov))
    cap, xh = getattr(os2, 'sCapHeight', 0), getattr(os2, 'sxHeight', 0)
    def g(ch): return glyf[cm[ord(ch)]] if ord(ch) in cm else None
    lines_on = 'lines' not in skip
    for ch in (FLAT_CAPS + '147') * lines_on:
        q = g(ch)
        if q is not None and q.numberOfContours > 0 and (q.yMin != 0 or q.yMax != cap): add(12, 'FAIL', '"%s" runs %d..%d, not 0..%d' % (ch, q.yMin, q.yMax, cap))
    for ch in FLAT_LC * lines_on:
        q = g(ch)
        if q is not None and q.numberOfContours > 0 and q.yMin != 0: add(12, 'FAIL', '"%s" foot at %d, not on the baseline' % (ch, q.yMin))
    for ch in FLAT_XH * lines_on:
        q = g(ch)
        if q is not None and q.numberOfContours > 0 and xh and q.yMax != xh: add(12, 'FAIL', '"%s" top at %d, not the x-height %d' % (ch, q.yMax, xh))
    for chars, (lo, hi) in ((cfg or {}).get('clip', {}).items() if lines_on else ()):
        for ch in chars:
            q = g(ch)
            if q is None or q.numberOfContours <= 0: continue
            t = tol if ch in hardrules.ROUND else 0      # stencil, pixel and blocky fonts: round glyphs may overshoot a little
            if (lo is not None and not lo - t <= q.yMin <= lo) or (hi is not None and not hi <= q.yMax <= hi + t):
                add(12, 'FAIL', '"%s" runs %d..%d, its lines are %s..%s' % (ch, q.yMin, q.yMax, lo, hi))
    if cfg and 'gaps' not in skip and cfg.get('side_bearing') is not None:
        sb = cfg['side_bearing']; odd = []
        for code, gn in cm.items():
            q = glyf[gn]
            if q.numberOfContours <= 0: continue
            adv, lsb = hm[gn]; rsb = adv - q.xMax
            ch = chr(code); want_l = sb + cfg['lsb_extra'].get(ch, 0); want_r = sb + cfg['rsb_extra'].get(ch, 0)
            if q.xMin != want_l or rsb != want_r: odd.append('%s(%d,%d)' % (ch, q.xMin, rsb))
        if odd: add(13, 'FAIL', 'side bearings off the font\'s standard %d: %s' % (sb, ' '.join(odd[:20])))
        ex = sorted(set(cfg['lsb_extra']) | set(cfg['rsb_extra']))
        if ex: add(13, 'NOTE', 'spaced differently on purpose: %s (%s); confirm with Chief' % (' '.join(ex), cfg.get('spacing_exceptions_reason') or 'no reason written'))
    if cfg:
        if not cfg.get('chief_named') and not cfg.get('third_party'): add(5, 'NOTE', '"%s" is a working name: Chief has not chosen the name yet' % cfg['family'])
    for code, gn in cm.items():
        q = glyf[gn]
        if q.numberOfContours <= 0: continue
        co, ends, _ = q.getCoordinates(glyf); s = 0
        for e in ends:
            pts = [co[i] for i in range(s, e + 1)]; s = e + 1
            if len(pts) < 3: add(14, 'FAIL', '"%s" has a contour of %d points' % (chr(code), len(pts)))
            elif any(pts[i] == pts[i - 1] for i in range(len(pts))): add(14, 'FAIL', '"%s" has a doubled point' % chr(code))
    miss = [ch for ch in FULL_SET if ord(ch) not in cm]
    if miss: add(16, 'NOTE', 'not in the font: ' + ' '.join(miss))
    if cfg and cfg.get('third_party'):   # someone else's font: NiteCorp's design rules (12-14) are shown for reference, not as fails
        out = [(r, 'NOTE' if r in (12, 13, 14) and lv == 'FAIL' else lv, m + (' (not NiteCorp\'s design)' if r in (12, 13, 14) and lv == 'FAIL' else '')) for r, lv, m in out]
    tilt = tilted(f)
    drawn = bool(cfg) and not cfg.get('prebuilt') and not cfg.get('third_party')      # drawn in the kit: straight means straight
    if tilt: add(12, 'FAIL' if drawn else 'NOTE', 'tilted lines (straight edges up to 1.5 degrees off upright or level): ' + ', '.join(tilt[:12]) + (' ...' if len(tilt) > 12 else ''))
    return out

def tilted(f, min_len=60, max_dev=1.5):
    """(2.7.0) glyphs with a straight edge that is nearly but not exactly upright or level (Chief 2026-12-18: "make sure all glyphs
    arent rotated/tilted at all"); deliberate slants (more than max_dev degrees) are left alone"""
    import math
    from fontTools.pens.recordingPen import RecordingPen
    gs = f.getGlyphSet(); out = []
    for ch, gn in sorted(f.getBestCmap().items()):
        r = RecordingPen(); gs[gn].draw(r); prev = None; hit = False
        for op, a in r.value:
            if op == 'moveTo': prev = a[0]
            elif op == 'lineTo':
                q = a[0]; dx, dy = q[0] - prev[0], q[1] - prev[1]
                if math.hypot(dx, dy) >= min_len:
                    v = abs(math.degrees(math.atan2(dx, dy))) % 180; v = min(v, 180 - v)
                    h = abs(math.degrees(math.atan2(dy, dx))) % 180; h = min(h, 180 - h)
                    if 0 < min(v, h) <= max_dev and (dx and dy): hit = True
                prev = q
            elif op in ('qCurveTo', 'curveTo'): prev = a[-1]
        if hit: out.append(chr(ch))
    return out

def check_folder(cfg):
    out = []; d = cfg['dir']
    for need in ('LICENSE.txt', 'README.txt'):
        if not os.path.exists(os.path.join(d, need)): out.append((16, 'FAIL', 'missing ' + need))
    if not glob.glob(os.path.join(d, '*-specimen.png')): out.append((16, 'FAIL', 'missing the 4:3 specimen sheet (`fontkit.py specimen`)'))
    lp = os.path.join(d, 'LICENSE.txt')       # (2.7.3, Chief 2026-12-19: "all our font licenses should note if embedding is allowed")
    if not cfg.get('third_party') and os.path.exists(lp) and 'embedding:' not in open(lp, encoding='utf8').read().lower():
        out.append((2, 'FAIL', 'LICENSE.txt does not say whether embedding is allowed (add an "Embedding: allowed ..." line)'))
    if not cfg.get('third_party') and not common.namecheck_recorded(cfg): out.append((5, 'FAIL', 'no recorded name check in NAMECHECK.md (`fontkit.py name-check`)'))
    for p in glob.glob(os.path.join(d, '*.txt')) + glob.glob(os.path.join(d, '*.md')):
        if re.search(r'licen[c]e', open(p, encoding='utf8').read(), re.I): out.append((15, 'FAIL', os.path.basename(p) + ' spells "licence"'))
    return out

def dismiss(findings, cfg):
    """(2.7.0) take out the flags dismissed in font.json "dismissed" (`fontkit.py dismiss`): a finding is dismissed when its text
    holds a dismissed flag's text. They are listed, not counted."""
    dz = [d['flag'] for d in (cfg or {}).get('dismissed', []) if not d['flag'].startswith('spacing ')]
    keep, gone = [], []
    for f in findings: (gone if any(d.lower() in ('rule %d %s' % (f[0], f[2])).lower() for d in dz) else keep).append(f)
    for f in gone: print('  dismissed: rule %d %s' % (f[0], f[2]))
    return keep

def report(findings):
    for rule, level, msg in findings: print('  %-4s rule %-2d %s' % (level, rule, msg))
    fails = sum(1 for f in findings if f[1] == 'FAIL')
    print('  %d fail, %d note' % (fails, len(findings) - fails)); return fails
