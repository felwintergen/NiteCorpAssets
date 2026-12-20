"""Join audit (Chief 2026-12-12: "i was talking about letters not connecting cleanly", the word "jumps"): finds places where
strokes of one glyph do not meet cleanly, on the font's own outlines:
  STEP   a short ledge between two corners (a shelf or notch where a bowl or arch meets a stem, as in u, m and p),
  KINK   a shallow bend between two long runs (a note: most are designed joins of a slanted stroke and a bar; look at them),
  SPUR   a thin sliver or point sticking out past where two shapes overlap,
  STUB   a short straight (level or upright) bit where a slanted stroke runs into a serif or bar, carrying on almost in
         the stroke's line: the stroke pokes out past the serif's end (Chief 2026-12-12: "letter connects still have irregular parts").
Corners that are part of the design are left out: square corners of stems, serifs and arm ends (about 90 degrees with long
sides), and the round ends of strokes. Prints each finding with its place; `--marks out.png` draws them in red."""
import math
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen

STEP_MAX, TURN_MIN, KINK_MIN, KINK_MAX, LONG = 24, 50, 18, 50, 40

def _contours(gs, gn):
    pen = DecomposingRecordingPen(gs); gs[gn].draw(pen); out, cur = [], []
    for op, args in pen.value:
        if op == 'moveTo': cur = [args[0]]
        elif op == 'lineTo': cur.append(args[0])
        elif op == 'qCurveTo':                       # flatten
            pts = [cur[-1]] + list(args)
            for i in range(1, len(pts) - 1):
                a = pts[i - 1] if i == 1 else ((pts[i - 1][0] + pts[i][0]) / 2, (pts[i - 1][1] + pts[i][1]) / 2)
                b = pts[i]; c = pts[i + 1] if i == len(pts) - 2 else ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2)
                for t in (0.25, 0.5, 0.75, 1.0): cur.append(((1-t)**2*a[0] + 2*t*(1-t)*b[0] + t*t*c[0], (1-t)**2*a[1] + 2*t*(1-t)*b[1] + t*t*c[1]))
        elif op in ('closePath', 'endPath'):
            while len(cur) > 1 and math.dist(cur[-1], cur[0]) < 0.5: cur.pop()   # a closed contour that ends on its own start point (no zero-long closing edge)
            if len(cur) > 2: out.append(cur)
            cur = []
    return out

def _turn(a, b, c):
    a1 = math.atan2(b[1] - a[1], b[0] - a[0]); a2 = math.atan2(c[1] - b[1], c[0] - b[0])
    d = math.degrees(a2 - a1)
    while d > 180: d -= 360
    while d < -180: d += 360
    return d

def audit_glyph(gs, gn):
    found = []
    for c in _contours(gs, gn):
        n = len(c)
        L = [math.dist(c[i], c[(i + 1) % n]) for i in range(n)]
        T = [_turn(c[i - 1], c[i], c[(i + 1) % n]) for i in range(n)]
        for i in range(n):
            j = (i + 1) % n
            # STEP: a short edge between two real corners turning the same way or opposite (a ledge)
            if L[i] < STEP_MAX and abs(T[i]) > TURN_MIN and abs(T[j]) > TURN_MIN and L[i - 1] > 6 and L[j] > 6:
                mx, my = (c[i][0] + c[j][0]) / 2, (c[i][1] + c[j][1]) / 2
                found.append(('STEP', (round(mx), round(my)), '%d long, turns %d / %d' % (L[i], T[i], T[j])))
            # KINK: two long runs meeting at a shallow corner that is neither smooth nor a design corner
            if KINK_MIN < abs(T[i]) < KINK_MAX and L[i - 1] > LONG and L[i] > LONG:
                found.append(('KINK', (round(c[i][0]), round(c[i][1])), 'bends %d' % T[i]))
            # STUB: a short level/upright edge between a long slanted run (almost in its line) and a longer run
            ax = abs(c[i][0] - c[j][0]) < 0.6 or abs(c[i][1] - c[j][1]) < 0.6
            if ax and 4 <= L[i] <= 40:
                def _sl(p, q): t = abs(math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))) % 90; return 10 < t < 80 and math.dist(p, q) > 60
                k = (j + 1) % n
                if (_sl(c[j], c[k]) and abs(T[j]) < 45 and L[i - 1] > 20) or (_sl(c[i - 1], c[i]) and abs(T[i]) < 45 and L[j] > 20):
                    mx, my = (c[i][0] + c[j][0]) / 2, (c[i][1] + c[j][1]) / 2
                    found.append(('STUB', (round(mx), round(my)), '%d long' % L[i]))
            # SPUR: a very sharp point (over 150 degrees of turn)
            if abs(T[i]) > 150 and min(L[i - 1], L[i]) > 3:
                found.append(('SPUR', (round(c[i][0]), round(c[i][1])), 'turns %d' % T[i]))
    # one finding per spot
    out = []
    for f in found:
        if not any(g[0] == f[0] and math.dist(g[1], f[1]) < 20 for g in out): out.append(f)
    return out

def audit(path, chars=None, show=True, marks=None):
    f = TTFont(path); cm = f.getBestCmap(); gs = f.getGlyphSet()
    chars = chars or ''.join(chr(u) for u in sorted(cm) if 32 < u < 127)
    res = {}
    for ch in chars:
        if ord(ch) not in cm: continue
        r = audit_glyph(gs, cm[ord(ch)])
        if r: res[ch] = r
    total = sum(1 for v in res.values() for x in v if x[0] != 'KINK'); notes = sum(1 for v in res.values() for x in v if x[0] == 'KINK')
    print('%s: %d glyphs checked, %d faults (STEP, SPUR, STUB), %d notes (KINK)' % (path.split('/')[-1], len(chars), total, notes))
    if show:
        for ch, r in res.items(): print('  %s  ' % ch + '; '.join('%s at %s (%s)' % x for x in r))
    res = {ch: r for ch, r in res.items()}
    if marks: _draw(path, f, gs, cm, res, marks)
    return total

def _draw(path, f, gs, cm, res, out):
    from PIL import Image, ImageDraw
    chs = list(res) or ['H']; S = 0.25; cell = 300; cols = 8; rows = (len(chs) + cols - 1) // cols
    im = Image.new('RGB', (cols * cell, rows * cell), 'white'); d = ImageDraw.Draw(im)
    for k, ch in enumerate(chs):
        ox, oy = (k % cols) * cell + 40, (k // cols) * cell + 240
        for c in _contours(gs, cm[ord(ch)]): d.polygon([(ox + x * S, oy - y * S) for x, y in c], outline='black')
        for kind, (x, y), _ in res.get(ch, []):
            r = 9; d.ellipse([ox + x * S - r, oy - y * S - r, ox + x * S + r, oy - y * S + r], outline='red', width=3)
        d.text((ox - 30, oy - 230), ch, fill='blue')
    im.save(out)
