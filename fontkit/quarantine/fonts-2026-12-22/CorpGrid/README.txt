CorpGrid 1.7 (formerly VP Stencil): CorpGrid (joined) and CorpGrid Grunt (stencil)
Product of NiteCorp, LLC

LICENSE
  CorpGrid is licensed under NiteLicense 1.3 (NiteCorp, LLC; CC BY 4.0 until 2026-12-19).
  Full text: LICENSE.txt in this zip, or https://github.com/felwintergen/NiteCorpAssets/blob/main/LICENSE.txt
  Attribution: NiteCorp, LLC. When you use or share the font, credit it like this:
    CorpGrid font by NiteCorp, LLC. All rights reserved. (NiteLicense 1.3)
  If you change it, say so.

FILES
  CorpGrid.ttf                 CorpGrid, the main font: every letter joined, no stencil bridges (TrueType, 53 glyphs)
  CorpGrid-Grunt.ttf           CorpGrid Grunt: the stencil, a duct-taped look (TrueType, 53 glyphs)
  CorpGrid-specimen.png        specimen sheet (CorpGrid)
  CorpGrid-Grunt-specimen.png  specimen sheet (CorpGrid Grunt)
  LICENSE.txt                  NiteLicense 1.3, full text
  source/make_corpgrid_font.py the script that builds the fonts (Python 3, fontTools; CORPGRID_GRUNT=1 builds CorpGrid Grunt)
  source/make_corpgrid_specimen.py the script that draws both specimen sheets

ABOUT
  CorpGrid Grunt's look: duct-taped (Chief 2026-12-18), strips of tape laid edge to edge.
  An original hand-cut military stencil caps font for equipment markings in Veridian Police, drawn from scratch
  (no third-party outlines). A-Z, 0-9 and . , - : / ' " ! ? ( ) + = _ *; lowercase types as caps.
  Same size and spacing standard as Militaire: UPM 1750, cap height 1400 (0.80 em), every letter and digit on 0..1400,
  the same line metrics, side bearings and word space, and at least 90 units between any two glyphs.
  Marks sit on exact lines, as in Militaire: . : ! ? / on the baseline, quotes and * hang from the cap line, ( ) reach -160..1560, _ sits under the baseline.

CHANGES
  1.6 (2026-12-18): renamed (Chief 2026-12-18: "corpgrid gets same rename logic with standard becoming CorpGrid Grunt"): the joined style (was
      CorpGrid Solid) is now the main font, CorpGrid; the stencil (was CorpGrid) is now CorpGrid Grunt, "a duct-taped look". Names only: the
      letters, spacing and kerning are unchanged. Both specimen sheets redrawn with make_corpgrid_specimen.py; the old ones are no longer in the repo.
  1.5 (2026-12-14): new style CorpGrid Solid: every letter and figure joined into one piece, no stencil bridges (marks such as ! ? : = keep their dots and bars) (the stencil's 50-unit
      gaps closed; corner cuts kept clean; 8 has one middle bar). Same sizes, spacing and kerning as CorpGrid. The stencil CorpGrid is unchanged
      apart from the version number (Chief 2026-12-14: "fix unconnected letters in corpgrid, make it a new version" / "join every letter, only as a
      separate version").
  1.4 (2026-12-12): embedding allowed (OS/2 fsType 0). 1.3 had fsType 4 (Preview & Print) by mistake: the build script never set it, so fontTools'
      default went in. No change to the letters (Chief 2026-12-12: "fix that").
1.7 (2026-12-19) licensed under NiteLicense 1.3, NiteCorp, LLC (Chief: "our fonts, nitecorpassets, fontkit, now use NiteLicense 1.3";
  "bump to next first decimal"); was CC BY 4.0. License, name table and version only; every glyph unchanged.
