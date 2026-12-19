"""(2.9.0) The reduced copy of a specimen, for a font's zip (Chief 2026-12-19: "specimens get reduced losslessly for zip versions.
both versions get saved (latest only)"; "reduced versions: try again. go from full version. reduced now get 50% smaller image in
size, without the quality deduction").
Made from the full version and only resized: half its width and height, each new pixel the exact average of the 2 x 2 pixels
it replaces (area averaging; a scale that is not a whole fraction uses Lanczos), saved as an ordinary PNG. Nothing else is done
to it: no colour reduction, no recompression tricks (Chief 2026-12-19: "reduced specimens only get resized 50% smaller").
Saved next to the full version as <name>-min.png."""
import os
from PIL import Image


def reduce(src, dst=None, scale=0.5):
    dst = dst or os.path.splitext(src)[0] + '-min.png'
    full = Image.open(src); full.load()
    w, h = max(1, round(full.width * scale)), max(1, round(full.height * scale))
    src_im = full.convert('RGBA' if full.mode in ('RGBA', 'LA', 'P') else 'RGB')
    k = round(1 / scale)
    if abs(1 / scale - k) < 1e-9 and full.width % k == 0 and full.height % k == 0: half = src_im.reduce(k)
    else: half = src_im.resize((w, h), Image.Resampling.LANCZOS)
    half.save(dst, 'PNG')
    print('reduced copy -> %s (%dx%d, %dK; full %dx%d, %dK)' % (os.path.basename(dst), w, h, os.path.getsize(dst) // 1024, full.width, full.height, os.path.getsize(src) // 1024))
    return dst
