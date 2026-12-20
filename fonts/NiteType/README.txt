NiteType - an original one-weight serif font drawn from scratch by NiteCorp, LLC. No outside font data.

NiteType (1.800)           NiteType-Regular.ttf   every line one even weight of 98, measured square to the line (weight class 700)
NiteType True (1.800)   NiteType-True.ttf   Regular with a plain one-storey a (a round bowl and an upright stem)
NiteType Plain (1.800)  NiteType-Plain.ttf  the same as Regular with no beak tails (C E F G L T Z z 2 5 7 end plain)

Made from NiteLetter Bold 4.000 (Chief 2026-12-08: "niteletter bold: becomes it's own new font, NiteType"); the outlines are the
same as NiteLetter Bold 4.000. NiteLetter Bold itself was then redrawn closer to NiteLetter Legacy (NiteLetter 5.000).
Built from the NiteLetter drawing (source: fonts repo NiteLetter/source/, buildall.sh, NC_STYLE=regular). UPM 1000, cap height 700,
x-height 480; A-Z, a-z, 0-9, all of printable ASCII and × … • ° ✓ ‹ í (119 glyphs with the space); every pair spaced to the same 44-unit gap;
the TM and copyright sign are small raised marks 8 units after the letter before them. Embedding allowed (fsType 0).
License: NiteLicense 1.3 (LICENSE.txt; CC BY 4.0 until 2026-12-19). Name check 2026-12-08 (web search): no font or trademark named NiteType found; nearest
names are Niteweit (TypeArt Foundry) and Nightype Script (a script font).

1.100 (Chief 2026-12-08: "fix nitetype lowercases, numbers, symbols as well", "do C fix on ... nitetype", "make the @ and (R) symbols better"): ball ends replaced by the strokes' own round ends (a f g r 2 3 6 9 ? and the like: no square corner poking past a ball); s, S and $ end round instead of in beaks; c's top end cut plain; t's foot ends round; k's leg starts inside the arm; 5's bowl no longer pokes left of the upright; C tails reach the cap line and baseline; @ and (R) redrawn as in NiteLetter 5.300.

1.200 (Chief 2026-12-12): NiteType True added (Chief: "make a version without the stylized tails like on the c, for all letters"; name "Uniform", renamed True 2026-12-12 (Chief: "rename uniform to true for all fonts"; "Uniform" is a font trademark of Miller Type Foundry)). Optical kerning on every pair (about 3,700 pairs; "fix issues like in the word jumps"), capitals kerned with the fontkit's auto-kern ("use fontkit, fix kerning for capitals"; open sides counted 70 deep, so A V, T A, L T no longer close up until their serifs pass each other). Letters connect cleanly ("letters not connecting cleanly", "letter connects still have irregular parts"): arches of n m h u and the r's arm leave the stem on a tangent; serifs and bars reach the slanted strokes' edges in A V W X Y K Z k v w x y z 2 4; V W v w points and Y K k joins clean; e's eye open; 5's bowl starts round; z's beaks clearly taller than its bars; & ends in its bar; the @ ring is closed. The NiteCorp .notdef (a box with the font's own "?"). Checked with the fontkit: check, spacing and joins all pass.
1.300 (2026-12-19) licensed under NiteLicense 1.3, NiteCorp, LLC (Chief: "our fonts, nitecorpassets, fontkit, now use NiteLicense 1.3";
  "bump to next first decimal"); was CC BY 4.0. License, name table and version only; every glyph unchanged.
1.400 (2026-12-19, Chief: "make icons for the missing nitetype icons that we need, with fontkit"): seven characters the Veridian Police
  game shows in NiteType text that the font lacked, drawn at the font's one weight of 98 (source: NiteLetter/source/fontgen.py, NC_EXTRA=1):
  × (multiplication sign: "7.62×39mm", "×3" spares), … (ellipsis: "PRESS A KEY…"), • (bullet: hidden passwords), ° (degree: field of view),
  ✓ (check mark: done missions and training steps), ‹ (single left guillemet: "‹ PREV"), í (i acute: the credits). Built with the font's own
  drawing code and added to the 1.300 files with nothing else changed (every old glyph and kerning pair the same; í kerns like the i);
  version set with the fontkit (edit version). Checked with the fontkit: check, spacing and joins pass (‹ keeps two KINK notes like <).
1.500 (2026-12-19, Chief: "nitetype: fix tops/bottoms of letters appearing cut off, upper and lowercase / fix numbers being cut off and not straight"):
  the curves were drawn for NiteLetter Legacy's thin hairline, and stroked at NiteType's single weight they ran past the cap line, x-height,
  baseline or descender, where they were cut off flat. Now each curve is moved in (NC_FIT=1, NiteLetter/source/gen2.py fit_segs) so its
  full-weight edge turns round exactly on the line: S $ & ? 2 3 5 6 9 a f g s { } in both styles (6 and 9 then redrawn upright, below). Every other glyph is unchanged;
  pairs with the fixed glyphs were re-kerned the same way as before (NC_KERN=1), and every other kerning pair is the same. The 1.400
  characters (× … • ° ✓ ‹ í) were carried over with ntextra.py.
  6 and 9 (Chief 2026-12-19: "6 and 9 still crooked", "6 and 9 make them straight with others"): redrawn so they stand upright like the
  0 and 8: the back is the 0's own oval, from the baseline up the side and over the top, with the bowl inside it on the baseline (the 9 is the
  6 turned round). f kerning (Chief 2026-12-19: "fix kerning on f"): every pair with f set by eye to the H H / n n gap at its closest point
  (under the crossbar and the hook), so fo, fe, fa close up under the crossbar and r f, t f, f l, f T no longer crowd; the fontkit's average
  spacing measure flags these f pairs, so they are dismissed in the kit's font.json with Chief's words. Checked with the fontkit: check (0 fail), spacing (0 fail on 3,844 pairs) and joins (0 faults) pass.
1.600 (2026-12-20, Chief: "fix the 4 sticking out on left / make 1 top tail look better / make sure 9 is at the same height as other numbers";
  then "choose 1a, and make sharpness of left side of 4 match. make bottom foot of 1 a bit longer on each side / now on version "1.6" / check
  all numbers are straight and lined up, better kerning"): the 1's flag is a straight stroke at the stem's weight, its end cut square to it
  (option A), and its foot is 30 longer on each side; the 4's bar no longer sticks out left past the diagonal, and its left point is cut
  square to the diagonal like the 1's flag. Every number sits on the baseline and the cap line (0 to 700, the 9 too). Number kerning: the
  fontkit's auto-kern among 0-9, then every number pair opened to at least 70 at its closest point (55 next to . , :), so the feet and bars do
  not crowd (NiteLetter/source/ntdigkern.py); those pairs are dismissed in the kit's font.json with Chief's words. Checked with the fontkit:
  check, spacing and joins pass.
  Number sizes (Chief 2026-12-20: "make number sizes more consistent"): 0 2 3 5 6 7 8 9 redrawn to the same ink width, 510 (they ran from
  470 to 537); stems, bowl sides, serif reaches and round ends keep their widths and the rest takes the change (NiteLetter/source/uniform.py
  install_digits). The 1 stays narrow (408) and the 4 keeps its own drawing (549). The number pairs were kerned again the same way.
1.700 (2026-12-20, Chief: "make the 4 look better on left end", then "A + fix 4 kerning"): the 4's bar now ends with an upright cut where the
  diagonal's edge meets its top (option A; NC_FOUR=a), no point and no slanted cut. Every pair with the 4 kerned by its closest ink (70 after a
  number, 85 before it, 55 / 90 next to . , : ;, letters and signs only ever opened; NiteLetter/source/ntkern4.py). The f, number and 4
  kerning scripts now use the fontkit's own closest-ink measure (ntgap.kit_closer): in 1.600 f1, f4, f9, 24, 6f and Gf touched, now no pair
  does. Checked with the fontkit: check, spacing (0 touching) and joins pass.
1.800 (2026-12-20, Chief: "fix regular nitetype tail on middle line of F, fix G's not looking like a G", then "option GA / fix capital G top
  tail / fix capital Y for both"): the F's middle arm ends square (no beak); the G has a crossbar into the bowl from the top of its stem
  (option A, about two-thirds across) and, in Regular, its top beak now reaches the cap line as on the C; the Y is drawn as one outline, so
  the arms' outer edges run straight into the stem and the V closes in one clean crotch (both styles). F, G and Y pairs kerned again the same
  way. Then (Chief 2026-12-20: "give E the same middle line fix as F / fix capital Y kerning / make y even too", "not lowercase y"): the
  E's middle arm ends square like the F's; the capital Y is even, its stem centred and its two arms and top serifs mirror images; every
  pair with the Y kerned by its closest ink, the fontkit's way (NiteLetter/source/ntkernY.py), so Yo, Ya, Ye, Y. and the like close up
  evenly and none touch. Checked with the fontkit: check, spacing (0 touching) and joins pass.
  Then (Chief 2026-12-20: "fix imperfect edges on curves"): curves are now real curves. The build (NC_SMOOTH=1 in build.py) traces each
  letter at the half-grey line of its smooth render, so near-level and near-upright edges come out straight instead of in one-pixel steps,
  and runs quadratic curves through the traced points of every bowl, arch and round end; corners and long straight edges stay sharp.
  Both styles, every glyph (the extra marks × … • ° ✓ ‹ í redrawn the same way). Shapes, widths and kerning are unchanged. Checked with
  the fontkit: check, spacing (0 touching) and joins pass.
  NiteType Plain added (Chief 2026-12-20: "make a version with a non stylized lowercase a", then "option a for new a, new version is called NiteType Plain"): NiteType Regular with a plain one-storey a (option A: a round bowl like the o's,
  closed by an upright stem with a foot serif, no top hook), made by NC_A=single; every other glyph is Regular's, and its pairs are
  kerned the same way. Checked with the fontkit: check, spacing (0 touching) and joins pass.
  Then (Chief 2026-12-20: "fix bottom tails on j and t", "lowercase"): the j's and the t's bottom tails redrawn, all three styles. The
  stem now turns into the tail on a true quarter circle, so the inside of the bend is round instead of kinked; the t's foot runs level on
  the baseline (it dipped 3 units below it) and lifts into its round end. Widths unchanged; no other glyph changed.
  Then (Chief 2026-12-20: "true and plain get their names swapped"): the no-beak-tail style is now NiteType Plain (NiteType-Plain.ttf) and the one-storey-a style is now NiteType
  True (NiteType-True.ttf). Only the names and file names changed; the drawings are the same. Older history lines above use the old names.
  The specimen footer was moved up so "Made with NiteCorp fontkit." no longer runs over the license line (Chief 2026-12-20: "fix specimen").
