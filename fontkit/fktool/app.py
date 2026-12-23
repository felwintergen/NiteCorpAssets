"""Builds NiteCorp-Fontkit.html (the editing app) from app/."""
import os, json
from .common import ROOT, namecheck_sections
def build():
    src = os.path.join(ROOT, 'app')
    head = open(os.path.join(src, 'head.html'), encoding='utf8').read()
    js = '\n'.join(open(os.path.join(src, f), encoding='utf8').read() for f in ('core.js', 'ui.js', 'spec.js', 'shell.js'))   # (2.10.0) spec.js: Specimen workspace; shell.js: menus, toolbar, Home
    cs = open(os.path.join(src, 'charsets.json'), encoding='utf8').read()
    named = []; kit = {'fonts': {}, 'byName': {}}   # (2.13.0) the kit holds no fonts (Chief 2026-12-22: "no built-in fonts")
    out = head + '<script>\nconst KIT_FONTS = ' + json.dumps(kit) + ';\nconst CHARSETS = ' + cs + ';\nconst NAMED_FONTS = ' + json.dumps(named) + ';  // fonts Chief has named (fonts/*/font.json chief_named)\nconst NAMECHECKS = ' + json.dumps(namecheck_sections(), ensure_ascii=False) + ';  // (2.4.2) the kit\'s NAMECHECK.md, by font\n' + js.replace('</script', '<\\/script') + '\n</script>\n</body>\n</html>\n'
    p = os.path.join(ROOT, 'NiteCorp-Fontkit.html'); open(p, 'w', encoding='utf8').write(out); print('app ->', os.path.relpath(p, ROOT), len(out) // 1024, 'KB')
