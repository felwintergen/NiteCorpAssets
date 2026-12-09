# nc-fontkit

NiteCorp's kit to create, edit and work with fonts. Product of NiteCorp, LLC. Version in `VERSION`.

License: CC BY 4.0, attribution NiteCorp, LLC (`LICENSE.txt`). The kit never contains or edits anything under a license that would invalidate that (rule 1): CC BY, CC0 and public domain only.

Rules: `python3 fontkit.py rules` prints the kit's hard rules (code copy: `fktool/hardrules.py`). Only Chief adds, changes or removes a rule.

## Use

```
python3 fontkit.py help
python3 fontkit.py new <Name>            start a font (working name until Chief names it)
python3 fontkit.py build <font>          draw and build the .ttf
python3 fontkit.py check <font>          rule checks (embedding, license, version, line-up, spacing, outlines, files)
python3 fontkit.py specimen <font>       4:3 specimen sheet
python3 fontkit.py name-check <font> <Name> --searched "..." --result "..."
python3 fontkit.py edit <rename|version|respace|center-hyphen|cc-by> <file.ttf> ...
python3 fontkit.py pack <font>           ready-to-share zip, only when every check passes and Chief has named the font
```

Needs Python 3 with fontTools, numpy, scipy, opencv, scikit-image and Pillow (see `LICENSES-fontkit.md`).

## Layout

- `fontkit.py`: the command line.
- `fktool/`: `hardrules.py` (rules), `draw.py` (drawing parts), `build.py`, `check.py`, `edit.py`, `show.py` (info, proof, specimen), `names.py`, `pack.py`.
- `fonts/<Font>/`: one folder per font: `font.json` (settings), `glyphs.py` (drawing), the built `.ttf`, `README.txt`, `LICENSE.txt`, `NAMECHECK.md`, specimen, zip.
- `templates/new-font/`: what `new` copies.
- `handoffs/`: text docs only, pointing to updates in the repo.
- `quarantine/`: files no longer used; kept until Chief asks for them to be deleted.

## How a font is made

1. `new <Name>`, then web-search the name against fonts and trademarks and record it with `name-check`.
2. Draw the glyphs in `glyphs.py` as filled and cut shapes; set sizes and spacing in `font.json`.
3. `build`, `proof`, `check` until it is clean; `specimen`.
4. Show Chief. He chooses the name and confirms the look; then `"chief_named": true`, `pack`.
5. On Chief's push: the finished folder goes to NiteCorp's font library (latest only) and the font is added to the credits.

## Fonts in the kit

| Font | Version | License | State |
|---|---|---|---|
| Valorious | 1.200 | CC BY 4.0, attribution NiteCorp, LLC | Badge-style display serif |
