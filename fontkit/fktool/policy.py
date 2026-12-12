"""What the kit's checks enforce. The rules themselves are locked in rules.lock (rule 31); this file only holds the lists the
checks need to run without the password."""
KIT_LICENSE = 'CC BY 4.0'
ALLOWED_LICENSES = ['CC0 1.0', 'Public domain', 'CC BY 4.0']
BANNED_LICENSES = ['SIL OFL', 'Open Font License', 'GUST', 'Freeware', 'CC BY-SA', 'CC BY-ND', 'CC BY-NC', 'GPL', 'LGPL',
                   'Apache', '1001Fonts Free For Commercial Use', 'FFC', 'All rights reserved', 'EULA']
BANNED_FONTS = ['DejaVu', 'Bitstream', 'Mangabey', 'Wkwk', 'National First Font', 'Essai', 'AIOzBrush', 'Freedom',
                'Novedosa Stick', 'Really Free', 'Comic Sans']
ATTRIBUTION = 'NiteCorp, LLC'
CC_BY_URL = 'https://creativecommons.org/licenses/by/4.0/'

# Font styles (Chief 2026-12-12): a font can be given any of these; its styles change what the checks hold it to.
STYLES = ['Serif', 'Sans', 'Slab', 'Display', 'Monospace', 'Script', 'Calligraphy', 'Handwriting', 'Graffiti', 'Brush', 'Painted',
          'Decorative', 'Grunge', 'Stencil', 'Pixel', 'Blocky']
IRREGULAR = ['Script', 'Calligraphy', 'Handwriting', 'Graffiti', 'Brush', 'Painted', 'Decorative', 'Grunge']   # skip line-up and even spacing
OVERSHOOT_OK = ['Stencil', 'Pixel', 'Blocky']                                                                    # round glyphs may overshoot
# The ignore boxes (font.json "ignore", the app's Font info tab): any of these checks can be switched off for an irregular font.
IGNORE = {'lines': 'line-up and sizes (rule 12)', 'gaps': 'even spacing and kerning (rule 13)', 'overshoot': 'round glyphs exactly on their lines (rule 12)'}
ROUND = 'CGJOQSUcegjosu0235689@&%$'
OVERSHOOT_TOL = 0.03      # an allowed overshoot is up to 3% of the font's units per em

def ignored(cfg):
    """the checks a font skips, from its styles and its ignore boxes: {'lines', 'gaps', 'overshoot'} -> the reason"""
    out = {}; st = [s for s in (cfg or {}).get('styles', []) if s in STYLES]
    for s in st:
        if s in IRREGULAR: out.setdefault('lines', 'style ' + s); out.setdefault('gaps', 'style ' + s); out.setdefault('overshoot', 'style ' + s)
        if s in OVERSHOOT_OK: out.setdefault('overshoot', 'style ' + s)
    for k in (cfg or {}).get('ignore', []):
        if k in IGNORE: out.setdefault(k, 'ignore box')
    return out
