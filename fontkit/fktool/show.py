"""Info, proofs and the 4:3 specimen sheet, always drawn from the built .ttf (rule 17)."""
import os
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

def info(path):
    f = TTFont(path); o = f['OS/2']; h = f['hhea']; nm = {n.nameID: str(n) for n in f['name'].names if n.platformID == 3}
    print(os.path.basename(path)); print('  family:', nm.get(16) or nm.get(1), '| style:', nm.get(17) or nm.get(2), '|', nm.get(5))
    print('  copyright:', nm.get(0)); print('  license:', nm.get(13)); print('  license link:', nm.get(14))
    print('  UPM %d, cap height %s, x-height %s, ascent %d, descent %d, weight %d' % (f['head'].unitsPerEm, getattr(o, 'sCapHeight', '-'), getattr(o, 'sxHeight', '-'), h.ascent, h.descent, o.usWeightClass))
    print('  embedding:', 'allowed (fsType 0)' if o.fsType == 0 else 'RESTRICTED (fsType %d)' % o.fsType)
    cm = f.getBestCmap(); print('  %d glyphs, %d characters:' % (len(f.getGlyphOrder()), len(cm))); print('  ' + ''.join(chr(c) for c in sorted(cm) if c > 32))

def proof(path, out, lines=None, size=200):
    lines = lines or ['ABCDEFGHIJKLM', 'NOPQRSTUVWXYZ', 'abcdefghijklm', 'nopqrstuvwxyz', '0123456789', '.,:;!?\'"()[]-_/\\&@$%#']
    f = ImageFont.truetype(path, size); cm = TTFont(path).getBestCmap(); lines = [''.join(ch for ch in l if ord(ch) in cm or ch == ' ') for l in lines]
    W = int(max(f.getlength(l) for l in lines)) + 80; H = int(len(lines) * size * 1.28) + 60
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines): d.text((40, 30 + i * size * 1.28), l, font=f, fill='black')
    im.save(out); print('proof ->', out)

MADE_WITH = 'Made with NiteCorp fontkit.'


def specimen(path, out, title, label, lic_line='Licensed NiteLicense 1.3  \u2022  NiteCorp, LLC', maker='PRODUCT OF NITECORP, LLC'):
    W, H = 2400, 1800; NAVY, GOLD, PALE = (11, 22, 40), (212, 175, 55), (226, 214, 180)
    im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im); cm = TTFont(path).getBestCmap()
    def line(txt, y, sz, fill, track=0):
        txt = ''.join(ch for ch in txt if ord(ch) in cm or ch == ' '); f = ImageFont.truetype(path, sz)
        while sum(f.getlength(ch) for ch in txt) + track * (len(txt) - 1) > W - 200 and sz > 20: sz -= 4; f = ImageFont.truetype(path, sz)
        x = W / 2 - (sum(f.getlength(ch) for ch in txt) + track * (len(txt) - 1)) / 2
        for ch in txt: d.text((x, y), ch, font=f, fill=fill); x += f.getlength(ch) + track
    d.rectangle((40, 40, W - 40, H - 40), outline=GOLD, width=4); d.rectangle((56, 56, W - 56, H - 56), outline=GOLD, width=1)
    line(title, 120, 230, GOLD, 14); d.line((300, 440, W - 300, 440), fill=GOLD, width=3)
    line(label, 475, 62, PALE, 10)
    line('ABCDEFGHIJKLM', 610, 150, PALE, 4); line('NOPQRSTUVWXYZ', 790, 150, PALE, 4)
    line('abcdefghijklmnopqrstuvwxyz', 980, 112, PALE, 2); line('0123456789  &  @  $  %  #', 1135, 124, PALE, 2)
    line('. , : ; ! ?  ‘ ’ “ ”  ( ) [ ]  - – —  / \\  + = * © ® ™', 1300, 84, PALE, 0)
    d.line((300, 1575, W - 300, 1575), fill=GOLD, width=3)
    line(maker, 1598, 56, GOLD, 10); line(lic_line, 1666, 40, PALE, 2)          # (2.10.3) moved up so the made-with line under them never overlaps (Chief 2026-12-20: "fix specimen")
    nt = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'fonts', 'NiteType', 'NiteType-Regular.ttf')   # (2.13.0) NiteCorpAssets' fonts folder
    sf = ImageFont.truetype(nt if os.path.exists(nt) else path, 22)        # (2.9.1) Chief 2026-12-19: "fontkit will put a small
    d.text((W / 2, H - 70), MADE_WITH, font=sf, fill=(140, 146, 160), anchor='mm')   # "Made with NiteCorp fontkit." text at bottom"
    im.save(out); print('specimen ->', out)
