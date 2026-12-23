"""Makes the ready-to-share zip of a finished font folder (rule 16). Refuses while any check fails."""
import os, glob, zipfile
from . import common, check

def reduced_specimen(c):
    """(2.12.3) The zip carries only the reduced specimen, never a full-size one (Chief 2026-12-22: "make sure font zips hold only
    the reduced previews, not the full size ones"): <Family>-family-specimen-min.png, made from the full family specimen when it is
    missing (shrink.reduce, as `family` makes it). With no family specimen at all, nothing is packed."""
    base = c['family'].replace(' ', ''); mn = os.path.join(c['dir'], base + '-family-specimen-min.png')
    full = os.path.join(c['dir'], base + '-family-specimen.png')
    if os.path.exists(full) and (not os.path.exists(mn) or os.path.getmtime(mn) < os.path.getmtime(full)):
        from . import shrink; shrink.reduce(full, mn)
    if not os.path.exists(mn): raise SystemExit('not packed: no family specimen to reduce: `fontkit.py family %s` first' % c['family'])
    return mn

def pack(name, allow_working_name=False):
    c = common.config(name); ttfs = sorted(glob.glob(os.path.join(c['dir'], '*.ttf')))
    if not ttfs: raise SystemExit('nothing built yet: `fontkit.py build %s`' % name)
    findings = check.check_folder(c)
    for t in ttfs: findings += check.check_ttf(t, c, [o for o in ttfs if o != t])
    fails = check.report(findings)
    if fails: raise SystemExit('not packed: fix the fails first')
    if not c.get('chief_named') and not allow_working_name: raise SystemExit('not packed: Chief has not chosen this font\'s name (rule 5). Set "chief_named": true in font.json once he has.')
    # (2.12.2) the zip goes in NiteCorpAssets' top-level fonts folder, fonts/<folder>/, not the kit (Chief 2026-12-22: "font zips go in a toplevel fonts folder")
    dest = os.path.join(os.path.dirname(common.ROOT), 'fonts', os.path.basename(c['dir'])); os.makedirs(dest, exist_ok=True)
    out = os.path.join(dest, c['family'].replace(' ', '') + '-font.zip')
    spec = [reduced_specimen(c)]                        # before the zip is opened, so a refusal leaves any old zip as it was
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for p in ttfs + spec + [os.path.join(c['dir'], f) for f in ('README.txt', 'LICENSE.txt', 'font.json', 'glyphs.py', 'NAMECHECK.md')]:
            if os.path.exists(p): z.write(p, os.path.basename(p))
    print('packed ->', os.path.relpath(out, common.ROOT))
