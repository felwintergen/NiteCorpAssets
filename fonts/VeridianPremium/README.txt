Veridian Premium 1.701 (Regular, Bold)
Modified by NiteCorp, LLC from Kelvinch 3.5 (Paul James Miller)

LICENSE
  Veridian Premium is licensed under the SIL Open Font License, Version 1.1 (SIL OFL 1.1). It is not under NiteLicense.
  Full text: OFL.txt in this zip.
  Copyright (c) 2015, Paul James Miller, with Reserved Font Name Kelvinch; modifications copyright (c) 2026 NiteCorp, LLC.
  Embedding allowed: the font files are marked Installable (OS/2 fsType 0), and the SIL Open Font License allows embedding them
  in documents and software and bundling them with software. Every copy of the font carries OFL.txt; it may not be sold on its own.

FILES
  VeridianPremium-Regular.ttf             Veridian Premium Regular
  VeridianPremium-Bold.ttf                Veridian Premium Bold
  VeridianPremium-family-specimen-min.png specimen sheet (half size)
  OFL.txt                                 SIL Open Font License 1.1, full text, with the copyright notice
  centre_hyphen.py, cyrillic_kern.py, no_st.py, r_fi.py   the scripts that made the changes below (Python 3, fontTools)
  make_specimen.py                        the specimen script

ABOUT
  A modified version of Kelvinch 3.5 by Paul James Miller:
  - lining figures: every figure (0-9) stands on the baseline and reaches the cap height, equal widths;
  - even strokes (1.1): no stroke thinner than about 0.64 x the stem (bowls, joins, bars, curves filled out, e.g. the bottom
    of P's bowl); serifs, stroke tips and terminals left as drawn. Applies to the basic Latin glyphs; accented letters follow.
  - round dots (1.2): a round full stop and comma instead of the diamonds; colon, semicolon, i and j use them.
  - even figures (1.3): the figures 0 and 2-9 get the even strokes too (1 keeps its serifs like the letters).
  - name table (1.301): copyright line in the OFL wording (no "All rights reserved"), designer spelled "Paul James Miller".
  - centred hyphen (1.400): the hyphen sits at the middle of the capitals (was at lower-case height), same shape, width and
    spacing (no extra space); glyphs built from the hyphen (= +- and the bars of D-stroke, yen ...) keep the old one (centre_hyphen.py).
  - Russian kerning (1.500): every pair of the 66 Russian letters (А-Я, а-я, Ё, ё) kerned to one even gap (the median of all
    pairs, so the overall spacing stays as drawn), none closer than the rest; they had no kerning before (cyrillic_kern.py). Latin
    kerning unchanged. Chief 2026-12-08: "veridian premium russian: standardize the kerning".
  - no s-t ligature (1.600): "st" sets as a plain s and t; the looped s-t ligature (U+FB06) is no longer used by default (it can
    still be typed). The 1.500 font with the ligature is kept as Veridian Modified. Chief 2026-12-09: "fix
    veridian premium ST, keep the old version as "Veridian Modified"" (no_st.py).
  - round r and dotted fi (1.700): the r's arm ended in a sharp downward point (a claw); it now ends in a round ball (accented
    r follow). The fi and ffi ligatures (whose i had no dot) are no longer used by default, so "fi" sets as f and a dotted i
    (Chief 2026-12-09: "fix lowercase r in Veridian fonts", "fix Veridian fonts lowercass "fi" not showing the dot on the i";
    r_fi.py). Preview: make_specimen.py.
  - r reverted (1.701): the r is the font's own again, as before 1.700 (Chief: "revert the r changes"); the dotted fi stays.
  Renamed because "Kelvinch" is a Reserved Font Name.
  Used for: the Linette LPN-25 and TOK-9 engravings (Veridian Police).
