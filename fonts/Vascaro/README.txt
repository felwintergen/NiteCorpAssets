Vascaro 1.600
Product of NiteCorp, LLC

LICENSE
  Vascaro is licensed under NiteLicense 1.3 (NiteCorp, LLC; CC BY 4.0 until 2026-12-19).
  Full text: LICENSE.txt in this zip, or https://github.com/felwintergen/NiteCorpAssets/blob/main/LICENSE.txt
  Attribution: NiteCorp, LLC. When you use or share the font, credit it like this:
    Vascaro font by NiteCorp, LLC. All rights reserved. (NiteLicense 1.3)
  If you change it, say so. Standard, Smooth and Rough are based on Erratic Cursive Italic by GGBotNet (https://ggbot.net),
  released under CC0 1.0, which allows changing and relicensing it (credited anyway).

FILES
  Vascaro-Standard.ttf              Vascaro Standard: halfway between Smooth and Rough in smoothness, letters joined
  Vascaro-Smooth.ttf                Vascaro Smooth: the smoothest, every stroke redrawn along a smoothed pen path, letters joined
  Vascaro-Rough.ttf                 Vascaro Rough: the hand-drawn outlines with their ragged edges (was simply Vascaro)
  Vascaro-Pure.ttf                  Vascaro Pure: drawn from scratch, the refined one, every letter a clean pen path, letters joined
  Vascaro-family-specimen-min.png   specimen sheet (half size)
  LICENSE.txt                       NiteLicense 1.3, full text
  source/build_vascaro.py           builds Standard, Smooth and Rough (Python 3, fontTools)
  source/connect.py                 the joins between letters (used by build_vascaro.py)
  source/line_up.py                 lines the glyphs up (Rough)
  source/make_standard.py           Standard's solid strokes
  source/polish_smooth.py           Smooth's final smoothing (run by build_vascaro.py)
  source/make_pure.py               builds Vascaro Pure
  source/pure_glyphs.py             Vascaro Pure's drawings

ABOUT
  Script italic (capitals, lowercase, figures), in four versions. Standard, Smooth and Rough share the same letters, sizes, lines,
  stroke weight, spacing and kerning, and in all three every letter joins the next. Vascaro Pure has its own letters, drawn from
  scratch in the same style at the same heights, slant and stroke weight. Made for the Vascaro's pizzeria sign in Veridian Police.
  Changes from Erratic Cursive Italic: lowercase bodies to one x-height, capitals to one cap height, even spacing, outlines 1.2x
  taller (the font "Erratic Cursive Even").
  Embedding allowed (fsType 0).

CHANGES
1.500 for the whole family (2026-12-19): Vascaro Pure goes from 1.000 to 1.500 so every style has the family's one version (Chief: "all to 1.5"); version only, its glyphs unchanged.
1.500 Smooth polish (2026-12-09): Vascaro Smooth's lines smoothed off more (Chief: "make vascaro smooth lines more smoothed off, less jagged edges"): every glyph drawn out, softened so small kinks, nubs and notches melt away and every corner is rounder, and traced again as pure curves (polish_smooth.py, run by build_vascaro.py after it writes Smooth). Widths, spacing and kerning unchanged; every letter still joins.
Pure 1.000 (2026-12-09): Vascaro Pure added (Chief: "make a new one called Vascaro Pure. made from scratch, same style as Vascaro, but a real refined"): every glyph drawn from scratch as smooth pen paths with one round pen of Vascaro's weight, slanted 12 degrees, at Vascaro's x-height (864) and cap height (1560); letters, capitals included, join the next along the baseline in one flowing line; figures and symbols stand alone; accented letters built from the base letters and drawn accents; the same character set as the other three (less a few emoji and odd symbols); every pair of A-Z a-z kerned to one even gap. Outlines are pure curves.
1.500 (2026-12-09): the join between F and r half as long in all three (Chief: "the 3 vascaros: make the space/line between "F" and "r" half the width it is now"; PAIR_PULL in build_vascaro.py).
1.500 (2026-12-08): kerning standardized in all three (Chief: "standardize kerning in Vascaro, check things like capital letter F with lowercase r. fix those for all"): each letter gets room so nothing of it can touch the next letter at any height (a capital's crossbar no longer runs over a short letter after it), then every pair of A-Z a-z is kerned to one even gap; in the joined fonts kerning never pulls the joins apart. Joins now leave and enter each letter at its foot along the slant (a joined r read as x). Vascaro Smooth joined like the others and much smoother, with no hard edges at all: letters and their joins redrawn together along smoothed pen paths at the same stroke weight, every corner rounded, outlines written as pure curves, join ends round (Chief: "smooth should have no hard edges at all"); every Smooth letter joins its neighbours (i, n, s and t had lost their joins); Smooth's joins made smooth and fluid (Chief: "make letter connections on smooth version less jagged/squiggly, more smooth and fluid, still connected"): they run low, near the letters' feet, the little tails and hooks where joins meet the letters are cut off, and the joins are rounded off more, so a word is joined by one flowing line (Chief: "it should still be connected, and much smoother than it is. when i say smooth, i dont mean how bold it is"); Vascaro Standard halfway between Smooth and Rough in smoothness ("standard should be halfway between smooth and rough"); Rough keeps its ragged edge. One script, build_vascaro.py, now builds all three (make_smooth.py removed).
1.400 (2026-12-08, later): Vascaro Smooth added (Chief: "make a Vascaro Smooth where none of the letter connects or edges are jagged"): Standard's clean 1.300 strokes with no joins, the new r, every glyph spaced with one even gap along the slant (90), no pair kerning.
1.400 (2026-12-08): every letter connects, capitals and lowercase alike (Chief: "all letters connect, no matter if lowercase or uppercase. numbers and symbols dont need to follow that rule"): each letter has a lead-in from its left edge and a lead-out to its right edge, meeting the next letter's at one join height; letters spaced by their joins, figures and symbols by an even gap along the slant; the base font's kerning removed ("fix kerning on both Vascaros"); new lowercase r, a stem with an arm (the old looped r read as v or u; "fix the lowercase R"). Both fonts made together by connect.py (Rough's joins roughened, Standard's clean).
1.300 (2026-12-08): Vascaro Standard added, solid glyphs: each Rough glyph's pen path traced and drawn again with one even round pen (half width 37), cracks and ragged edges gone, dots kept round; the old font renamed Vascaro Rough (Chief: "make a new version of Vascaro: Vascaro Standard. this version has solid glyphs. old version is now called Vascaro Rough").
1.200 (2026-12-08): figures lined up on screen (Chief: "fix Vascaro numbers not lining up"): the base font's hinting was pulling the moved figures off the lines when rendered (a 4 or 7 dropped below the baseline), so the font is now unhinted; figures spaced evenly along the italic slant (80-unit gap). Made by line_up.py.
1.100 (2026-12-08): glyphs lined up (Chief: "fix vascaro glyphs not lining up"): figures on the baseline and at the cap height, B C D down to the baseline, ascenders b d f h l at one height, i/j dots level, k fitted to the x-height, descenders at one depth; OS/2 heights corrected. Widths and spacing unchanged. Made from 1.000 by line_up.py.
1.000 (2026-12-08): renamed from Erratic Cursive Even and licensed CC BY 4.0 (Chief 2026-12-08: "rename to Vascaro, it is CC-BY if the erratic cursive license allows that").
1.600 (2026-12-19) licensed under NiteLicense 1.3, NiteCorp, LLC (Chief: "our fonts, nitecorpassets, fontkit, now use NiteLicense 1.3";
  "bump to next first decimal"); was CC BY 4.0. License, name table and version only; every glyph unchanged.
