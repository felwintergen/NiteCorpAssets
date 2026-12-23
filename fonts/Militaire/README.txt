MILITAIRE 4.3  -  Veridian Police stencil font (NiteCorp)

LICENSE
  Militaire, Militaire Pro, Militaire Midline and Militaire Retro are licensed under NiteLicense 1.3 (NiteCorp, LLC; CC BY 4.0 until 2026-12-19).
  Full text: LICENSE.txt in this zip, or https://github.com/felwintergen/NiteCorpAssets/blob/main/LICENSE.txt
  Attribution: NiteCorp, LLC. When you use or share the font, credit it like this:
    Militaire font by NiteCorp, LLC. All rights reserved. (NiteLicense 1.3)
  If you change it, say so. The base font, Operation Napalm by GGBot, is CC0 1.0 and needs no credit (credited anyway).


Files
  Militaire-Midline.ttf     Militaire Midline (was Militaire Standard): the stencil font, hand-cut figures: 0 and 1 blocky, 2-9 in the base font's strokes, each with the line cut through
  Militaire-Retro.ttf       the same font with every figure blocky like the 0 (straight sides, chamfered corners), each with the line cut through
  Militaire.ttf             Militaire, the main font (was Militaire United): Militaire Midline with no stencil cut at all (letters and figures closed); same shapes, weight, size and spacing
                            All three: 121 glyphs ( A-Z 0-9 . , - : ; / ' " ! ? ( ) [ ] < > | + = _ * # $ % & and space; { } @ ^ and ~ are icons (see below); beyond the keyboard (icons share one blocky style: octagon rings, flat ends, faceted curves, one stroke weight): x . o No. radiation, radiation inverted (private-use U+E000: type E000 then Alt+X in Word), biohazard (traced from a supplied reference sign) 4 arrows cross; lowercase maps to caps, there is no lowercase design; also: yen lira won, degree C and F, copyright registered trademark, circled i, no sign, skull, anchor, caduceus, bolt, plane, envelope, pencil, comet, check, X mark, pointing hands, circled star, pentagram, pinwheel star, fleur-de-lis, crosshair, crossed swords, double !, regulus crown, hammer and sickle; U+1D4E is a small tick for the flanked ! mark; variation selectors FE0E/FE0F draw nothing)
  Militaire-Pro.ttf         Militaire with an open 0: no line through the 0 (the 0 then looks like the O); every other glyph, width and
                            spacing the same (was Militaire United Plain, then Militaire Plain; named Militaire Pro by Chief 2026-12-19)
  Militaire-specimen.png   the one preview picture: the specimens of Militaire, Militaire Midline and Militaire Retro stacked (full set, real label lines on label colours, size ramp)
  source/make_militaire_font.py   generator (MILITAIRE_VARIANT=midline|retro|main python3 make_militaire_font.py [out.ttf]; needs numpy, scipy, scikit-image, opencv, pillow, fonttools)
  source/smooth_militaire.py   4.0 smoothing (python3 smooth_militaire.py rough.ttf out.ttf "Militaire Midline" 4.0)
  source/align_lines.py   4.1 / Rough 3.3 line-up (python3 align_lines.py font.ttf [out.ttf] [version])
  source/make_pro_zero.py     makes Militaire Pro from Militaire (python3 make_pro_zero.py Militaire.ttf Militaire-Pro.ttf)
  source/fix_d.py   3.2 D fix, run on each generator build (python3 fix_d.py font.ttf)
  source/make_militaire_preview.py   the one preview picture (python3 make_militaire_preview.py BarlowCondensed-Bold.ttf)
  source/make_militaire_specimen.py   specimen sheet (python3 make_militaire_specimen.py font.ttf out.png BarlowCondensed-Bold.ttf; small print in Barlow Condensed, SIL OFL)
  source/base/             Operation Napalm (GGBot, CC0 1.0) and its info file

Stencil-break system (3.0)
  Every letter and digit is cut the same way: ONE horizontal cut through the middle (CUT_Y = 700, SLIT = 150, about 115 after
  thickening), in from the left and right sides. A lone stem or diagonal is cut right through. Bars wider than BAR_MAX
  (crossbars of A E F H 4 ...) are never cut; only the strokes beside a bar are cut.
  The 0 is a blocky, square-cornered zero (chamfered corners, straight sides) with a diagonal slash and the usual middle cut. 3, 1 and $ are blocky too; the S is the standard Napalm-style letter like the rest. The inverted radiation (octagon with the trefoil knocked out) is the ~ key, also U+E000.
  Symbols (. , - : ; / ' " ! ? ( ) [ ] < > | + = _ * # % and the stars) get no cuts; $ & and No. get the same middle cut as the letters; % & are drawn from scratch (round dots), but the same stroke weight as the letters and sit on the same lines
  (baseline, cap line, middle line). Parentheses are 10% smaller, the asterisk 20% smaller; [ ] and | are the same height as the parentheses.
  { types a solid star and } an outline star (also reachable as U+2605 / U+2606). The double quote's right mark is a copy of its left mark.
  Typographic single/double quotes (U+2018/2019/201C/201D) use the plain ' and " marks.
  @ types a warning triangle and ^ a solid triangle (also U+26A0 / U+25B2). # $ % & come from the base font (the & is healed like the letters).
  Beyond the keyboard (type or paste the character): × U+00D7, • U+2022, ° U+00B0, № U+2116, ☢ U+2622, ☣ U+2623,
  ← ↑ → ↓ U+2190-2193, ✚ U+271A. The bullet and the degree sign are drawn circles of the same height (440). Everything here is uncut.
  The stars, triangles, radiation, biohazard, arrows, circles and cross are drawn in the generator from scratch (original shapes); x and No. come from the base.
  The base font's own breaks (vertical gaps in B D P R O Q 0 6 8 9) are closed first. The base A is two loose strokes, so the A is redrawn closed.

Provenance
  Based on Operation Napalm by GGBot (https://ggbot.net), licence CC0 1.0 (stated in the font's own name table and info.txt).
  Changes: heavier strokes, brought to the same weight on every letter and digit (per-glyph dilation); every glyph on the same baseline and cap line (0..1400); the stencil-break system above; A redrawn; S 3 1 $ and the 0 redrawn blocky (straight sides, flat ends, chamfered corners); biohazard remade; 27 new symbols; longer flag drawn on the 1; new per-glyph spacing; 56 kerning pairs.
  CorpGrid v1.1 (the earlier from-scratch font) is a separate font and is unchanged.

History
  v1.0  heavier strokes, narrowed vertical bridge gaps
  v1.1  breaks redrawn as side slits, but only on B D P R O Q 0 6 8 9
  v1.2  the same side cuts on every letter and digit, A redrawn
  v1.3  one thicker cut through the middle of every letter and digit (was two thin cuts); bars kept whole
  v1.4  N-Z brought in line with A-M: same stroke weight, same baseline and cap line on every letter and digit, cuts all the same thickness and height
        ( ) 10% and * 20% smaller; " right mark matches the left; added ; [ ] < > | and stars on { }
  1.5 (later)  added # $ % & ; [ ] < > |, stars on { }, @ = warning triangle, ^ = solid triangle, and x bullet degree No. radiation biohazard arrows cross
  1.5 (refined)  new symbols refined: stars redrawn (solid and outline, even ring), heavy cross redrawn centred, same weight and lines as the letters
  1.5 (refined 2)  % redrawn with round dots clear of the bar; & redrawn with clean strokes; $ & No. now get the middle cut like the letters

- U+1D4E (turned i: stem over dot) is centred when alone; next to a "!" it switches to the raised form U+E001 (OpenType calt). ! ? % and the money symbols carry the same middle cut as the letters.

- New: flame (U+1F525), cent, euro, plus-minus; the ` key types a down triangle (also U+25BC); the diamond is U+25C6 (the \ key is a real backslash since 2026-11-11); U+00A3 is the pound sign. The hammer and sickle is traced from ref/hammer-sickle-ref.png.

- ( ) [ ] | < > now carry the middle cut like the letters; 8 and 9 (and $) have stencil notches at the cut height.
  3.0  all icons and symbols moved to Beyond The Keyboard; hammer and sickle and biohazard traced from references; flame, cent, euro, plus-minus; ` and \ keys; stencil cuts on ! ? % ( ) [ ] | < > and money symbols; notches on 8 9 $

- Spacing: every pair of glyphs keeps at least 90 units between the closest points (nothing touches); V W Y T X A and / got slightly wider side bearings and the tuned kerning pairs were adjusted to keep their spacing.
- Equal size: every icon and pictogram is scaled so its larger side is 1400 (the cap height) and centred on the cap line, with the stroke weight unchanged. Tall icons are 1400 tall; wide ones (arrows, envelope, hands, triangles) are 1400 wide. Mid-height marks (+ - = * < > x +/- euro) and punctuation keep their own size.
- R, (c) and (R): the R keeps its bowl closed; its bowl sits just over the line and the line runs clean across the stem and leg at the same height as every other letter (no notches). The C and R inside (c) and (R) are the same letters at close to full weight (130 vs 157) with the full-width cut, and both rings are full size (1400).
- Level cuts: every letter and digit is cut at the same height, 642..757 (the R's line used to sit lower). E, F, H, P: their middle bar (the P's bowl bottom) used to cross the line, so the line cut only the stems. The bar now sits just over the line and the line runs clean through the whole letter like the others (both fonts).
- Two fonts (Chief, 2026-11-11): Militaire Standard (the hand-cut figures) and Militaire Retro (blocky figures). Letters, symbols and icons are the same in both; build either with MILITAIRE_VARIANT=standard|retro.
- Standard figures refined: the 0 is the base font's hand-cut oval with a slash (no longer the blocky box); 0 3 8 are opened at the cut line, so their middle bars and curves stay whole on each side of the line; the 6 is a C-shaped hook (its end visible) over a whole round bowl under the line, and the 9 is the 6 turned half a turn; 5 and 7 get the same clean line. Retro is unchanged.
- / has the stencil line through it like the letters, and \ is a real backslash: the same glyph mirrored (both fonts). The diamond (U+25C6) is its own glyph; 121 glyphs.
- Retro digits: all ten are blocky like the 0 (straight sides, flat ends, chamfered corners, one stroke weight), drawn in the 0's box, with one clean line cut straight through at the cut height. Middle bars sit beside the line so each half keeps a clear shape (8 is two boxes, 2 a reversed C over an L, 5 a C over a J). The line also runs clean through W, M and the 0's slash.
- Marks sit where fonts normally put them: ( ) [ ] | reach -160..1560 (the same distance below the baseline and above the cap line), the * hangs from the cap line, _ sits under the baseline.
- Cuts go clean through: the middle cut runs the full width of the glyph on R (so the bowl is split from the bar and leg, like P) and on the symbols # & $ ! ? % ( ) [ ] | < > and the currency marks. Bars of H E B P A 8 stay whole.
- Clean line on B K N (Chief, 2026-11-12): their halves are opened at the cut line like 0 3 8, so every letter and digit shows the same empty band at the same height; nothing bridges the line.
- Larger (Chief, 2026-11-12): the em is now 1750 units (was 2048) with the cap still 1400, so caps are 0.80 em and the font sets about 17% larger at the same point size. Line metrics: ascent 1600, descent -400, no line gap. CorpGrid uses the same standard.
- In use: the ADI flash grenade and tear gas label textures (Veridian Police) are set in Militaire Standard (named Militaire Midline since 4.2).
- Digits like the letters (Chief, 2026-11-12, Standard): 1 2 4 5 7 are now opened at the cut line like 0 3 8 and B K N (they used to be sliced, which nicked the 4's crossbar and the curves of 2 and 5). Every digit has the same clean line; 6 and 9 keep their hook-and-bowl build.
- 3.1 (Chief, 2026-11-23): sharper, cleaner outlines: the outline is traced finer and written as smooth TrueType curves (corners stay sharp
  points, straight runs stay straight), so curves no longer show facets when set large; every glyph stays within about 8 units of 3.0
  (out of 1750). Files grow by about 4 KB. Same in Standard and Retro.
- 3.1: Militaire United (Chief, 2026-11-23, "make new uncut version of militaire", named United): Militaire Standard with no stencil cut
  (the base font's own breaks still closed); drawn icons with a gap in their own design keep it. Used for the ADI "ASHFIELD DEFENSE / INC."
  line on the flash grenade, tear gas and pepper spray labels. Name not yet checked against existing fonts.
- Specimens remade for 3.1 (all three) with source/make_militaire_specimen.py.
- 3.2 (Chief, 2026-12-07): the D narrowed to the O's width and its right stem made straight (outer and inner edge), in all three
  fonts. Run source/fix_d.py on each build from the generator. The specimens still show the 3.1 D (Barlow Condensed was not at hand
  to remake them).
- 4.0 (Chief, 2026-12-07, "fix any rough uneven edges in all of the fonts", "keep the old versions as rough versions"): the letters,
  figures and base-font symbols of all three fonts have clean edges. Sharp corners are kept; nearly straight edges become true straight
  lines (upright and level ones exactly so); curves are smoothed. Two passes of source/smooth_militaire.py on the 3.2 fonts. Drawn icons
  are unchanged; widths, spacing and kerning are unchanged. The 3.2 fonts are kept as Militaire Standard Rough, Retro Rough and United
  Rough. The specimens still show 3.1 (Barlow Condensed was not at hand to remake them).
- 4.1, Rough 3.3 (Chief, 2026-12-07, "all 6 militaire fonts, make sure all letters line up on bottom and top"): every letter A-Z and
  figure 0-9 in all six fonts sits exactly on the baseline (0) and reaches exactly the cap line (1400). The smoothing (4.0) had left
  letters up to 35 units short; the Rough fonts were off by 1-2. Each glyph is stretched in two halves around the middle of the cut
  (700) so the stencil cut stays level. source/align_lines.py.
- 4.1: Militaire United Plain (Chief 2026-12-18: "make a new type of that font without the line through the 0"): Militaire United with its slash
  taken out of the 0; the counter is the old one's own curve, evened left to right. Nothing else changed; the other fonts are unchanged. First
  used for the pistol slide engravings (Warden 40, Sutton48). Web search 2026-12-18: no font of this name found.
- 4.2 (Chief, 2026-12-18): renamed. Militaire United is now the main font, Militaire (Militaire.ttf), and Militaire Standard is now
  Militaire Midline (Militaire-Midline.ttf) (Chief: "Militaire Uniform is now the standard Militaire", "what was the standard Militaire
  becomes Militaire Recon", then "Militaire Midline": Recon and Militia are names of existing fonts). Militaire Retro keeps its name.
  The three Rough fonts are retired (Chief: "rough militaires get retired"); they are no longer in the repo. Names only: the letters,
  spacing and kerning are unchanged. Generator variants are now MILITAIRE_VARIANT=midline|retro|main. Preview remade with
  make_militaire_preview.py (small print in Liberation Sans Narrow Bold, SIL OFL, because Barlow Condensed was not at hand).
  Militaire United Plain is renamed Militaire Plain (Militaire-Plain.ttf) with the others.
  Then (Chief 2026-12-19: "pro") Militaire Plain is named Militaire Pro (Militaire-Pro.ttf, MilitairePro-Regular). Name only, glyphs
  unchanged, still 4.2; the old Plain file was quarantined, then deleted at Chief's request (2026-12-22).
4.3 (2026-12-19) licensed under NiteLicense 1.3, NiteCorp, LLC (Chief: "our fonts, nitecorpassets, fontkit, now use NiteLicense 1.3";
  "bump to next first decimal"); was CC BY 4.0. License, name table and version only; every glyph unchanged.
