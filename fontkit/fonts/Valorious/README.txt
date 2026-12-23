Valorious 1.500
Product of NiteCorp, LLC

LICENSE
  Valorious is licensed under NiteLicense 1.3 (NiteCorp, LLC; CC BY 4.0 until 2026-12-19).
  Full text: LICENSE.txt in this zip, or https://github.com/felwintergen/NiteCorpAssets/blob/main/LICENSE.txt
  Attribution: NiteCorp, LLC. When you use or share the font, credit it like this:
    Valorious font by NiteCorp, LLC. All rights reserved. (NiteLicense 1.3)
  If you change it, say so.

FILES
  Valorious.ttf                       the font (TrueType, 106 glyphs with the space and .notdef)
  Valorious-family-specimen-min.png   specimen sheet (half size)
  LICENSE.txt                         NiteLicense 1.3, full text
  font.json                           the font's build settings
  glyphs.py                           the drawing (Python 3)

ABOUT
  An original badge-style display serif drawn from scratch by NiteCorp, LLC. No outside font data.
  Heavy upright strokes, lighter level strokes, a bracketed wedge serif on every stroke end.
  A-Z, a-z, 0-9, punctuation and symbols (every character of the standard USA keyboard); UPM 1000, cap height 700, x-height 500,
  ascender 740, descender -210. Every letter, figure and full-size symbol sits exactly on its lines (no overshoot); smaller glyphs
  (periods, commas, quotes, dashes, the TM) keep their own place. Every pair of glyphs gets the same 84-unit gap; lowercase pairs are
  then kerned to look as far apart as n n (1.301). Embedding allowed (fsType 0).

CHANGES
1.000 first build; 1.100 one gap for every pair of glyphs; round letters and figures no longer overshoot, the i and j
dots reach the ascender line, the (C) and (R) rings and the % are cap height; 1.200 named Valorious, no change to the letters;
1.201 the .notdef (missing character) is a box with Valorious's own "?" inside (Chief 2026-12-12: "nitecorp notdef symbol should show
a ? in thats fonts style inside the box"), no change to the letters.
1.300 (2026-12-18) every standard USA keyboard character: ^ ` { } ~ added in the same engraved style (Chief: "valorious: add any missing
for entire standard USA keyboard"); every other glyph, width and kern unchanged (checked glyph by glyph against 1.201).
1.301 (2026-12-18) lowercase kerning: every lowercase pair kerned to look as far apart as n n (594 pairs), made on every build from
font.json "auto_kern" (Chief: "fix lowercase valorious kerning"); no outline or width changed.
1.302 (2026-12-18) i j and f g kerned closer by eye (i j -230, f g -160; font.json "kern_pairs"); the j's hook drops 30 lower
(to -240) so it tucks under the i without touching it (Chief: "fix lowercase kerning for valorious between i-j and f-g", "j tail can get
slightly longer if needed to not clip the i"); every other glyph unchanged.
1.303 (2026-12-18) new lowercase s: narrower (345, was 385), lighter spine, smaller end flares, top bowl a little narrower
than the bottom (Chief: "make lowercase s look better"); every other glyph unchanged.
1.304 (2026-12-18) S and s drawn from scratch (Chief: "make both lowercase and uppercase S from scratch", then "make it styled after
the other letters"): one stroke built from the font's own pieces, the top end is the 2's and 3's flared end turned to the right, the
bottom bowl and its end are the 3's and 5's, and the spine is as heavy as the 2's; the small s is the same drawing at x-height. The stroke's edges, not its middle line, meet the top and bottom lines, so nothing
is cut flat (Chief: "fix it being cut off on top and bottom").
Every straight edge is now exactly upright or level (Chief: "make sure all glyphs arent rotated/tilted at all"): C, G, @, { } and the
TM each had an edge a hair (under 1 degree) off, from tracing. The i and j dots were checked: both sit at exactly 608-740.
1.305 (2026-12-19) U: both arms the same weight, the right arm was the thin one (Chief: "fix the U's being uneven size"). S and s:
the bottom half is the top half turned half a turn about the middle, so both bowls and both ends match (Chief: "fix S's being
unevene"); the $ follows the S. Every other glyph unchanged.
1.306 (2026-12-19) S and s drawn again from scratch (Chief: "make them uniform with the other letter style", "make it from
scratch", "smoother", "shaped better"): exact curves written straight into the font, heavy sides, light top and bottom, the
C's upright end and beak, a spine of even weight at a steady slant rolling into round counters, the bottom half the top half
turned. The $ follows the S. Every other glyph unchanged.
1.400 (2026-12-19) licensed under NiteLicense 1.3, NiteCorp, LLC (Chief: "our fonts, nitecorpassets, fontkit, now use NiteLicense 1.3";
  "bump to next first decimal"); was CC BY 4.0. License, name table and version only; every glyph unchanged.
1.500 (2026-12-20) 6 and 9 redrawn on the 0's own oval, so they stand as upright as the 0 and match its width (they leaned before);
  the 5's spine now starts inside its stem, so no corner pokes out under the stem (Chief 2026-12-20: "fix crooked valorious numbers like we did for nitetype"). Every other glyph and every kern unchanged. Then (Chief 2026-12-20: "standardize number sizes", "fix rough curves"): 0 2 3 5 6 7 8 9 are all 500 wide in ink like the 0 (positions moved
  across, stroke weights kept), the 1 and 4 keep their widths; every curve is now written as true curves from a finer drawing (a point
  every 1.5 units on every oval, font.json "smooth", "trace_eps" 0.6), so round letters have no flat facets. Kerning unchanged.
  Then (Chief 2026-12-20: "make a new set of numbers to fix issues", "all new", "fix bumpy curves", "make 5 more like others", "use the
  v1.5 1 and 5"): new 0 2 3 4 7 8, all cut from the 0's oval with its wall weights, every open end a straight cut across the stroke (the 1
  and 5 kept as above); curves smoother still (font.json "straighten_dev" 0.3, "smooth_long" 1000, "smooth_step" 24: no flat patches on
  round letters, evenly spaced curve points). Kerning unchanged.
  Then (Chief 2026-12-20: "fix cut off ends or curves not straight (9, 6, 2)", "straighten out the 3", "make 5 thickness match better",
  "make equal kerning on numbers"): open ends of 2, 3, 6, 9 cut level; 6 and 9 bowls one clean curve; the 3's bowls on one upright centre
  line; the 5's upright heavier (96); every pair of figures kerned to look as far apart as H H, never closer than 80 ink to ink. Then (Chief 2026-12-20: "make 5 more even"): the 5's bowl is one oval band with the 3's walls and level-cut end. Then (Chief 2026-12-20: "6 and 9 straighter", "option C"): the 6's and 9's bowls taller (480, was 440).
