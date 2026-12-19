"""Makes the ready-to-share zip of a finished font folder (rule 16). Refuses while any check fails."""
import os, glob, zipfile
from . import common, check

def pack(name, allow_working_name=False):
    c = common.config(name); ttfs = sorted(glob.glob(os.path.join(c['dir'], '*.ttf')))
    if not ttfs: raise SystemExit('nothing built yet: `fontkit.py build %s`' % name)
    findings = check.check_folder(c)
    for t in ttfs: findings += check.check_ttf(t, c, [o for o in ttfs if o != t])
    fails = check.report(findings)
    if fails: raise SystemExit('not packed: fix the fails first')
    if not c.get('chief_named') and not allow_working_name: raise SystemExit('not packed: Chief has not chosen this font\'s name (rule 5). Set "chief_named": true in font.json once he has.')
    out = os.path.join(c['dir'], c['family'].replace(' ', '') + '-font.zip')
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        base = c['family'].replace(' ', '')             # (2.9.0) only the latest specimen, as its reduced copy (Chief 2026-12-19)
        spec = [q for q in (os.path.join(c['dir'], base + '-family-specimen-min.png'), os.path.join(c['dir'], base + '-family-specimen.png')) if os.path.exists(q)][:1] \
            or sorted(glob.glob(os.path.join(c['dir'], '*-specimen.png')), key=os.path.getmtime)[-1:]
        for p in ttfs + spec + [os.path.join(c['dir'], f) for f in ('README.txt', 'LICENSE.txt', 'font.json', 'glyphs.py', 'NAMECHECK.md')]:
            if os.path.exists(p): z.write(p, os.path.basename(p))
    print('packed ->', os.path.relpath(out, common.ROOT))
