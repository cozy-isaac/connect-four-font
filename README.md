# Connect Four in a font

A font that plays Connect Four using nothing but OpenType substitution rules. Type into a plain text box and the font draws the board and its reply. The demo page has no JavaScript.

**[Play it in your browser](https://cozy-isaac.github.io/connect-four-font/)**

[![A Connect Four board drawn by the font, with four yellow discs in a column and the words: the font wins](docs/preview.png)](https://cozy-isaac.github.io/connect-four-font/)

Type `four`, then column numbers: `four 4 3 5`. You go first. With the font feature `ss01` on, numbers alone start a game; the demo page uses that.

Tested in Chrome only. Safari uses a different text shaper and may not work.

## Build

```
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
make          # builds the font and copies it into docs/
make test     # checks it against a separate engine (needs a C++ compiler)
make serve    # http://localhost:8000
```

`docs/` is the website. To host it on GitHub Pages, set Pages to deploy from the `docs` folder of the main branch.

## How it works

The text run is the memory: `four` expands into 42 hidden glyphs, one per square. For each move you type, the font lays out 49 copies of the board (its 7 moves times your 7 replies), plays them all, adds each one up into a single number, then takes the minimum over your replies and the maximum over its own.

The scores come from a small table trained on about 39,000 positions solved by perfect play. Replies to your first four moves come from a solved opening book.

| Opponent (moves first) | Font wins | Draws | Font losses |
|---|---|---|---|
| 4-move search | 252 | 19 | 29 |
| 8-move search | 206 | 35 | 59 |
| 10-move search | 179 | 24 | 97 |

<!--more-->
## More fonts like this
- [Garden.ttf](https://cozy-isaac.github.io/garden-font/): turns writing into a garden
- [Othello.ttf](https://cozy-isaac.github.io/othello-font/): plays Othello
- [Minesweeper.ttf](https://cozy-isaac.github.io/minesweeper-font/): turns words into minefields
- [Life.ttf](https://cozy-isaac.github.io/life-font/): brings your words to life
- [Chess.ttf](https://cozy-isaac.github.io/chess-font/): plays chess, as well as you like
- [Broadside.ttf](https://cozy-isaac.github.io/broadside-font/): sinks battleships
<!--/more-->

## License and credits

The code is under the [MIT License](LICENSE). The fonts it builds on keep their own licenses.

Letter outlines are adapted from the DejaVu fonts; see `third_party/dejavu/LICENSE.txt`. The demo page's text is set in Rubik, under the SIL Open Font License; see `docs/Rubik-OFL.txt`. Inspired by [Shellvetica](https://eieio.games/shellvetica/) and [Geist Mono Highlight](https://geist-mono-highlight.vercel.app/).
