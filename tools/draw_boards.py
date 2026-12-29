"""Redraw the 49-board figure in docs/index.html from a real decision by the engine.
usage: python3 tools/draw_boards.py        (compile font/solver/explain.cpp first)"""
import os, re, subprocess
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MOVES = "44355"
out = subprocess.run(["./explain"], input=MOVES, capture_output=True, text=True, cwd=root + "/font/solver").stdout
head, leaves, board = [x.strip() for x in out.split("|")]
best, leaves = int(head.split()[2]), leaves.split()
def drop(b, c, who):
    p = max(r * 7 + c for r in range(6) if b[r * 7 + c] == ".")
    return b[:p] + who + b[p + 1:]
def discs(b, who): return "".join("M%d %dh0" % (p % 7 * 10 + 5, p // 7 * 10 + 5) for p in range(42) if b[p] == who)
def svg(b, cls=""):
    return '<svg%s viewBox="-2 -2 74 64"><use href="#bd"/><path class="u" d="%s"/><path class="f" d="%s"/></svg>' % (cls and ' class="%s"' % cls, discs(b, "U"), discs(b, "F"))
rows = []
for a in range(7):
    v = [int(x) for x in leaves[a * 7:a * 7 + 7]]; w = v.index(min(v))
    boards = "".join(svg(drop(drop(board, a, "F"), b, "U"), "worst" if b == w else "") for b in range(7))
    res = "You can force a win" if v[w] <= 2 else "%d" % (v[w] - 3)
    rows.append('<div class="row%s"><b>Column %d</b><div class="bs">%s</div><span>%s</span></div>' % (" pick" if a + 1 == best else "", a + 1, boards, res))
strip = "".join('<i class="%s"></i>' % {"U": "u", "F": "f", ".": ""}[c] for c in board)
p = root + "/docs/index.html"; h = open(p).read()
for name, html in (("strip", strip), ("boards", "\n".join(rows))):
    h = re.sub(r"<!--%s-->.*?<!--/%s-->" % (name, name), lambda m: "<!--%s-->%s<!--/%s-->" % (name, html, name), h, flags=re.S)
open(p, "w").write(h); print("picked column", best)
