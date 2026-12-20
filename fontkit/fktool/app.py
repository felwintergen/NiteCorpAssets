"""Builds NiteCorp-Fontkit.html (the editing app) from app/ and rules.lock."""
import os, json
from .common import ROOT, namecheck_sections
def build():
    src = os.path.join(ROOT, 'app')
    head = open(os.path.join(src, 'head.html'), encoding='utf8').read()
    js = '\n'.join(open(os.path.join(src, f), encoding='utf8').read() for f in ('core.js', 'ui.js', 'spec.js', 'shell.js'))   # (2.10.0) spec.js: Specimen workspace; shell.js: menus, toolbar, Home
    lock = json.load(open(os.path.join(ROOT, 'rules.lock')))
    cs = open(os.path.join(src, 'charsets.json'), encoding='utf8').read()
    named = sorted(c['family'] for c in (json.load(open(os.path.join(ROOT, 'fonts', d, 'font.json'))) for d in os.listdir(os.path.join(ROOT, 'fonts'))
                   if os.path.exists(os.path.join(ROOT, 'fonts', d, 'font.json'))) if c.get('chief_named'))
    from fontTools.ttLib import TTFont
    kit = {'fonts': {}, 'byName': {}}          # the kit's fonts: styles and licenses, keyed by the names in their files
    for d in sorted(os.listdir(os.path.join(ROOT, 'fonts'))):
        p = os.path.join(ROOT, 'fonts', d, 'font.json')
        if not os.path.exists(p): continue
        c = json.load(open(p, encoding='utf8')); fam = c.get('family', d); third = bool(c.get('third_party'))
        lic = c.get('license_name') or ('NiteLicense 1.3, NiteCorp, LLC' if c.get('license') == 'nitelicense-1.3' else 'CC BY 4.0, attribution NiteCorp, LLC' if c.get('license') == 'cc-by-4.0' else c.get('license', ''))
        short = 'CC0 1.0' if c.get('license') == 'cc0-1.0' else 'public domain' if c.get('license') == 'public-domain' else lic
        credit = ('%s font by %s (%s)' % (fam, c.get('author', ''), short)) if third else ('%s font by NiteCorp, LLC, licensed under NiteLicense 1.3 (https://github.com/felwintergen/NiteCorpAssets/blob/main/LICENSE.txt)' % fam)
        files = c.get('files') or [fam.replace(' ', '') + ('' if c.get('style', 'Regular') == 'Regular' else '-' + c['style']) + '.ttf']
        fst = {}
        for f in files:
            fp = os.path.join(ROOT, 'fonts', d, f)
            if not os.path.exists(fp): continue
            n = {r.nameID: str(r) for r in TTFont(fp)['name'].names if r.platformID == 3}
            for k in (n.get(4), n.get(1), n.get(16)):
                if k: kit['byName'].setdefault(k, d)
            if (c.get('file_styles') or {}).get(f): fst[n.get(4) or n.get(1)] = c['file_styles'][f]
        kit['fonts'][d] = {'folder': d, 'family': fam, 'styles': c.get('styles', []), 'file_styles': fst, 'ignore': c.get('ignore', []),
                           'license_name': lic, 'author': c.get('author', '') if third else '', 'third_party': third, 'credit': credit, 'version': c.get('version', '')}
    out = head + '<script>\nconst KIT_FONTS = ' + json.dumps(kit) + ';\nconst RULES_LOCK = ' + json.dumps(lock) + ';\nconst CHARSETS = ' + cs + ';\nconst NAMED_FONTS = ' + json.dumps(named) + ';  // fonts Chief has named (fonts/*/font.json chief_named)\nconst NAMECHECKS = ' + json.dumps(namecheck_sections(), ensure_ascii=False) + ';  // (2.4.2) the kit\'s NAMECHECK.md, by font\n' + js.replace('</script', '<\\/script') + '\n</script>\n</body>\n</html>\n'
    p = os.path.join(ROOT, 'NiteCorp-Fontkit.html'); open(p, 'w', encoding='utf8').write(out); print('app ->', os.path.relpath(p, ROOT), len(out) // 1024, 'KB')
