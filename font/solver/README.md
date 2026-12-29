# Where table.txt and book.json came from

Only needed to change how the font plays. Run everything from this folder.

- `c4.h` perfect solver (win/draw/loss). `eng.h` the font's engine in C++; `four.py` must match it.
- `gen.cpp` makes solved training positions: `./gen SEED COUNT out.txt`. Ours are in `positions.txt.gz` (44,349; the shipped table was trained on the first 39,000 or so, so retraining gives slightly different numbers).
- `train.py` fits the scores and saves `w2.npy`. `fit.py` is the shared loader and a simpler first model.
- `export.py` rounds them into the font's table: `python3 export.py w2.npy 100 8 ../table.txt`
- `first_moves.cpp` solves the first replies (about 13 minutes).
- `make_book.cpp` solves replies to the first four moves (about 10 minutes, about 1 GB of memory per run):
  `./make_book 1 4 a.txt` and `./make_book 0 4 b.txt 3`, then `python3 merge_book.py a.txt b.txt`
- `match.cpp` measures strength: `make strength` from the repo's top folder.

Compile with `g++ -std=c++17 -O3 -march=native NAME.cpp -o NAME`.
Changing the table changes which replies the book falls back on in lost positions, so remake the book after retraining.
