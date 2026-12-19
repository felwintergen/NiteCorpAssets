Veridian 1.200 - a NiteFont, product of NiteCorp, LLC
One family, four styles (Chief 2026-12-19: "Veridian is the font family, Veridian Vigilant is a style of it"):
- Veridian Regular (Veridian-Regular.ttf) and Veridian Bold (Veridian-Bold.ttf): the sans. Even-weight strokes, squared-off round letters, flat terminals, tall x-height, open apertures; for HUD text, signs, labels and menus.
- Veridian Vigilant (Veridian-Vigilant.ttf) and Veridian Vigilant Bold (Veridian-VigilantBold.ttf): the serif. Thick stems, hairline bars, flared bracketed serifs, the same squared-off round forms; for titles, documents, ranks and plaques.
105 characters in each style: A-Z, a-z, 0-9, every USA keyboard mark ({ and } from 1.100) and – — ‘ ’ “ ” • ° × ·; 1932 kerning pairs.
Font menus: the Vigilant styles show as "Veridian Vigilant" (Regular / Bold) in apps that only know four-style families, and as "Veridian" > "Vigilant" / "Vigilant Bold" in apps that read the full family names.
Original design drawn from scratch for NiteCorp (centre-line strokes, no outside font data), on NiteHub's Font studio tab (db fontstudio/veridian-sans, -sans-bold, -serif, -serif-bold).
License: NiteLicense 1.3 (LICENSE.txt). Credit line: "Veridian font by NiteCorp, LLC. All rights reserved. (NiteLicense 1.3)".
Embedding: installable (fsType 0).
Kerning: approved as drawn (Chief 2026-12-19: "veridian kerning - it is perfect actually"); the kit's spacing flags for these fonts are not to be fixed.
Metrics: UPM 1000, cap height 700, x-height 500, ascent 800 / descent -200.
Zip: Veridian-font.zip in the fonts repo holds the four fonts, the family specimen (half-size PNG, -min), this README, LICENSE.txt and the build source (Chief 2026-12-19: "veridian fonts get zips too").
Specimen: canvas texture, halftone pattern, ticket border and the NITEFONTS stamp on a dark gray page (Chief 2026-12-19: "for veridian: i want canvas halftone ticket stamp specimen, dark gray background"), made with the fontkit.
Build: source/buildall.sh (run from the fonts repo root) turns the studio exports in source/*.json (studio drawings of 2026-11-09, plus { and } from source/make_braces.py) into the TTFs with source/build_from_studio.py (fontTools; quadratic curves, doubled points merged, kerning as a GPOS kern feature).
Drawing history: designed in the Font studio 2026-11 (status "testing"); CC BY 4.0 chosen for the studio fonts 2026-12-06, NiteLicense 1.3 from 2026-12-19 (no files were released under CC BY).
1.000 (2026-12-19): first font files, built from the studio drawings unchanged (Chief 2026-12-19: "give font files to veridian and veridian vigilant, bring them into fonts and fontkit"). The serif was then its own family, Veridian Vigilant.
1.100 (2026-12-19): { and } added, drawn as centre-line braces with the font's own bracket stem and bar widths (source/make_braces.py), also added to the Font studio drawings; all other glyphs and kerning unchanged (Chief 2026-12-19: "yes", to adding { and }).
1.200 (2026-12-19): Veridian Vigilant joins the Veridian family as its Vigilant and Vigilant Bold styles (Chief 2026-12-19: "Veridian is the font family, Veridian Vigilant is a style of it"); names only, every glyph and the kerning unchanged. The old VeridianVigilant-*.ttf files are in quarantine.
