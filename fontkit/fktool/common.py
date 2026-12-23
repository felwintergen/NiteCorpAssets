import os, re, json, importlib.util
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# (2.13.0) The kit holds no fonts (Chief 2026-12-22: "fontkit: i change my mind, no built-in fonts"). Its commands work on a font folder
# given by path (one with font.json), or by name in a font library: a folder of font folders, such as the fonts repo, named by the
# FONTKIT_FONTS environment variable. NiteCorpAssets' top-level fonts folder holds the released fonts (no font.json).
FONTS = os.environ.get('FONTKIT_FONTS', '')
RELEASED = os.path.join(os.path.dirname(ROOT), 'fonts')   # NiteCorpAssets' fonts folder (the label font NiteType comes from there)
def library(): return FONTS if FONTS and os.path.isdir(FONTS) else None
def library_dirs():
    L = library(); return sorted(d for d in os.listdir(L) if os.path.exists(os.path.join(L, d, 'font.json'))) if L else []
NAMECHECK = os.path.join(ROOT, 'NAMECHECK.md')   # (2.4.1) the kit's one name-check file, a '## Name check: <Font>' section per font (Chief 2026-12-18: "allow kit to read main namecheck file")


def namecheck_sections():
    """(2.4.2) The kit's NAMECHECK.md as {font name: [its '- ' lines]}, for the app (Chief 2026-12-18)."""
    out = {}
    if not os.path.exists(NAMECHECK): return out
    for sec in re.split(r'(?m)^## ', open(NAMECHECK, encoding='utf8').read())[1:]:
        head, _, body = sec.partition('\n')
        m = re.match(r'\s*Name checks?:\s*(.+?)\s*$', head)
        if m: out.setdefault(m.group(1), []).extend(l.strip()[2:] for l in body.split('\n') if l.strip().startswith('- '))
    return out


def namecheck_recorded(cfg):
    """True when the font's name check is recorded: a '## Name check: <family or folder>' section with at least one line in the
    kit's NAMECHECK.md, or (older layout) a NAMECHECK.md in the font's own folder."""
    if os.path.exists(os.path.join(cfg['dir'], 'NAMECHECK.md')): return True
    if not os.path.exists(NAMECHECK): return False
    names = {cfg.get('family', ''), os.path.basename(cfg['dir'])}
    for sec in re.split(r'(?m)^## ', open(NAMECHECK, encoding='utf8').read())[1:]:
        head, _, body = sec.partition('\n')
        m = re.match(r'\s*Name checks?:\s*(.+?)\s*$', head)
        if m and m.group(1) in names and re.search(r'(?m)^\s*- ', body): return True
    return False
DEFAULTS = {'version': '1.000', 'style': 'Regular', 'upm': 1000, 'cap': 700, 'xheight': 500, 'ascent': 900, 'descent': -260,
            'side_bearing': 42, 'space': 250, 'weight_class': 400, 'license': 'cc-by-4.0', 'lsb_extra': {}, 'rsb_extra': {},
            'spacing_exceptions_reason': '', 'description': '', 'base': 'Drawn from scratch by NiteCorp, no outside font data',
            'chief_named': False, 'overshoot': 10}

def font_dir(name):
    if os.path.isdir(name) and os.path.exists(os.path.join(name, 'font.json')): return os.path.abspath(name)
    L = library()
    if L and os.path.isdir(os.path.join(L, name)): return os.path.join(L, name)
    raise SystemExit('no font folder %r: give the path of a font folder (one with font.json), or set FONTKIT_FONTS to a folder of them, '
                     'such as the fonts repo (the kit holds no fonts)' % name)

def config(name):
    d = font_dir(name); c = dict(DEFAULTS); c.update(json.load(open(os.path.join(d, 'font.json'), encoding='utf8')))
    c.setdefault('family', os.path.basename(d)); c['dir'] = d
    return c

def ttf_path(c):
    if c.get('files'): return os.path.join(c['dir'], c['files'][0])          # a font brought into the kit already built (one or more files)
    return os.path.join(c['dir'], c['family'].replace(' ', '') + ('' if c['style'] == 'Regular' else '-' + c['style']) + '.ttf')
def ttf_paths(c): return [os.path.join(c['dir'], f) for f in c['files']] if c.get('files') else [ttf_path(c)]

def load_glyphs(c):
    spec = importlib.util.spec_from_file_location('glyphs_' + c['family'].replace(' ', ''), os.path.join(c['dir'], 'glyphs.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
