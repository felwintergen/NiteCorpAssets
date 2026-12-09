"""Glyph drawings for a new font. Each glyph is a function returning a G: filled (add / rect) and cut polygons in font units, y up.
The kit fills them, traces the result and writes the outlines, so overlapping pieces are fine. See fktool/draw.py for the parts
(wedge serifs, superellipse arcs, ribbons along a curve) and fonts/Valorious/glyphs.py for a full font."""
from fktool.draw import *

CAP, XH = 700, 500
STEM, BAR = 110, 56

def cI(): return G().rect(0, 0, STEM, CAP)
def cH(): return G().rect(0, 0, STEM, CAP).rect(480, 0, 480 + STEM, CAP).rect(STEM - 2, 322, 482, 322 + BAR)
def cO():
    g = G(); g.add(sell(340, CAP / 2, 340, CAP / 2 + 10, 0, 360)); g.cut(sell(340, CAP / 2, 340 - STEM, CAP / 2 + 10 - BAR, 0, 360)); return g

GLYPHS = {'I': cI, 'H': cH, 'O': cO}
