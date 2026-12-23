"""Font name checks (rule 5). The kit checks what it can see (its own fonts, a font library folder if given, the banned list); the web search
against existing fonts and trademarks is done by the person or assistant using the kit and recorded here. A name is only final when Chief chooses it."""
import os, re, glob, datetime
from . import common, policy as hardrules

def _norm(s): return re.sub(r'[^a-z0-9]', '', s.lower())

def known_names(library=None):
    names = set(common.library_dirs()) | ({d for d in os.listdir(common.RELEASED) if os.path.isdir(os.path.join(common.RELEASED, d))} if os.path.isdir(common.RELEASED) else set())
    if library and os.path.isdir(library):
        names |= {d for d in os.listdir(library) if os.path.isdir(os.path.join(library, d)) and d not in ('zips', 'licenses', 'docs', 'notes', '.git')}
        names |= {os.path.basename(p)[8:-4] for p in glob.glob(os.path.join(library, 'licenses', 'LICENSE-*.txt'))}
    return names

def local_check(name, library=None, own=None):
    out = []; n = _norm(name)
    for b in hardrules.BANNED_FONTS:
        if _norm(b) in n: out.append('holds a banned font name: ' + b)
    for k in known_names(library):
        kn = _norm(k)
        if own and kn == _norm(own): continue
        if kn == n: out.append('same as a font we already have: ' + k)
        elif len(n) > 4 and (abs(len(kn) - len(n)) <= 1) and sum(a != b for a, b in zip(kn, n)) + abs(len(kn) - len(n)) <= 1: out.append('one letter from a font we already have: ' + k)
    return out

def record(font, name, searched, result, library=None):
    c = common.config(font); probs = local_check(name, library, own=font)
    line = '- %s: "%s": kit check: %s; web search (fonts and trademarks): %s; result: %s; chosen by Chief: %s\n' % (
        datetime.date.today().isoformat(), name, '; '.join(probs) or 'clear', searched, result, 'yes' if c.get('chief_named') and c['family'] == name else 'not yet')
    # (2.4.2) written into the kit's one NAMECHECK.md, under the font's '## Name check: <Font>' section (made at the end if missing);
    # no per-folder files (Chief 2026-12-18: name-check writes the main NAMECHECK.md, "yes that is how i want it")
    p = common.NAMECHECK; s = open(p, encoding='utf8').read() if os.path.exists(p) else 'All font namechecks belong in this document; do not create individual namecheck files in font folders.\n'
    keys = [c.get('family', font), font]; at = None
    for k in keys:
        m = re.search(r'(?m)^## Name checks?:\s*' + re.escape(k) + r'\s*$', s)
        if m: at = m; break
    if at:
        nxt = re.search(r'(?m)^## ', s[at.end():]); end = at.end() + nxt.start() if nxt else len(s)
        body = s[at.end():end].rstrip('\n') + '\n' + line + ('\n' if nxt else '')
        s = s[:at.end()] + body + s[end:]
    else:
        s = s.rstrip('\n') + '\n\n## Name check: %s\n\nChecked before use (rule 5). A web search is not a legal clearance.\n\n' % keys[0] + line
    open(p, 'w', encoding='utf8').write(s)
    print(line.strip(), '->', os.path.relpath(p, common.ROOT)); return probs
