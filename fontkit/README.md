# "fontkit" by NiteCorp, LLC

NiteCorp's kit to create, edit and work with fonts. Product of NiteCorp, LLC. Version in `VERSION`.

License: NiteLicense 1.3, NiteCorp, LLC (`LICENSE.txt`; Chief 2026-12-19: "our fonts, nitecorpassets, fontkit, now use NiteLicense 1.3"; CC BY 4.0 until then). The kit never contains or edits anything under a license that would conflict with that: NiteCorp's own work, CC BY, CC0 and public domain only.

## The app

Open **`NiteCorp-Fontkit.html`** in a browser. It is one offline file, no install.

- Open a .ttf (NiteCorp's own, CC BY, CC0 or public domain only; other licenses are refused) or a saved project, or start a new font. Drag and drop works too.
- **Glyphs**: every character at a glance; failing glyphs are outlined in red. Find, add, delete, copy shapes between glyphs.
- **Edit glyph**: select, box-select and drag points, the pen for new shapes, double-click to add a point, corner / curve, flip, reverse, scale, "sit on its lines", copy / paste; zoom, pan, snapping to the font's lines; checks for the glyph as you work.
- **Spacing**: one gap for every pair of glyphs, the word space, and a table of every glyph's gaps. **Line up** the glyphs you choose (bottom and top exactly on their own lines or ones you pick; widths and gaps stay) and **auto-kern** every pair among the glyphs you choose (each pair looks as far apart as H H; strength %, editable pair list). **Move and rotate** the glyphs you choose (X and Y in units, Z = rotation in degrees), **scale** them (%), **set one kerning value** for every pair among them or for one pair. Every option works on the glyphs you type or on **All glyphs**. Kerning shows in Preview and is exported in the .ttf as both a kern table and a GPOS 'kern' feature (GPOS has no pair limit).
- **Preview**: five layouts (Text, 4:3 specimen with the confusables panel, PRODUCT OF NITECORP, LLC and the LOT 20-26 caution box, Every character, Waterfall, Word on 3 colors); several lines of text with presets (name, alphabet, numbers, pangram, USA keyboard, confusables, kerning, world scripts, emoji); size, tracking, line spacing, alignment; color themes, your own colors or a transparent background; guides (baseline, x-height, cap height, ascender / descender, glyph boxes); save any layout at 1x, 2x or 4x.
- **Font info**: name, version, lines, and the name check.
- **Styles and ignore boxes** (Font info): give a font styles (serif, sans, slab, display, monospace, script, calligraphy, handwriting, graffiti, brush, painted, decorative, grunge, stencil, pixel, blocky). Irregular styles skip the line-up and even-spacing checks; stencil, pixel and blocky let round glyphs overshoot a little; the ignore boxes switch those checks off for any irregular font. In font.json: `"styles"` and `"ignore"` (`lines`, `gaps`, `overshoot`).
- **Checks**: every glyph on its lines, the same gap everywhere, clean outlines, embedding, license and name. Export waits until every check passes.
- **Standard checker** (on the Checks tab, warnings only, export never waits on it): missing USA keyboard characters, a weight that does not match the style, and missing font settings (underline, style flags, cap / x-height, basic names) and metric flags (typo metrics flag, Windows lines that cut off glyphs, Mac and typo lines that disagree, baseline flag). Custom styles and the base style (Regular, or the first style of its family: ticked on Font info, or `"first_style"` in font.json) skip the weight check. Command line: `python3 fontkit.py std-check <font | file.ttf>`.
- **License** tab: the kit's license, the open font's own license and credit line, and every font in the kit with its license and credit line. **Help** tab.
- Dark mode (grays) and **Light mode**: the button at the top right switches; the browser remembers the choice.
- NiteCorp fonts have no working names: any NiteCorp font you open (and any font named in the kit) opens as named. Only a font started with **New** is a working name until Chief names it.
- The **.notdef** (shown for characters a font lacks) is the NiteCorp one: a box with the font's own "?" inside, in its style. It is made on export and by `fontkit.py build`; `edit notdef` puts it in an existing .ttf.
- Undo / redo (80 steps), saving in the browser as you go, project files, and keyboard shortcuts (see Help).

## The command line

For building fonts from drawing scripts and packing them: `python3 fontkit.py help`. `edit line-up`, `edit auto-kern`, `edit transform` and `edit set-kern` do the same on a .ttf, for the glyphs you name, ALL, or a set (set:latin+greek, set:emoji). `edit add-set` adds empty glyphs for a set; `sets` lists the sets and a font's coverage.

`fontkit.py family <font | file.ttf ...>` makes the family specimen to share (2.5.0, Chief 2026-12-18: "make better specimens for families to share", "fontkit gets this ability"): `<Family>-family-specimen.pdf` (US Letter, landscape, every page filled: page 1 shows every style of the family, then each style's pages with every glyph in the font, the sizes and the CONFUSABLES strip) and `<Family>-family-specimen.png` (2400 x 2400: every style, then every glyph of the main style) (2.6.0, Chief 2026-12-18: "specimens should show every glyph in the font", "specimen can be 2400x2400", "pdf pages can take up one whole page"). The glyph lists hold only the glyphs not already shown in the demonstrations above them (2.6.1, Chief 2026-12-18: "gylph lists: only ones that arent shown in the above demonstrations"); each style's pages start with its capitals, lowercase, figures and marks. Every letter is drawn from the .ttf as outlines with the font's own kerning, so the PDF prints sharp. Each family keeps the colours and look of its own specimen (Chief 2026-12-18: "they can keep their unique color schemes and layouts"): CorpGrid's grid and hazard stripe on dark gray, Militaire's label colours on a darker beige with map contour lines ("militaire: darker background"), NiteZen's shop signs on tea-house green with wave scales, Valorious on navy with a diamond lattice (Chief 2026-12-18: "nitezen gets soft red background", "corpgrid gets gray background", "darker backgrounds on corpgrid and nitezen", "nitezen: green background, not too light green", "better background for militaire with beige background", "nitezen background: similar shade to tea house color", "militaire: bring back its old beige background color", "nitezen, valorious and militaire: give the backgrounds a simple design"), Valorious's navy and gold, and so on (`THEMES` in `fktool/family.py`; a family without one gets navy and gold); every sheet has the CONFUSABLES strip. Bare .ttf files work too (the names and license come from the first file; OFL fonts get the SIL OFL line and "MODIFIED BY NITECORP, LLC"); `--out DIR`, `--maker TEXT`, `--license TEXT` change where it goes and the footer. Needs ReportLab and pdftoppm (Poppler).

Every number field can be typed or picked from its button bar, and every list is a button bar. The **Show** bar on the Glyphs tab has every standard world keyboard set (Latin, Vietnamese, symbols, Greek, Cyrillic, Armenian, Georgian, Hebrew, Arabic, Devanagari, Bengali, Tamil, Thai, Korean letters, Japanese kana) and every emoji (3,854 characters, from `app/charsets.json`, made by `node fktool/make_charsets.js`); **Add the missing** puts empty glyphs in to draw. Characters past U+FFFF (emoji) are saved with a format 12 character map. Needs Python 3 with fontTools, NumPy, SciPy, OpenCV, scikit-image, Pillow and cryptography (installed separately, not part of the kit).

## Rules

Chief Note to Agents: Consult the fontkit rules.

The kit's rules are kept outside this repo (2.12.0, 2026-12-22); the checks run from the lists in `fktool/policy.py`. Only Chief changes a rule.

## Layout

- `NiteCorp-Fontkit.html`: the app (built from `app/` with `fontkit.py app`).
- `fontkit.py`, `fktool/`: the command line (build, check, edit, specimen, name check, pack).
- `fonts/<Font>/`: one folder per font: `font.json` (with its styles), the .ttf files, README, LICENSE, specimen; fonts the kit draws also have `glyphs.py`. Their zips are not in the kit: `pack` writes them to NiteCorpAssets' top-level `fonts/<Font>/` (2.12.2).
- `NAMECHECK.md`: every font's name check, one `## Name check: <Font>` section each; the check (rule 5) reads it (2.4.1, Chief 2026-12-18: "allow kit to read main namecheck file"); `fontkit.py name-check` writes into it, under the font's section (made if missing), and the app shows a font's recorded lines on the Font info tab (2.4.2, Chief 2026-12-18: "yes that is how i want it").
- `templates/new-font/`, `handoffs/` (text docs only).

## Fonts in the kit

Every NiteCorp font (NiteLicense 1.3) and every CC0 or public-domain font NiteCorp uses (rule 39). Each folder in `fonts/` holds the font files, `LICENSE.txt`, `README.txt`, `font.json` (styles, license) and its specimen. Fonts brought in already built keep their drawing scripts in the fonts repo. Kept out: OFL fonts (Kirovna Serif, Veridian Premium, Veridian Modified, Barlow and others, rule 29) and fonts whose files block embedding (Rule 2; Dream Orphans, Ferrum, Tempo, Vegur).

| Font | Folder | Version | By | License | Styles |
|---|---|---|---|---|---|
| [removed] | `[removed]` | 1.00 | GGBotNet | CC0 1.0 Universal (public domain dedication) | Blocky, Display |
| Erratic Cursive | `ErraticCursive` | 1.00 | GGBotNet | CC0 1.0 Universal (public domain dedication) | Script, Handwriting |
| [removed] | `[removed]` | 4.101 | Ray Larabie | CC0 1.0 Universal (public domain dedication) | Monospace |
| [removed] | `[removed]` | 1.40 | GGBotNet | CC0 1.0 Universal (public domain dedication) | Handwriting |
| [removed] | `[removed]` | 3.201 | Ray Larabie | CC0 1.0 Universal (public domain dedication) | Display |
| [removed] | `[removed]` | 3.002 | Ray Larabie | CC0 1.0 Universal (public domain dedication) | Display |
| [removed] | `[removed]` | 1.000 / 1.100 | GGBotNet | CC0 1.0 Universal (public domain dedication) | Sans, Display |
| [removed] | `[removed]` | 001.005 | María del Carmen Martínez García | Public domain | Handwriting |
| [removed] | `[removed]` | 1.00 | GGBotNet | CC0 1.0 Universal (public domain dedication) | Handwriting |
| [removed] | `[removed]` | 3.100 | Ray Larabie | CC0 1.0 Universal (public domain dedication) | Pixel |
| Operation Napalm | `OperationNapalm` | 1.10 | GGBotNet | CC0 1.0 Universal (public domain dedication) | Stencil |
| [removed] | `[removed]` | 5.000 | Ray Larabie | CC0 1.0 Universal (public domain dedication) | Display |
| [removed] | `[removed]` | 1.04 | GGBotNet | CC0 1.0 Universal (public domain dedication) | Display |
| [removed] | `[removed]` | 1.05 | GGBotNet | CC0 1.0 Universal (public domain dedication) | Grunge |
| [removed] | `[removed]` | 1.00 | GGBotNet | CC0 1.0 Universal (public domain dedication) | Grunge |
| Unitblock | `Unitblock` | 0.81 | GGBotNet | CC0 1.0 Universal (public domain dedication) | Blocky |
| [removed] | `[removed]` | 1.100 | GGBotNet | CC0 1.0 Universal (public domain dedication) | Grunge |
| [removed] | `[removed]` | 3.201 | Ray Larabie | CC0 1.0 Universal (public domain dedication) | Display |
| [removed] | `[removed]` | 0.60 | GGBotNet | CC0 1.0 Universal (public domain dedication) | Display |

## NiteFonts (NiteCorp, LLC's own fonts; Chief 2026-12-19: "our fonts now referred to as NiteFonts")
| Font | Folder | Version | By | License | Styles |
|---|---|---|---|---|---|
| CorpGrid (CorpGrid, CorpGrid Grunt) | `CorpGrid` | 1.7 | NiteCorp, LLC | NiteLicense 1.3, NiteCorp, LLC | Display; Grunt: Stencil |
| Militaire (Militaire, Militaire Pro, Militaire Midline, Militaire Retro) | `Militaire` | 4.3 | NiteCorp, LLC | NiteLicense 1.3, NiteCorp, LLC | Stencil; Militaire: Display |
| NiteBlock | `NiteBlock` | 1.100 | NiteCorp, LLC | NiteLicense 1.3, NiteCorp, LLC | Pixel, Blocky |
| NiteLetter | `NiteLetter` | 5.500 | NiteCorp, LLC | NiteLicense 1.3, NiteCorp, LLC | Serif |
| NiteStone | `NiteStone` | 2.200 | NiteCorp, LLC | NiteLicense 1.3, NiteCorp, LLC | Sans |
| NiteType | `NiteType` | 1.800 | NiteCorp, LLC | NiteLicense 1.3, NiteCorp, LLC | Serif |
| NiteZen | `NiteZen` | 1.8 | NiteCorp, LLC | NiteLicense 1.3, NiteCorp, LLC | Brush |
| Valorious | `Valorious` | 1.400 | NiteCorp, LLC | NiteLicense 1.3, NiteCorp, LLC | - |
| Veridian (Regular, Bold, Vigilant, Vigilant Bold) | `Veridian` | 1.200 | NiteCorp, LLC | NiteLicense 1.3, NiteCorp, LLC | - |
| Vascaro | `Vascaro` | 1.600 | NiteCorp, LLC | NiteLicense 1.3, NiteCorp, LLC | Script |

`font.json` can hold `auto_kern` (2.6.1): `{"glyphs": "abc...", "strength": 100}` kerns every pair among those glyphs on every `build` (the same as `edit auto-kern`), so the kerning is part of the font and survives rebuilds. Valorious uses it for its lowercase (Chief 2026-12-18: "fix lowercase valorious kerning"). `kern_pairs` (2.6.2): `{"ij": -230}` sets single pairs by eye after `auto_kern` (Valorious i j and f g, Chief 2026-12-18).

2.7.0 (Chief 2026-12-18: "fontkit: allow flags to be dismissed", "make sure all glyphs arent rotated/tilted at all"):
- `fontkit.py dismiss <font> "<flag>" --reason "why"` dismisses a flag the checks keep raising: "spacing ij" for a spacing pair, or any text of a `check` finding. Dismissed flags are listed, not counted; they live in the font's font.json "dismissed" with the reason and date. `undismiss` brings one back.
- `check` looks for tilted lines: a straight edge up to 1.5 degrees off upright or level. It fails a font drawn in the kit and is a note for the rest (traced fonts have many).
- `build` straightens every traced edge that is within 1.5 degrees of upright or level, so a font drawn in the kit comes out with no tilt.
- Family specimen glyph lists draw every glyph at one size (a wide glyph such as the j was shrunk, so its dot sat lower than the i's).

2.7.1 (Chief 2026-12-19: "make it smoother"): `font.json` can hold `smooth`, a string of glyphs that `build` writes as true curves instead of short straight lines, so they show no flat facets at large sizes. Corners and long straight edges stay sharp.

2.7.2 (Chief 2026-12-19: "smoother", "shaped better"): a glyph drawing can carry exact curves (`g.exact`: contours of `('move', p)`, `('line', p)`, `('curve', c1, c2, p)`). `build` writes those straight into the font as true curves, with no fill and trace, so the edge is as smooth as drawn. Valorious draws S, s and $ this way.

2.7.3 (Chief 2026-12-19: "all our font licenses should note if embedding is allowed"): `check` fails a NiteFont (not third_party) whose folder LICENSE.txt has no "Embedding:" line. Every NiteCorp font license now says "Embedding: allowed" (all are fsType 0, Installable).

2.8.0 (Chief 2026-12-19: "our fonts, nitecorpassets, fontkit, now use NiteLicense 1.3"): the kit and every NiteFont move from CC BY 4.0 to NiteLicense 1.3 (`LICENSE.txt`, also at https://github.com/felwintergen/NiteCorpAssets/blob/main/LICENSE.txt). Locked rules 1 and 4 changed (and 29: NiteLicense's "all rights reserved" notice is ours, not a kept-out license), opened with the key from Chief's PC and sealed again. `build` writes NiteLicense names (copyright notice, trademark, license text and link); `check` rule 4 wants them in our fonts; `edit nitelicense <file> --version V` sets them on a font made outside the kit. Each family went up one first decimal (Chief: "bump to next first decimal"): CorpGrid 1.7, Militaire 4.3, NiteBlock 1.100, NiteLetter 5.500, NiteStone 2.200, NiteType 1.300, NiteZen 1.8, Valorious 1.400, Vascaro 1.600; glyphs unchanged. Copies released before 2026-12-19 keep CC BY 4.0. Third-party fonts keep their own licenses.

Fonts added 2026-12-19 (Chief: "give font files to veridian and veridian vigilant, bring them into fonts and fontkit"): Veridian and Veridian Vigilant 1.000 (Regular, Bold; prebuilt), the first font files of the NiteHub Font studio drawings, built in the fonts repo (`Veridian/source/`, `VeridianVigilant/source/`). Kit version unchanged (fonts only).
Veridian and Veridian Vigilant 1.100 (2026-12-19): { and } added (Chief 2026-12-19: "yes", to adding { and }).

2.9.0 (2026-12-19): specimen designs and reduced copies (Chief 2026-12-19: "fontkit can produce better specimens, backgrounds/textures/patterns, borders, designs, etc and can export them in full and reduced version for zip at the same time"; "reduced versions: try again. go from full version. reduced now get 50% smaller image in size, without the quality deduction").
- `fontkit.py designs` lists the choices; `family <font> --bg B --pattern P --border R --accent A [--save-design]` builds with them. Each family keeps its own colours; only the parts named change; `--save-design` keeps the design in font.json "specimen" for every rebuild.
- Backgrounds: solid, gradient, vignette, and the textures paper, concrete, canvas, brushed, carbon, grain (drawn in a few tones of the page colour). Patterns: hatch, topo, lattice, waves, dots, grid, hex, chevron, stripes, crosshatch, circuit, halftone, blueprint. Borders: double, corners, rules, ornate, dashed, ticket, thick, brackets, film, inset. Accents: band, slash, stamp (a NITEFONTS seal with the version), ribbon (fktool/design.py).
- Every family specimen is now written in full (2400 x 2400 .png and the .pdf) and as the reduced copy for the zip, <Family>-family-specimen-min.png, at the same time: half the width and height, made from the full version by exact 2 x 2 area averaging and only resized, saved as an ordinary PNG (fktool/shrink.py; Chief 2026-12-19: "reduced specimens only get resized 50% smaller").
- `pack` puts only the latest specimen in the zip, as its reduced copy (Chief 2026-12-19: "zips only get the latest updated specimen").
Veridian 1.200 (2026-12-19): Veridian Vigilant is now the Vigilant and Vigilant Bold styles of Veridian (Chief 2026-12-19: "Veridian is the font family, Veridian Vigilant is a style of it"); the kit's old VeridianVigilant folder was quarantined, then deleted at Chief's request (2026-12-22). Its specimen design: canvas, halftone, ticket, stamp on a dark gray page (font.json "specimen"; Chief: "for veridian: i want canvas halftone ticket stamp specimen, dark gray background").

2.9.1 (2026-12-19): every specimen carries a small "Made with NiteCorp fontkit." line at the bottom (Chief 2026-12-19: "fontkit will put a small \"Made with NiteCorp fontkit.\" text at bottom"); Vigilant styles sort after Regular and Bold.
2.9.2 (2026-12-19): a family theme can set caps_beside: each style row shows the sentence in lowercase and in capitals side by side with a divider; Veridian uses it (Chief 2026-12-19: "veridian specimen: have capitalized sentences next to the lowercase ones, separated by divider").
2.9.3 (2026-12-19): on every specimen page the top right text matches the top left text, and the bottom middle and right texts match the bottom left text: same size, colour and spacing, one baseline; the bottom three shrink together only if they would touch (Chief 2026-12-19: "top text and bottom text: same size/color and lined up with left top/bottom text by default").
2.9.4 (2026-12-19): the label font of a family specimen can be changed: `family <font> --label own | nitetype | <kit font> | <file.ttf>` (or "label" in font.json "specimen"); NiteType stays the default (Chief 2026-12-19: "labels are changeable if wanted"; "Keep NiteType for all").

2.10.0 (2026-12-19) (Chief 2026-12-19: "add 17 more patterns and 11 more backgrounds"; "elements of the specimen in fontkit: can be turned on/off, recolored, resized"; "make all of fontkit more user friendly for average consumer. set it up like an adobe app (in terms of layout/options/settings/etc.)"):

2.10.1 (2026-12-19) (Chief 2026-12-19: "make clarified license changes", "dont update license version", "add to license: no rights to private repos", "plain rights: covers everything under nitelicense, not just fonts/kit", "add the clause but keep 1.3"): NiteLicense 1.3 clarified, version unchanged, in every copy (`LICENSE.txt`, the kit's, every NiteFont's and the copies in the font zips): 2a (iii) plain use rights (install, view, run, test on your own devices) for everything under NiteLicense, not only fonts and the fontkit; 2g NiteCorp, LLC owns the Licensed Material, NiteFonts included, and material not owned by NiteCorp, LLC is governed by its own license or its creator; 2h reservation of rights: NiteCorp, LLC may use anything under NiteLicense freely, for any purpose, and is not bound by the conditions placed on licensees; 4a public NiteCorp repos may be accessed like any public repo, but that gives no right to take an asset beyond its own license, and the license gives no rights to NiteCorp, LLC's private repositories or anything taken from them; the trademarks are NiteCorp, NiteFonts, NiteTools, NiteBase, NiteHub, NiteDex, NiteDrop, NiteLicense and Veridian Police. `build` and the app write that trademark line into new fonts (policy `NITE_TRADEMARK`); fonts already built keep the old two-name line until their next build. Later the same day, still NiteLicense 1.3 with no kit version change: significantly modified assets may be sold or given away on their own (NiteCorp, LLC decides what is significant and can make sellers stop); no standalone sale digitally, online, offline or in physical form; 4f-4h, 5d, 6f, 6g, 7h, 7i protections for NiteCorp, LLC; trademarks not licensed; "assets" means Licensed Material, which can be anything, physical or digital; Section 8 Restricted Material (mark "Restricted under NiteLicense 1.3.", earlier copies keep their rights); credits list version numbers.

2.10.2 (2026-12-20): fixed `joins` flagging a false STEP where a curved contour closes on its own start point (a zero-long closing edge); found while smoothing NiteType's curves (Chief 2026-12-20: "fix imperfect edges on curves"). The joins check now drops a closing point that repeats the start. No font changes.

2.10.3 (2026-12-20): `specimen` footer fixed: the maker and license lines moved up, so "Made with NiteCorp fontkit." no longer runs over the license line (Chief 2026-12-20: "fix specimen"). The kit's version number lives in this README's history; nothing else in the kit records it.

2.11.0 (2026-12-20): font.json "trace_eps" (outline tolerance when tracing), "smooth_corner" and "smooth_long" (what stays a sharp corner when "smooth" writes curves) (Chief 2026-12-20: "fix rough curves", for Valorious). Also "straighten_dev" (how far from straight an edge may be and still be made exactly straight) and "smooth_step" (curve points re-spaced evenly, so curves bend without bumps) (Chief 2026-12-20: "fix bumpy curves"). Also font.json "auto_kern" "also" (more groups kerned among themselves, e.g. the figures) and "also_mingap" (Chief 2026-12-20: "make equal kerning on numbers"); `auto_kern` takes a mingap. Fonts without them build as before.
- Patterns: 31 (17 new: diamonds, triangles, zigzag, plaid, herringbone, brick, fishscale, crosses, rings, sunburst, checker, polka, basketweave, bubbles, truchet, contour, confetti). Backgrounds: 20 (11 new: marble, wood, linen, leather, denim, felt, parchment, slate, sand, diagonal, spotlight).
- Elements: background, pattern, border, accent, header, title, rule, labels, samples, glyphs, confusables, panel, footer. `family <font> --hide a,b --show a,b --color name=#rrggbb --size name=1.2`; kept in font.json "specimen" "elements" with --save-design. Size works on the text elements, the glyph grid, the accent and the pattern; background, border and rule recolor; panel turns on and off.
- The app, laid out like an Adobe app: a menu bar (File, Edit, Glyph, Font, Specimen, View, Help) with every command and its shortcut, a Workspace switcher, the options bar, a tool bar beside the drawing canvas (Select, Pen, Hand, Fit, Prev, Next, Undo, Redo), panels that fold, and a Home screen (New, Open, Continue, Make a specimen).
- The app's new Specimen workspace: every background, pattern, border and accent, the page / text / gold colours, each element on or off, recolored and resized, the title and sample text; Export full + zip copy saves the 2400 px specimen and its half-size zip copy at once (app/spec.js, app/shell.js).
- Fixed: the app would not start since 2.8.0 (an apostrophe in "NiteCorp's" broke a line of app/ui.js).

2.12.0 (2026-12-22) (Chief 2026-12-22: "move the fontkit rules out of the fontkit", "remove the tab"): the rules are no longer in this repo. `rules.lock` and `fktool/hardrules.py` moved to `quarantine/` (since deleted at Chief's request (2026-12-22)); the app's hidden Rules tab (Ctrl+Alt+Shift+K) and the `--unlock-rules` / `--seal-rules` commands are gone; the app no longer carries the locked rules. The checks are unchanged (they run from `fktool/policy.py`). `VERSION` brought up to date (it still read 2.10.1).

2.12.1 (2026-12-22) (Chief 2026-12-22: "fontkit can have a note to agents", "that note doesnt need its own tab"): "Chief Note to Agents: Consult the fontkit rules." on the app's Home screen, under the title and under Rules in this README.

2.12.2 (2026-12-22) (Chief 2026-12-22: "font zips go in a toplevel fonts folder"): `pack` writes a font's zip to NiteCorpAssets' top-level `fonts/<Font>/`, not to the kit's font folder. Valorious-font.zip moved there from `fonts/Valorious/` (no zips are left in the kit). Nothing else changed.

2.12.3 (2026-12-22) (Chief 2026-12-22: "make sure font zips hold only the reduced previews, not the full size ones"): `pack` puts only the reduced specimen, `<Family>-family-specimen-min.png` (half size), in a zip, never a full-size picture. When it is missing or older than the full family specimen it is made from it first (as `family` makes it); with no family specimen, `pack` refuses before touching the old zip. It used to fall back to the full specimen. The 13 zips in the fonts folder already held only the reduced copy (checked: each 1200 x 1200).

NiteType 1.500 (2026-12-19) (Chief: "nitetype: fix tops/bottoms of letters appearing cut off, upper and lowercase / fix numbers being cut off and not straight"): S $ & ? 2 3 5 6 9 a f g s { } now turn round on their lines instead of being cut flat; the kit copy, specimens and NiteCorpAssets fonts/ copy updated. Kit unchanged (2.10.0).

NiteType 1.600 (2026-12-20) (Chief: "choose 1a, and make sharpness of left side of 4 match. make bottom foot of 1 a bit longer on each side / now on version "1.6" / check all numbers are straight and lined up, better kerning"): new 1 flag and longer foot, 4 bar and point fixed, number pairs re-kerned (auto-kern, then opened to 70 at the closest point); kit copy, specimens and NiteCorpAssets fonts/ copy updated. Kit unchanged (2.10.0).

NiteType 1.700 (2026-12-20) (Chief: "make the 4 look better on left end" / "A + fix 4 kerning"): the 4's bar ends upright where the diagonal meets it; pairs with the 4 re-kerned, and the f, number and 4 kerning now measured the fontkit's own way, so no pair touches (f1, f4, f9, 24, 6f, Gf did in 1.600). Kit copy, specimens and NiteCorpAssets fonts/ copy updated. Kit unchanged (2.10.0).

NiteType 1.800 (2026-12-20) (Chief: "option GA / fix capital G top tail / fix capital Y for both"): F middle arm without its beak, G with a crossbar (A) and its top beak to the cap line, Y as one clean outline; kit copy, specimens and NiteCorpAssets fonts/ copy updated. Then (Chief: "give E the same middle line fix as F / fix capital Y kerning / make y even too", "fix imperfect edges on curves"): E middle arm without its beak, even capital Y, Y pairs re-kerned, and real curves (NC_SMOOTH=1: traced at the half-grey line, quadratic curves through bowls and arches, corners kept sharp). Kit 2.10.2 (joins fix).
