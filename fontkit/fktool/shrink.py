"""(2.9.0) The reduced copy of a specimen, for a font's zip (Chief 2026-12-19: "specimens get reduced losslessly for zip versions.
both versions get saved (latest only)"; "reduced versions: try again. go from full version. reduced now get 50% smaller image in
size, without the quality deduction").
Made from the full version: half its width and height, each new pixel the exact average of the 2 x 2 pixels it replaces (area
averaging: no ringing, no added blur, no jagged steps; for exactly half size it is the most faithful scale; a scale that is not a
whole fraction uses Lanczos), then stored without any further loss: an alpha channel that is fully opaque is dropped, gray images are
stored as gray, images that still have 256 colors or fewer get an exact palette, and the file is saved at the strongest zlib level.
Every stored file is decoded and checked against the resampled image pixel for pixel.
Saved next to the full version as <name>-min.png."""
import io, os
from PIL import Image, ImageChops


def _same(a, b):
    a, b = a.convert('RGBA'), b.convert('RGBA')
    return a.size == b.size and ImageChops.difference(a, b).getbbox() is None


def _store(im):
    """the smallest exact PNG of im"""
    rgba = im.convert('RGBA')
    im = rgba.convert('RGB') if rgba.getchannel('A').getextrema() == (255, 255) else rgba
    cands = [im]
    if im.mode == 'RGB':
        r, g, b = im.split()
        if ImageChops.difference(r, g).getbbox() is None and ImageChops.difference(g, b).getbbox() is None: cands.append(r)
        if im.getcolors(256) is not None:
            cands.append(im.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE))
    best = None
    for c in cands:
        if not _same(im, c): continue
        buf = io.BytesIO(); c.save(buf, 'PNG', optimize=True, compress_level=9)
        if best is None or buf.tell() < len(best): best = buf.getvalue()
    chk = Image.open(io.BytesIO(best)); chk.load(); assert _same(im, chk), 'reduced copy not stored exactly'
    return best


def reduce(src, dst=None, scale=0.5):
    dst = dst or os.path.splitext(src)[0] + '-min.png'
    full = Image.open(src); full.load()
    w, h = max(1, round(full.width * scale)), max(1, round(full.height * scale))
    src_im = full.convert('RGBA' if full.mode in ('RGBA', 'LA', 'P') else 'RGB')
    k = round(1 / scale)
    if abs(1 / scale - k) < 1e-9 and full.width % k == 0 and full.height % k == 0: half = src_im.reduce(k)
    else: half = src_im.resize((w, h), Image.Resampling.LANCZOS)
    data = _store(half); open(dst, 'wb').write(data)
    print('reduced copy -> %s (%dx%d, %dK; full %dx%d, %dK)' % (os.path.basename(dst), w, h, len(data) // 1024, full.width, full.height, os.path.getsize(src) // 1024))
    return dst
