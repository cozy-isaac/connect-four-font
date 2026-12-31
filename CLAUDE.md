# Connect Four in a font

A font that plays through OpenType GSUB rules, plus the demo page in `docs/`. See README.md for the commands. This folder is its own git repo and must work without anything outside it.

## Layout
- `font/four.py`: the game and search, written as lookups. `font/otlib.py`: the assembler that turns rules into GSUB/GDEF bytes. `font/build.py`: outlines, colors, and saving the font.
- `font/table.txt` (learned scores) and `font/book.json` (openings) are inputs to the font. `font/solver/` made them.
- `docs/`: static site for GitHub Pages. `Four.woff2` there is a build output that is committed on purpose. `Rubik.woff2` is the page's text font, hosted here so that the page loads nothing from other sites. `preview.png` (1200×630) is the link preview and README picture: the game `4435526` drawn with the font. Its address in the page's `og:image` tag must be a full URL.

## Rules for changes
- "How this works" on the page gives exact figures (steps, rules, symbols, file size). Check them again after changing the rules.
- Keep the demo page free of JavaScript. That is the point of it.
- After changing the font, run `make test`. Boards must match the reference exactly; there is no acceptable mismatch rate.
- If the Connect Four search or scoring changes, change `solver/eng.h` and `four.py` together, or the check means nothing.
- `glyphs.pkl` maps glyph ids to names for the checkers. It is rewritten by each build, so check only the font you just built.
- `make` runs `tools/stamp.py`, which puts the font's fingerprint in its address on the page. Without it, browsers keep showing the old font after a change. Copy the font into `docs/` with `make`, not by hand.
- The focused and unfocused states of the board are plain CSS on the page (`:focus-within`, `:placeholder-shown`), not part of the font.
- The text box must start empty, with the empty board as its placeholder. With text already in it, tabbing in or clicking the left edge puts the cursor before that text and moves are lost. The textarea also ignores clicks (`pointer-events:none`) so that its label focuses it and the cursor stays put.
- The 49 boards in "How this works" come from a real decision. Redraw them with `make figure` if the engine changes.
- "Start over" is a plain HTML reset button (`<button type="reset">` in the form around the board). It needs no script. Focus moves to the button, so the board goes back to "Click to play"; that is expected.
- Before finishing a change, type into the real page in Chrome (`tools/try_page.py`). Shaping can be right in HarfBuzz and still wrong in a browser while typing.

## How the rules work
- Almost everything is GSUB type 8 (reverse chaining single substitution). It is contextual, works in place from right to left, and so can ripple a signal leftward in one pass.
- Working glyphs are all class "mark" in GDEF, so a lookup can use a mark filtering set to see only some of them.
- Fonts cannot loop. The same lookups are listed once per move in the LookupList but stored once, so each extra move costs little space.
- Connect Four gives every square's glyph its own position. Rules can then restrict columns and edges by glyph identity, with no border cells. Chess does not do this and is far more expensive. Use the Connect Four approach for new games.

## HarfBuzz limits (read from the 15.0.0 source; measured with uharfbuzz 0.57.0)
- A table is rejected past 16,384 subtable visits, counting shared lookups every time they are listed. `build.py` prints `visits`. Connect Four uses about 10,300; chess is almost at the limit, which is why it stops at 33 moves.
- Table checking also has a byte budget of 64 times the table's size. Shared lookups can exceed it, so the build appends zero padding, which costs almost nothing in WOFF2. A font over either limit fails silently: the text just shows as plain letters.
- Shaping has a budget of max(65,536, 4,096 per character) operations. A contextual match is charged its span in glyphs, but spans over 255 are free. `rev()` pads lookahead to 256 with match-anything coverage, and PAD glyphs after the board keep something there to match.
- Never add that padding to type 6 lookups. HarfBuzz tests lookahead before backtrack there, so every failed match pays for it.
- Free spans also skip the "unsafe to break" flags. Chrome uses those to reuse old shaping while you type, and shows a stale mix without them. The last lookup in each `build.py` touches every neighboring pair to set them. Keep it last.
- `optional("ss01")` in `otlib.py` wraps lookups in a feature that is off by default.
- Every keystroke replays the whole game, so time per move adds up.
