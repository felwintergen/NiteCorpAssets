#!/usr/bin/env python3
"""nc-fontkit: NiteCorp's kit to create, edit and work with fonts. `python3 fontkit.py help`"""
import sys, os, re, glob, json, shutil, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fktool import common, policy

HELP = """nc-fontkit %s   (product of NiteCorp, LLC)

  list                               the fonts in the font library (FONTKIT_FONTS), with versions; the kit holds none
  new <Name>                         start a new font folder from the template (working name until Chief names it)
  build <font> [--only ABC]          draw and build the .ttf (--only redraws just those characters)
  check <font | file.ttf>            run the rule checks
  std-check <font | file.ttf>        the standard checker (warnings only): USA keyboard characters, weight vs style,
                                     missing settings, metric flags; custom styles and the base style (Regular or first style) skip the weight check
  proof <font | file.ttf> [text ..]  a plain proof picture of the built font
  specimen <font> [--title TEXT]     the 4:3 specimen sheet
  dismiss <font> "<flag>" --reason "why"
                                     dismiss a flag the checks keep raising: "spacing ij" for a spacing pair, or any text of a
                                     check finding ("rule 13 ...", "tilted lines"); it is listed as dismissed, not counted. Kept in
                                     the font's font.json "dismissed" with the reason and date. `undismiss <font> "<flag>"` brings it back
  family <font | file.ttf ..> [--out DIR] [--maker TEXT] [--license TEXT] [--bg B] [--pattern P] [--border R] [--accent A] [--label L] [--hide E,..] [--show E,..] [--color E=#hex,..] [--size E=1.2,..] [--save-design]
                                     the family specimen to share: <Family>-family-specimen.pdf (every style on page 1, then each
                                     style's pages: every glyph, sizes) and a 2400 x 2400 .png (every style and every glyph of the main style); all drawn from the .ttf.
                                     (2.9.0) also writes the reduced copy for the zip, <Family>-family-specimen-min.png (half size, from the full one)
  designs                            the specimen designs: backgrounds, textures, patterns, borders, accents
  info <file.ttf>                    names, license, sizes, embedding, characters
  name-check <font> <Name> --searched "what was searched" --result "what turned up"
                                     check a name against our fonts and the banned list, and record the web search
  license-ok "<license name>"        may something under this license be in the kit or edited by it?
  edit rename <file.ttf> <Family> [--out F]       edits write a new file, never over the one given
  edit version <file.ttf> <x.yyy> [--out F]
  edit respace <file.ttf> <gap> [--out F]         the same gap between every pair of letters
  edit center-hyphen <file.ttf> [--out F]         dashes to the middle of the capitals
  edit nitelicense <file.ttf> [--version V] [--out F]  NiteLicense 1.3 names, embedding allowed (our own fonts only; 2.8.0)
  edit cc-by <file.ttf> [--out F]                 CC BY 4.0 names (only for a third-party CC BY font's own record; ours are NiteLicense)
  edit notdef <file.ttf> [--out F]                the NiteCorp .notdef: a box with the font's own "?" inside
  edit line-up <file.ttf> <glyphs> [--bottom L] [--top L] [--out F]
                                     line up the glyphs you choose: bottom and top exactly on their lines
                                     (L: base, xh, cap, asc, desc; default: each glyph's own lines); widths stay
  edit auto-kern <file.ttf> <glyphs> [--strength 100] [--out F]
                                     kern every pair among the glyphs you choose so each looks as far apart as H H (n n with
                                     a lowercase letter), the spacing check's own measure, never closer than its touch limit
  edit transform <file.ttf> <glyphs> [--dx N] [--dy N] [--rotate DEG] [--scale %%] [--loose] [--out F]
                                     move, rotate and scale the glyphs you choose (about each one's middle);
                                     the standard gap is kept after rotate/scale unless --loose
  edit set-kern <file.ttf> <glyphs> <value> [--out F]
                                     one kerning value for every pair among them (two letters, e.g. AV: just that pair; 0 removes)
  edit add-set <file.ttf> <sets> [--out F]
                                     add empty glyphs for the characters of the sets the font lacks (e.g. greek+cyrillic, keyboards, emoji, all)
  sets [file.ttf]                    list the character sets (every standard world keyboard and every emoji), with the font's coverage
                                     <glyphs> may be ALL for every glyph in the font, or set:NAME (e.g. set:latin+greek, set:emoji)
                                     kerning is written as a kern table and a GPOS 'kern' feature
                                     edits refuse any font not under NiteLicense (ours), CC BY, CC0 or public domain (rule 1);
                                     --source-license "CC0 1.0" when the font file itself carries no license text
  spacing <font | file.ttf> [--words "text"] [--show N]
                                     spacing audit, kerning included: pairs whose ink comes closer than 34 (touching serifs,
                                     as u-m in "jumps") or that look 15+ tighter / looser than H H or n n; --words checks the
                                     letter pairs inside the words given; exit 1 when any pair fails
  joins <font | file.ttf> [--chars TEXT] [--marks out.png]
                                     strokes not meeting cleanly: STEP (a ledge where a bowl or arch meets a stem), SPUR (a sliver
                                     or point), STUB (a slanted stroke poking out past a serif's end); KINK notes are shown to look at (most are designed joins); exit 1 on any fault
  pack <font>                        the ready-to-share zip (only when every check passes and Chief has named the font)

  The editing app is NiteCorp-Fontkit.html: open it in a browser.
"""

def resolve(arg):
    if arg.lower().endswith('.ttf'): need(arg); return arg, None
    c = common.config(arg); p = common.ttf_path(c)
    if not os.path.isfile(p): raise SystemExit('nothing built yet: `fontkit.py build %s`' % arg)
    return p, c

def need(path):
    if not os.path.isfile(path): raise SystemExit('no such file: %s' % path)

# how many words each command needs, for a plain message instead of a crash
NEEDS = {'designs': 0, 'check': 1, 'std-check': 1, 'proof': 1, 'specimen': 1, 'family': 1, 'dismiss': 2, 'undismiss': 2, 'info': 1, 'new': 1, 'build': 1, 'pack': 1, 'license-ok': 1, 'edit': 2}
EDIT_NEEDS = {'rename': 1, 'version': 1, 'respace': 1, 'line-up': 1, 'auto-kern': 1, 'transform': 1, 'set-kern': 2, 'add-set': 1}

def main(a):
    if a and len(a) - 1 < NEEDS.get(a[0], 0): raise SystemExit('%s: missing what to work on (see `fontkit.py help`)' % a[0])
    if a and a[0] == 'edit' and len(a) < 3: raise SystemExit('edit %s: missing the .ttf to edit (see `fontkit.py help`)' % a[1])
    if a and a[0] == 'edit' and len([w for w in a[3:] if not w.startswith('--')]) < EDIT_NEEDS.get(a[1], 0): raise SystemExit('edit %s: missing a value (see `fontkit.py help`)' % a[1])
    for flag in ('--out', '--reason', '--title', '--only', '--bottom', '--top', '--strength', '--dx', '--dy', '--rotate', '--scale', '--source-license'):
        if a and flag in a and a.index(flag) == len(a) - 1: raise SystemExit('%s needs a value after it' % flag)
    if a and a[0] == 'edit' and len(a) > 2 and a[1] != 'add-set': need(a[2])
    if a and a[0] == 'edit' and a[1] == 'add-set' and len(a) > 2: need(a[2])
    ver = open(os.path.join(common.ROOT, 'VERSION')).read().strip()
    if not a or a[0] in ('help', '-h', '--help'): print(HELP % ver); return
    cmd, a = a[0], a[1:]
    if cmd == 'app': import fktool.app as ap; ap.build()
    elif cmd == 'joins':
        import fktool.joins as jn; path, _ = resolve(a[0])
        n = jn.audit(path, a[a.index('--chars') + 1] if '--chars' in a else None, True, a[a.index('--marks') + 1] if '--marks' in a else None)
        sys.exit(1 if n else 0)
    elif cmd == 'spacing':
        import fktool.spacing as sp; path, c = resolve(a[0]); show = int(a[a.index('--show') + 1]) if '--show' in a else 30
        dz = {d['flag'] for d in (c or {}).get('dismissed', [])}
        n = sp.words(path, a[a.index('--words') + 1]) if '--words' in a else sp.audit(path, show=show, dismissed=dz)
        sys.exit(1 if n else 0)
    elif cmd in ('dismiss', 'undismiss'):                   # (2.7.0) Chief 2026-12-18: "fontkit: allow flags to be dismissed"
        import json, datetime
        c = common.config(a[0]); flag = a[1]; p = os.path.join(c['dir'], 'font.json'); j = json.load(open(p))
        if not c.get('dir') or a[0].endswith('.ttf'): raise SystemExit('dismiss works on a font folder (its font.json keeps the list), not a .ttf')
        lst = [d for d in j.get('dismissed', []) if d['flag'] != flag]
        if cmd == 'dismiss':
            why = a[a.index('--reason') + 1] if '--reason' in a else ''
            if not why: raise SystemExit('dismiss needs --reason "why" (who said so and why the flag is wrong or accepted)')
            lst.append({'flag': flag, 'reason': why, 'date': datetime.date.today().isoformat()})
        j['dismissed'] = lst
        if not lst: j.pop('dismissed')
        open(p, 'w').write(json.dumps(j, indent=2) + '\n')
        print(('dismissed' if cmd == 'dismiss' else 'restored'), repr(flag), 'for', c['family'], '(font.json "dismissed": %d)' % len(lst))
    elif cmd == 'list':
        if not common.library(): print('the kit holds no fonts; set FONTKIT_FONTS to a folder of font folders (such as the fonts repo) to list them'); sys.exit(0)
        for d in common.library_dirs():
            c = common.config(d); print('%-24s %-8s %-12s %-26s %s' % (c['family'], c['version'], c['license'], ', '.join(c.get('styles', [])) or '-',
                ('by ' + c['author']) if c.get('third_party') else ('named by Chief' if c.get('chief_named') else 'WORKING NAME')))
    elif cmd == 'new':
        from fktool import names
        name = a[0]; d = os.path.join(common.library() or os.getcwd(), name)   # (2.13.0) in the font library, else here; never in the kit
        if os.path.exists(d): raise SystemExit('%s already exists' % d)
        probs = names.local_check(name)
        if probs: raise SystemExit('name not usable: ' + '; '.join(probs))
        shutil.copytree(os.path.join(common.ROOT, 'templates', 'new-font'), d)
        p = os.path.join(d, 'font.json'); c = json.load(open(p)); c['family'] = name; json.dump(c, open(p, 'w'), indent=2)
        print('made %s (working name). Next: web-search the name, then `fontkit.py name-check %s %s --searched ... --result ...`' % (d, name, name))
    elif cmd == 'build':
        from fktool import build
        only = a[a.index('--only') + 1] if '--only' in a else None; build.build(a[0], only)
    elif cmd == 'check':
        from fktool import check
        path, c = resolve(a[0]); f = []
        if c:
            f += check.check_folder(c); alls = common.ttf_paths(c) if c.get('files') else [path]
            for p in alls:                          # every file of a font that came into the kit with several
                if len(alls) > 1: print('%s:' % os.path.basename(p))
                g = check.check_ttf(p, c, [o for o in glob.glob(os.path.join(c['dir'], '*.ttf')) if os.path.abspath(o) != os.path.abspath(p)])
                if len(alls) > 1: check.report(g)
                f += g
            if len(alls) > 1: print('all files:')
        else: f += check.check_ttf(path)
        sys.exit(1 if check.report(check.dismiss(f, c)) else 0)
    elif cmd == 'std-check':
        from fktool import stdcheck
        path, c = resolve(a[0]); stdcheck.report(stdcheck.check(path, c))
    elif cmd == 'proof':
        from fktool import show
        path, c = resolve(a[0]); out = os.path.join(c['dir'], 'build', 'proof.png') if c else os.path.splitext(path)[0] + '-proof.png'
        need(path); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); show.proof(path, out, a[1:] or None)
    elif cmd == 'specimen':
        from fktool import show
        path, c = resolve(a[0]); need(path)
        if c is None:                       # a bare .ttf: names come from the file, the sheet goes next to it
            from fontTools.ttLib import TTFont
            n = {r.nameID: str(r) for r in TTFont(path)['name'].names if r.platformID == 3}
            c = {'family': n.get(16) or n.get(1) or os.path.splitext(os.path.basename(path))[0], 'version': (n.get(5) or '').replace('Version ', ''),
                 'chief_named': True, 'dir': os.path.dirname(os.path.abspath(path))}
        title = a[a.index('--title') + 1] if '--title' in a else c['family'].upper()
        label = c['family'].upper() + ('' if c.get('chief_named') else ' (WORKING NAME)') + '  ' + c['version']
        lic, maker = policy.NITE_LINE, 'PRODUCT OF NITECORP, LLC'
        if c.get('third_party'): lic, maker = c.get('license_name', c['license']), 'FONT BY ' + c.get('author', '').upper()   # someone else's font: their name and license
        show.specimen(path, os.path.join(c['dir'], re.sub(r'[^A-Za-z0-9_.-]', '', c['family']) + '-specimen.png'), title, label, lic, maker)
    elif cmd == 'family':
        from fktool import family
        opt = lambda k: a[a.index(k) + 1] if k in a else None
        files = [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or a[i - 1] not in ('--out', '--maker', '--license', '--bg', '--pattern', '--border', '--accent', '--label', '--hide', '--show', '--color', '--size'))]
        cfg = None
        lic, maker = policy.NITE_LINE, 'PRODUCT OF NITECORP, LLC'
        if files[0].lower().endswith('.ttf'):                 # bare files: names and license come from the first file
            for f in files: need(f)
            from fontTools.ttLib import TTFont
            n = {r.nameID: str(r) for r in TTFont(files[0])['name'].names if r.platformID == 3}
            meta = {'family': n.get(16) or n.get(1), 'version': (n.get(5) or '').replace('Version ', '').split(';')[0].strip(), 'description': ''}
            cp, lt = n.get(0) or '', (n.get(13) or '') + ' ' + (n.get(14) or '')
            if 'Open Font License' in lt or 'OFL' in lt:
                lic = 'SIL Open Font License 1.1  \u2022  ' + cp.split('.')[0].replace('Copyright (c)', '\u00a9').strip()
                maker = 'MODIFIED BY NITECORP, LLC' if 'NiteCorp' in cp and not cp.startswith('Copyright (c) 2026 NiteCorp') else maker
            out = os.path.dirname(os.path.abspath(files[0]))
        else:
            c = common.config(files[0]); cfg = c; fl = c.get('files') or sorted(os.path.basename(p) for p in glob.glob(os.path.join(c['dir'], '*.ttf')))
            files = [os.path.join(c['dir'], f) for f in fl]
            for f in files: need(f)
            meta = {'family': c['family'], 'version': str(c.get('version', '')), 'description': c.get('description', '')}
            if c.get('third_party'): lic, maker = c.get('license_name', c['license']), 'FONT BY ' + c.get('author', '').upper()
            out = c['dir']
        meta['maker'], meta['license'] = (opt('--maker') or maker).upper(), opt('--license') or lic
        dsg = dict((cfg or {}).get('specimen') or {})        # (2.9.0) the font's saved design, then any asked for now
        for k in ('bg', 'pattern', 'border', 'accent', 'label'):
            if opt('--' + k): dsg[k] = opt('--' + k)
        els = {k: dict(v) for k, v in (dsg.get('elements') or {}).items()}   # (2.10.0) elements: --hide a,b --show a,b --color name=#hex --size name=1.2
        def hexrgb(h):
            h = h.lstrip('#'); return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
        for flag in ('--hide', '--show', '--color', '--size'):
            for j, x in enumerate(a):
                if x != flag or j + 1 >= len(a): continue
                for item in a[j + 1].split(','):
                    item = item.strip()
                    if not item: continue
                    if flag in ('--hide', '--show'): els.setdefault(item, {})['show'] = flag == '--show'
                    else:
                        name, val = item.split('=', 1); els.setdefault(name.strip(), {})['color' if flag == '--color' else 'scale'] = hexrgb(val) if flag == '--color' else float(val)
        if els: dsg['elements'] = els
        meta['design'] = dsg
        if '--save-design' in a and cfg:                     # keep this design in font.json for every rebuild
            p = os.path.join(cfg['dir'], 'font.json'); j = json.load(open(p)); j['specimen'] = dsg; json.dump(j, open(p, 'w'), indent=2)
            print('design saved in font.json "specimen":', dsg)
        out = opt('--out') or out; os.makedirs(out, exist_ok=True); family.make(files, out, meta)
    elif cmd == 'designs':
        from fktool import design
        print('specimen designs (2.10.0): `family <font> --bg B --pattern P --border R --accent A [--hide a,b] [--color name=#hex] [--size name=1.2] [--save-design]`')
        print('  bg      ', ', '.join(design.BGS)); print('  pattern ', ', '.join(design.PATTERNS))
        print('  border  ', ', '.join(design.BORDERS)); print('  accent  ', ', '.join(design.ACCENTS))
        from fktool.family import ELEMENTS
        print('  elements', ', '.join(ELEMENTS))
        print('          --hide a,b / --show a,b   --color name=#rrggbb,...   --size name=1.2,... (header, title, labels, samples, glyphs,')
        print('          confusables, footer, accent (the stamp) and pattern resize; background, border and rule recolor; panel turns on/off)')
        print('  label   the font of the small labels: nitetype (default), own (the family\'s own font), a font in NiteCorpAssets\' fonts folder, or a .ttf file')
        print('  each family keeps its own colours; only the parts named change. --save-design keeps them in font.json "specimen".')
        print('  every family specimen is written in full (2400 x 2400 .png, .pdf) and as a reduced copy for the zip (-min.png, half size).')
    elif cmd == 'info':
        from fktool import show
        p = resolve(a[0])[0]; need(p); show.info(p)
    elif cmd == 'name-check':
        from fktool import names
        p = argparse.ArgumentParser(); p.add_argument('font'); p.add_argument('name'); p.add_argument('--searched', required=True)
        p.add_argument('--result', required=True); p.add_argument('--font-library'); n = p.parse_args(a)
        names.record(n.font, n.name, n.searched, n.result, n.font_library)
    elif cmd == 'license-ok':
        s = a[0].lower()
        bad = [b for b in policy.BANNED_LICENSES if b.lower() in s]
        ok = [l for l in policy.ALLOWED_LICENSES if l.lower() in s] or (['CC0 1.0'] if 'cc0' in s else []) or (['CC BY 4.0'] if s.strip() in ('cc by', 'cc-by') else [])
        if bad: print('NOT allowed in the kit (rule 29): matches', ', '.join(bad))
        elif ok: print('allowed in the kit (rule 1):', ', '.join(ok), '- still confirm embedding (rule 2) and keep any credit')
        else: print("not on the kit's list (rule 1: %s): keep it out and ask Chief" % ', '.join(policy.ALLOWED_LICENSES))
    elif cmd == 'edit':
        from fktool import edit
        op, path, rest = a[0], a[1], a[2:]; out = rest[rest.index('--out') + 1] if '--out' in rest else None
        sl = rest[rest.index('--source-license') + 1] if '--source-license' in rest else None
        if op == 'rename': edit.rename(path, rest[0], out, sl)
        elif op == 'version': edit.set_version(path, rest[0], out, sl)
        elif op == 'respace': edit.respace(path, int(rest[0]), out, sl)
        elif op == 'center-hyphen': edit.center_hyphen(path, out, sl)
        elif op == 'nitelicense': edit.set_nitelicense(path, out, sl, rest[rest.index('--version') + 1] if '--version' in rest else None)
        elif op == 'cc-by': edit.set_cc_by(path, out, sl)
        elif op == 'notdef': edit.notdef(path, out, sl)
        elif op == 'line-up':
            lo = rest[rest.index('--bottom') + 1] if '--bottom' in rest else None; hi = rest[rest.index('--top') + 1] if '--top' in rest else None
            edit.line_up(path, rest[0], lo, hi, out, sl)
        elif op == 'auto-kern':
            st = float(rest[rest.index('--strength') + 1]) / 100 if '--strength' in rest else 1.0; edit.auto_kern(path, rest[0], st, out, sl)
        elif op == 'transform':
            g = lambda k, d: float(rest[rest.index(k) + 1]) if k in rest else d
            edit.transform(path, rest[0], round(g('--dx', 0)), round(g('--dy', 0)), g('--rotate', 0.0), g('--scale', 100.0), '--loose' not in rest, out, sl)
        elif op == 'set-kern': edit.set_kern(path, rest[0], float(rest[1]), out, sl)
        elif op == 'add-set': edit.add_set(path, rest[0], out, sl)
        else: raise SystemExit('edit: rename, version, respace, center-hyphen, cc-by, notdef, line-up, auto-kern, transform set-kern or add-set')
    elif cmd == 'sets':
        data = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app', 'charsets.json'), encoding='utf8'))
        cm = None
        if a:
            from fontTools.ttLib import TTFont
            cm = TTFont(a[0]).getBestCmap()
        for st in data['sets']:
            n = sum(b - x + 1 for x, b in st['ranges'])
            have = sum(1 for x, b in st['ranges'] for c in range(x, b + 1) if c in cm) if cm is not None else None
            print('%-11s %5d%s  %s' % (st['id'], n, '' if have is None else '  have %d' % have, st['about']))
        print('also: keyboards (every set but emoji), all; Unicode', data['unicode'])
    elif cmd == 'pack':
        from fktool import pack
        pack.pack(a[0])
    else: raise SystemExit('unknown command "%s" (try `fontkit.py help`)' % cmd)

if __name__ == '__main__':
    try: main(sys.argv[1:])
    except EOFError: raise SystemExit('no password given (the rules open only with the password)')
    except KeyboardInterrupt: raise SystemExit('stopped')
    except ValueError as e: raise SystemExit('not a usable value: %s (see `fontkit.py help`)' % e)
