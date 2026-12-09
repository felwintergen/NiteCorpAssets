# NiteCorp Fontkit (nc-fontkit)

NiteCorp's kit to create, edit and work with fonts. Product of NiteCorp, LLC. Version in `VERSION`.

License: CC BY 4.0, attribution NiteCorp, LLC (`LICENSE.txt`). The kit never contains or edits anything under a license that would invalidate that: CC BY, CC0 and public domain only.

## The app

Open **`NiteCorp-Fontkit.html`** in a browser. It is one offline file, no install.

- Open a .ttf (CC BY, CC0 or public domain only; other licenses are refused) or a saved project, or start a new font. Drag and drop works too.
- **Glyphs**: every character at a glance; failing glyphs are outlined in red. Find, add, delete, copy shapes between glyphs.
- **Edit glyph**: select, box-select and drag points, the pen for new shapes, double-click to add a point, corner / curve, flip, reverse, scale, "sit on its lines", copy / paste; zoom, pan, snapping to the font's lines; checks for the glyph as you work.
- **Spacing**: one gap for every pair of glyphs, the word space, and a table of every glyph's gaps.
- **Preview**: type any text at any size and tracking; save a picture or the 4:3 specimen sheet.
- **Font info**: name, version, lines, and the name check.
- **Checks**: every glyph on its lines, the same gap everywhere, clean outlines, embedding, license and name. Export waits until every check passes.
- **License** and **Help** tabs.
- Undo / redo (80 steps), saving in the browser as you go, project files, and keyboard shortcuts (see Help).

## The command line

For building fonts from drawing scripts and packing them: `python3 fontkit.py help`. Needs Python 3 with fontTools, NumPy, SciPy, OpenCV, scikit-image, Pillow and cryptography (installed separately, not part of the kit).

## Rules

The kit's rules are locked: kept encrypted in `rules.lock` (and inside the app). The checks run without them; reading or changing them needs the password.

## Layout

- `NiteCorp-Fontkit.html`: the app (built from `app/` and `rules.lock` with `fontkit.py app`).
- `fontkit.py`, `fktool/`: the command line (build, check, edit, specimen, name check, pack).
- `fonts/<Font>/`: one folder per font: `font.json`, `glyphs.py`, the .ttf, README, LICENSE, name check, specimen, zip.
- `templates/new-font/`, `handoffs/` (text docs only), `quarantine/` (kept until Chief asks for deletion).

## Fonts in the kit

| Font | Version | License |
|---|---|---|
| Valorious | 1.200 | CC BY 4.0, attribution NiteCorp, LLC |
