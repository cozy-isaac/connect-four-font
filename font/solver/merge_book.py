"""Mirror the solved openings and write ../book.json (for the font) and book.txt (for the C++ tools)."""
import json, sys
B = {}
for f in sys.argv[1:]:
    for l in open(f):
        k, r = l.split(); B[k] = int(r)
for k, r in list(B.items()):
    B.setdefault("".join(str(8 - int(c)) for c in k), 6 - r)
json.dump(B, open("../book.json", "w"))
open("book.txt", "w").write("".join("%s %d\n" % x for x in B.items()))
print(len(B), "positions")
