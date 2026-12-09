"""nc-fontkit hard rules: the kit's code copy. `python3 fontkit.py rules` prints it; fktool/check.py uses it.
Only Chief (NiteCorp's project leader) adds, changes or removes a rule."""

KIT_LICENSE = 'CC BY 4.0'                               # the kit itself; attribution NiteCorp, LLC
ALLOWED_LICENSES = ['CC0 1.0', 'Public domain', 'CC BY 4.0']   # all that may be in the kit or edited by it (rule 1)
# rule 29: the licenses kept out of the kit
BANNED_LICENSES = ['SIL OFL', 'Open Font License', 'GUST', 'Freeware', 'CC BY-SA', 'CC BY-ND', 'CC BY-NC', 'GPL', 'LGPL',
                   'Apache', '1001Fonts Free For Commercial Use', 'FFC', 'All rights reserved', 'EULA']
BANNED_FONTS = ['DejaVu', 'Bitstream', 'Mangabey', 'Wkwk', 'National First Font', 'Essai', 'AIOzBrush', 'Freedom',
                'Novedosa Stick', 'Really Free', 'Comic Sans']
ATTRIBUTION = 'NiteCorp, LLC'
CC_BY_URL = 'https://creativecommons.org/licenses/by/4.0/'

RULES = [
    (1, 'The kit is CC BY, and nothing in it may undo that',
     'nc-fontkit is licensed CC BY 4.0, attribution "NiteCorp, LLC". It never contains or edits anything under a license that would '
     'invalidate that: only NiteCorp\'s own work (CC BY 4.0), CC0 and public domain material, and CC BY work with its credit kept. '
     'Everything else stays out (rule 29): never a base, never a file in the kit, never opened by an edit command.'),
    (2, 'Embedding',
     'Only fonts that can be embedded. Every font the kit builds or edits allows embedding (OS/2 fsType 0); a font whose file blocks '
     'embedding, or whose embedding is unclear, is not used.'),
    (3, 'Fonts NiteCorp does not use',
     'Never used, never a base, never in a specimen: the fonts on the kit\'s list (BANNED_FONTS in this file). One found in the kit '
     'is quarantined.'),
    (4, 'NiteCorp fonts are CC BY 4.0',
     'Every font the kit makes is licensed CC BY 4.0, attribution "NiteCorp, LLC", and credited under that name. A font built on a '
     'CC0 or public domain base is still ours to license CC BY; the base is named and credited (rule 7).'),
    (5, 'Names are checked first',
     'A new font name is web-searched against existing fonts and trademarks before it is used, and the result is recorded '
     '(`fontkit.py name-check`). A name that is, or is close to, an existing font or a real trademark is not used unless Chief decides '
     'otherwise. A font keeps a working name until Chief chooses its name; only Chief names a font.'),
    (6, 'No trademarked, famous or banned names',
     'No trademarked name, no other product\'s name and no famous or notable person\'s name in a font name, a glyph name, a specimen '
     'or a README. Names on NiteCorp\'s banned-name list are never used.'),
    (7, 'Original means original',
     'A font described as drawn from scratch holds no outside font data. A font built on another font names its base, the base\'s '
     'author and license in its README and font.json, and keeps the base file under source/base/.'),
    (8, 'One version per font family',
     'Every style in a font family shares one version number.'),
    (9, 'Version numbers never repeat or go backward',
     'Before a font\'s or the kit\'s version is bumped, the newest copy is fetched and the next number is used; if a push is refused '
     'because the repo moved, the number is checked again first.'),
    (10, 'Always work from the newest',
     'Before any work on a font, the kit\'s copy and the copy in NiteCorp\'s font library are compared and the work starts from '
     'whichever is newer. The library holds only the latest version of each font.'),
    (11, 'Change only what was asked',
     'An edit changes only the letters, numbers or settings that were named; everything else in the font stays exactly as it was. No '
     'full rewrite of a font, script or doc when a targeted edit will do. The kit\'s edit commands write a new file and never write '
     'over the file they were given.'),
    (12, 'Glyphs line up',
     'Every letter, figure and full-size symbol sits exactly on its own bottom and top lines (baseline, cap line, x-height, ascender, '
     'descender), round ones too: no overshoot. The lines are set per glyph in font.json ("clip") and checked. Glyphs smaller than '
     'standard ones (periods, commas, quotes, superscripts and the like) keep their own place.'),
    (13, 'Even spacing',
     'Every pair of glyphs gets the same gap unless Chief says otherwise; any glyph spaced differently is listed in the font\'s '
     'font.json with the reason and confirmed with Chief. Fonts of one family share one size and spacing standard.'),
    (14, 'Clean outlines',
     'No rough or uneven edges, no stray points, no open or flipped contours, no pieces a reader would see as a glitch.'),
    (15, 'Spelling',
     '"license", never "licence", everywhere; American spelling in everything a reader can see.'),
    (16, 'Every font folder is complete',
     'A finished font folder holds the .ttf files, LICENSE.txt, README.txt (what it is, base, glyph set, changes by version), a 4:3 '
     'specimen sheet carrying "PRODUCT OF NITECORP, LLC", the script that builds it, and a ready-to-share zip of those.'),
    (17, 'Specimens show the real font',
     'Every specimen, proof and preview is drawn from the built .ttf itself, never from a separate drawing or an older build.'),
    (18, 'Licenses are filed',
     'The license of every font NiteCorp uses, ours included, is saved in the font library as LICENSE-<font>.'),
    (19, 'Credits',
     'A new or renamed font is added to NiteCorp\'s credits and font list, showing its license.'),
    (20, 'Renamed means renamed everywhere',
     'A renamed font is renamed in its files, name table, folder, README, license file, credits and every doc; no alias or old-name '
     'copy is kept.'),
    (21, 'Never overwrite a project\'s files',
     'No kit command, script or handoff writes into a game or app project or over what its developer made. A font for a project goes '
     'out as new files with a handoff note saying where it is and how it is used; the project\'s developer installs it.'),
    (22, 'Don\'t overwrite other people\'s work',
     'Nobody overwrites a font or file someone else made. Overlap is reported to Chief and confirmed with him first. Changes Chief '
     'makes or asks for are allowed.'),
    (23, 'Kit work goes in the kit\'s repo',
     'Work on nc-fontkit is committed to its own place only. Nothing is pushed until Chief says push, and a push goes on top of the '
     'newest work.'),
    (24, 'Handoffs are text',
     'The handoffs/ folder holds text docs only, each pointing to where an update is and what the reader needs to know about it.'),
    (25, 'Quarantine, never delete',
     'A font, script or file no longer used goes to quarantine/ with a line saying what replaced it and when. It is deleted only when '
     'Chief asks, and then only what he named.'),
    (26, 'The kit holds only what font work needs',
     'No code, fonts or files the kit does not need, and no changes made for other tools.'),
    (27, 'One copy of the kit',
     'Nobody keeps more than one copy of the kit. A new version replaces the old; unpushed work is moved onto the new one first.'),
    (28, 'Choices nobody asked for are confirmed',
     'A design choice Chief did not ask for (style, weight, a letter\'s shape, spacing exceptions, a name) is shown to him and confirmed '
     'before the font is released or installed.'),
    (29, 'Licenses kept out of the kit',
     'Nothing under any of these is ever in the kit, a base for a kit font, or opened by an edit command (rule 1): SIL OFL; GUST; '
     'Freeware; Share Alike (CC BY-SA); No Derivatives (CC BY-ND); Non-Commercial (CC BY-NC); GPL, LGPL and other copyleft; Apache; '
     'the 1001Fonts Free For Commercial Use License (FFC); any EULA; anything with rights reserved; anything whose license is unclear '
     'or missing. A NiteCorp font made from an OFL font is OFL, so it stays out too. `fontkit.py license-ok`, the edit commands and '
     '`check` enforce the list.'),
    (30, 'Nothing confidential in the kit',
     'The kit lives in a public repo: no classified, confidential, secret or financial information, no private repo names and no '
     'internal notes in its code, rules, docs or font folders.'),
]

def text():
    out = ['nc-fontkit hard rules (%d)' % len(RULES), '']
    for n, title, body in RULES: out.append('%d. %s: %s' % (n, title, body))
    return '\n'.join(out)
