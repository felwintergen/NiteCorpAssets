"""Builds NiteCorp-Fontkit.html (the editing app) from app/ and rules.lock."""
import os, json
from .common import ROOT
def build():
    src = os.path.join(ROOT, 'app')
    head = open(os.path.join(src, 'head.html'), encoding='utf8').read()
    js = open(os.path.join(src, 'core.js'), encoding='utf8').read() + '\n' + open(os.path.join(src, 'ui.js'), encoding='utf8').read()
    lock = json.load(open(os.path.join(ROOT, 'rules.lock')))
    cs = open(os.path.join(src, 'charsets.json'), encoding='utf8').read()
    named = sorted(c['family'] for c in (json.load(open(os.path.join(ROOT, 'fonts', d, 'font.json'))) for d in os.listdir(os.path.join(ROOT, 'fonts'))
                   if os.path.exists(os.path.join(ROOT, 'fonts', d, 'font.json'))) if c.get('chief_named'))
    out = head + '<script>\nconst RULES_LOCK = ' + json.dumps(lock) + ';\nconst CHARSETS = ' + cs + ';\nconst NAMED_FONTS = ' + json.dumps(named) + ';  // fonts Chief has named (fonts/*/font.json chief_named)\n' + js.replace('</script', '<\\/script') + '\n</script>\n</body>\n</html>\n'
    p = os.path.join(ROOT, 'NiteCorp-Fontkit.html'); open(p, 'w', encoding='utf8').write(out); print('app ->', os.path.relpath(p, ROOT), len(out) // 1024, 'KB')
