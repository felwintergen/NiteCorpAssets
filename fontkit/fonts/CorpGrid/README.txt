CorpGrid 1.4 (formerly VP Stencil)
Product of NiteCorp, LLC

LICENSE
  CorpGrid is licensed under the Creative Commons Attribution 4.0 International License (CC BY 4.0).
  Full text: LICENSE.txt in this zip, or https://creativecommons.org/licenses/by/4.0/
  Attribution: NiteCorp, LLC. When you use or share the font, credit it like this:
    CorpGrid font by NiteCorp, LLC, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
  If you change it, say so.

FILES
  CorpGrid.ttf                 the font (TrueType, 53 glyphs)
  CorpGrid-specimen.png        specimen sheet
  LICENSE.txt                  CC BY 4.0 legal code
  source/make_corpgrid_font.py the script that builds the font (Python 3, fontTools)

ABOUT
  An original hand-cut military stencil caps font for equipment markings in Veridian Police, drawn from scratch
  (no third-party outlines). A-Z, 0-9 and . , - : / ' " ! ? ( ) + = _ *; lowercase types as caps.
  Same size and spacing standard as Militaire: UPM 1750, cap height 1400 (0.80 em), every letter and digit on 0..1400,
  the same line metrics, side bearings and word space, and at least 90 units between any two glyphs.
  Marks sit on exact lines, as in Militaire: . : ! ? / on the baseline, quotes and * hang from the cap line, ( ) reach -160..1560, _ sits under the baseline.

CHANGES
  1.4 (2026-12-12): embedding allowed (OS/2 fsType 0). 1.3 had fsType 4 (Preview & Print) by mistake: the build script never set it, so fontTools'
      default went in. No change to the letters (Chief 2026-12-12: "fix that").
