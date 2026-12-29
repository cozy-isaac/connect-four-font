"""Connect Four as OpenType GSUB rules. You are red and move first; the font is yellow.

Every square's glyph carries its own position, so rules can tell columns and edges apart by
glyph identity alone. For each move the font lays out 49 boards (its 7 moves x your 7 answers),
plays both moves on all of them at once, turns each into one number, then takes min and max.
"""
import json, os
from otlib import *

W, N, S, START_SUM = 7, 42, None, None
TAB = [list(map(int, l.split())) for l in open("table.txt")]
_, S, START_SUM = TAB.pop(0)            # TAB[state][square]: learned weights
POS = range(N)
COL = lambda p: p % 7
DIRS = {1: "h", 7: "v", 8: "d", 6: "a"}   # right, down, down-right, down-left
ORDER = (3, 2, 4, 1, 5, 0, 6)             # preference on ties

# levels a board can score
NL = S + 6
ILL, LOSS, LOSS2, WIN2, WIN1, NEUT = 0, 1, 2, S + 3, S + 4, S + 5
RANK = {ILL: 6, WIN1: 5, NEUT: 4, LOSS: 3, WIN2: 2, LOSS2: 1}     # which verdict overrides which

alloc(".notdef")
CHR = {chr(c): alloc("chr", chr(c)) for c in range(32, 127)}
FIRST = len(G)
M = fam("M", ("E", "P", "U", "UN", "F", "FN", "WU", "WF"), POS)     # the real board
BK = fam("BK", range(4), POS)              # blank search board; bit 0: my column, bit 1: yours
C = fam("C", "EUFAB", range(4), POS)       # A / B: discs just dropped by font / you
X = fam("X", range(3), range(3), POS)      # empty: what completing a line here means to me, to you
YP = fam("YP", range(3), POS)              # you could win here right now
D = fam("D", "mo", POS)                    # disc: mine, other's
MARK = fam("MARK", (ILL, LOSS, LOSS2, WIN2, WIN1, NEUT))
R = fam("R", range(NL))                    # running total
HB = fam("HB", range(7), "LMR")            # board header: which move, place in its group of 7
HS = fam("HS", range(7), "LMR", range(NL))
XM = fam("XM", range(NL))
WC = fam("WC", range(7))                   # the chosen column
HI, HM, PAD, DEL, DONE, START = (alloc(x) for x in ("HI", "HM", "PAD", "DEL", "DONE", "START"))
TN = ("TI", "TV", "TM", "TL", "TUW", "TFW", "TDRAW", "TSTART")
TI, TV, TM, TL, TUW, TFW, TDRAW, TSTART = (alloc(x) for x in TN)
DG = fam("DG", range(7))
FIRSTDG = fam("FIRSTDG", range(7))
BOOK = json.load(open("book.json")) if os.path.exists("book.json") else {}
BOOKN = max(map(len, BOOK), default=0)
KN = {k: alloc("KN", k) for k in sorted(BOOK, key=lambda k: (len(k), BOOK[k], k))}
KROOT = alloc("KROOT")
LAST = len(G)
V = lambda f: set(f.values())
T = {G[t,] for t in TN}
sel = lambda F, *cs: {g for k, g in F.items() if k[0] in cs}

def line_rules(sub_at, disc, empty=None):
    """rules for an empty square that would complete four (or, with `empty`, would be 3 of 4 with room)"""
    out = []
    for d in DIRS:
        for i in range(4):
            for k in ([None] if empty is None else [k for k in range(4) if k != i]):
                if d == 7 and not (i == 0 and k is None or k is not None and {i, k} == {0, 1}): continue
                sub = {}
                for p in POS:
                    ps = [p + (j - i) * d for j in range(4)]
                    if all(0 <= q < N for q in ps) and all(abs(COL(ps[j + 1]) - COL(ps[j])) == (d != 7) for j in range(3)):
                        sub.update(sub_at(p))
                ctx = {(j - i) * d: (empty if j == k else disc) for j in range(4) if j != i}
                out.append(at(sub, ctx))
    return out

def at(sub, ctx):
    lo, hi = min([*ctx, 0]), max([*ctx, 0])
    return Rule(sub, [ctx.get(-i, ALL) for i in range(1, -lo + 1)], [ctx.get(i, ALL) for i in range(1, hi + 1)])

def four_rules(sub_at, disc):
    """flag the first square of four in a row"""
    out = []
    for d in DIRS:
        sub = {}
        for p in POS:
            ps = [p + j * d for j in range(4)]
            if ps[3] < N and all(abs(COL(ps[j + 1]) - COL(ps[j])) == (d != 7) for j in range(3)): sub.update(sub_at(p))
        out.append(at(sub, {d: disc, 2 * d: disc, 3 * d: disc}))
    return out

def resting(sub_at, below, extra=None):
    """squares a disc would come to rest on: bottom row, or something underneath"""
    b = {k: v for p in POS if p >= 35 for k, v in sub_at(p).items()}
    u = {k: v for p in POS if p < 35 for k, v in sub_at(p).items()}
    e = extra or {}
    return [at(b, dict(e)), at(u, {7: below, **e})]

def playable():
    rev(resting(lambda p: {M["E", p]: M["P", p]}, sel(M, "U", "UN", "F", "FN", "WU", "WF")))

def step(n):
    digits = V(DG)
    # ---- your move: drop a disc in the typed column
    playable()
    for d in range(7):
        ps = {M["P", p]: M["UN", p] for p in POS if COL(p) == d}
        rev([Rule(ps, ahead=[{TI}, {DG[d,]}])], set(ps) | T | digits)
    new = sel(M, "UN")
    rev([Rule({TI: TV}, back=[new]), Rule({TI: TL}, ahead=[digits])], new | T | digits | {HI})
    if n < BOOKN:
        ks = [k for k in KN if len(k) == n + 1]
        prev = lambda k: KN[k[:-1]] if n else KROOT
        rev([Rule({prev(k): KN[k] for k in ks if k[-1] == str(d + 1)}, back=[{TV}], ahead=[{DG[d,]}])
             for d in range(7) if any(k[-1] == str(d + 1) for k in ks)], V(KN) | {KROOT} | T | digits)
    rev([Rule({g: DONE for g in digits}, back=[{TV, TL}])], T | digits)
    fn = sel(M, "FN")
    rev([Rule({M["FN", p]: M["F", p] for p in POS}, ahead=[{TV}])], T | fn)
    rev(four_rules(lambda p: {M["U", p]: M["WU", p], M["UN", p]: M["WU", p]}, sel(M, "U", "UN", "WU")))
    rev([Rule({TV: TUW}, back=[sel(M, "WU")]), Rule({TV: TM})], T | sel(M, "WU") | {HI})
    single({M[c, p]: M["U", p] for c in ("UN", "WU") for p in POS})
    rev([Rule({HI: HM}, ahead=[{TM}])], T | {HI})
    # ---- 49 copies of the board, with my column and yours pre-marked
    boards = []
    for a in reversed(ORDER):
        for i, b in enumerate(range(7)):
            boards += [HB[a, "L" if i == 0 else "R" if i == 6 else "M"]] + [BK[(COL(p) == a) + 2 * (COL(p) == b), p] for p in POS]
    multiple({HM: boards + [HM]})
    gap = [ALL] * N
    src = {"E": sel(M, "E", "P"), "U": sel(M, "U"), "F": sel(M, "F")}
    rev([Rule({BK[k]: C[(c, *k)] for k in BK}, ahead=gap + [src[c] | sel(C, c)]) for c in "EUF"])
    # ---- play both moves on every board
    for disc, bit, solid, full in (("A", 1, "UF", ILL), ("B", 2, "UFA", NEUT)):
        rev([Rule({C[c, k, p]: MARK[full,] for c in solid for k in range(4) if k & bit for p in range(7)})] +
            resting(lambda p: {C["E", k, p]: C[disc, k, p] for k in range(4) if k & bit}, sel(C, *solid)))
        mine = "FA" if disc == "A" else "UB"
        rev(four_rules(lambda p: {C[c, k, p]: MARK[WIN1 if disc == "A" else LOSS,] for c in mine for k in range(4)}, sel(C, *mine)))
    single({g: X[0, 0, p] if c == "E" else D["m" if c in "FA" else "o", p] for (c, k, p), g in C.items()})
    # ---- what would a disc on each empty square do?
    empt = V(X)
    rev(line_rules(lambda p: {X[0, 0, p]: X[2, 0, p]}, sel(D, "m")) + line_rules(lambda p: {X[0, 0, p]: X[1, 0, p]}, sel(D, "m"), empt))
    rev(line_rules(lambda p: {X[a, 0, p]: X[a, 2, p] for a in range(3)}, sel(D, "o")) +
        line_rules(lambda p: {X[a, 0, p]: X[a, 1, p] for a in range(3)}, sel(D, "o"), empt))
    solid = V(D) | V(MARK)
    rev(resting(lambda p: {X[2, b, p]: MARK[WIN2,] for b in range(3)}, solid))
    danger = {g for (a, b, p), g in X.items() if b == 2}
    hot = lambda p: {X[a, 2, p]: MARK[LOSS2,] for a in range(3)}
    rev(resting(hot, solid, {-7: danger}) + resting(lambda p: {X[a, 2, p]: YP[a, p] for a in range(3)}, solid))
    rev([Rule({g: MARK[LOSS2,] for g in YP.values()}, ahead=[V(YP)])], V(YP) | V(HB) | {HM})
    # ---- add up the board, right to left
    val = {g: TAB[a + 3 * b][p] for (a, b, p), g in X.items()} | {g: TAB[a + 6][p] for (a, p), g in YP.items()} | \
          {g: TAB[9 if w == "m" else 10][p] for (w, p), g in D.items()}
    def add(v, x): return v if v in RANK else 3 + max(0, min(S - 1, v - 3 + x))
    def over(v, m): return m if v not in RANK or RANK[m] > RANK[v] else v
    r = []
    mid = 3 + START_SUM
    for v in sorted(range(NL), key=lambda v: abs(v - mid) if v not in RANK else 30):
        sub = {g: R[add(v, x),] for g, x in val.items()} | {g: R[over(v, m),] for (m,), g in MARK.items()} | {g: HS[(*k, v)] for k, g in HB.items()}
        r.append(Rule(sub, ahead=[{R[v,]} | (V(HB) | V(HS) | {HM} if v == mid else set())]))
    rev(r)
    multiple({g: [] for g in R.values()})
    # ---- your best answer to each of my moves, then my best move
    rev([Rule({HS[a, k, v]: HS[a, k, m] for a in range(7) for k in "LM" for v in range(m + 1, NL)},
              ahead=[{HS[a, k, m] for a in range(7) for k in "MR"}]) for m in range(NL - 1)])
    multiple({g: [] for (a, k, v), g in HS.items() if k != "L"})
    top = {(a, v): HS[a, "L", v] for a in range(7) for v in range(NL)}
    rev([Rule({g: XM[m,] for (a, v), g in top.items() if v <= m}, ahead=[{XM[m,]} | {top[a, m] for a in range(7)}]) for m in range(NL)])
    rev([Rule({g: XM[0,] for g in V(top)}, back=[V(top)])], V(top))
    single({g: WC[a,] for (a, v), g in top.items()})
    if n < BOOKN:
        by = {c: {KN[k] for k in KN if len(k) == n + 1 and BOOK[k] == c} for c in range(7)}
        rev([Rule({g: WC[c,] for g in WC.values()}, ahead=[by[c]]) for c in range(7) if by[c]], V(WC) | V(KN))
    # ---- drop my disc on the real board
    playable()
    for c in range(7):
        ps = {M["P", p]: M["FN", p] for p in POS if COL(p) == c}
        rev([Rule(ps, back=[{WC[c,]}])], set(ps) | V(WC))
    multiple({g: [] for g in [*XM.values(), *WC.values()]})
    rev(four_rules(lambda p: {M["F", p]: M["WF", p], M["FN", p]: M["WF", p]}, sel(M, "F", "FN", "WF")))
    rev([Rule({TM: TFW}, back=[sel(M, "WF")]), Rule({TM: TI})], T | sel(M, "WF") | {HM})
    single({**{M["WF", p]: M["F", p] for p in POS}, HM: HI})

def program(moves=21):
    lig = {tuple(CHR[x] for x in w): START for w in ("four", "Four", "FOUR")}
    ligature(lig)
    single({CHR[str(d + 1)]: DG[d,] for d in range(7)})
    sp = CHR[" "]; ds = V(DG) | {START}
    rev([Rule({sp: DEL}, back=[ds]), Rule({sp: DEL}, back=[{sp}, ds])], free=False)
    # optional (feature ss01): numbers with nothing before them start a game, no "four" needed
    with optional("ss01"):
        rev([Rule({g: g for g in ds - {START}}, back=[ALL]), Rule({DG[d,]: FIRSTDG[d,] for d in range(7)})], free=False)
        multiple({FIRSTDG[d,]: [START, DG[d,]] for d in range(7)})
    multiple({START: [HI] + [M["E", p] for p in POS] + [TI, KROOT] + [PAD] * FREE})
    for n in range(moves): step(n)
    # ---- final touches: ring the winning four, spot a full board
    for f, cs in ((sel(M, "U", "WU"), "U"), (sel(M, "F", "FN", "WF"), "F")):
        out = []
        for d in DIRS:
            for i in range(4):
                sub = {}
                for p in POS:
                    ps = [p + (j - i) * d for j in range(4)]
                    if all(0 <= q < N for q in ps) and all(abs(COL(ps[j + 1]) - COL(ps[j])) == (d != 7) for j in range(3)):
                        for c in ("U",) if cs == "U" else ("F", "FN"): sub[M[c, p]] = M["W" + cs, p]
                out.append(at(sub, {(j - i) * d: f for j in range(4) if j != i}))
        rev(out)
    room = sel(M, "E", "P")
    rev([Rule({TI: TDRAW}, back=[{HI}])], room | {HI, TI})
    rev([Rule({TI: TSTART}, back=[{HI}])], sel(M, "U") | {HI, TI})
