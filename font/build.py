import sys, math, os, pickle
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphComponent, Glyph
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from otlib import *
from four import *
import otlib
DEJAVU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "third_party", "dejavu", "")
OUT = sys.argv[1] if len(sys.argv) > 1 else "Four"
MOVES = int(sys.argv[2]) if len(sys.argv) > 2 else 21

DISC = {"U": "you", "UN": "you", "F": "font", "FN": "fontlast", "WU": "youwin", "WF": "fontwin"}
Z = {(k, p): alloc("Z", k, p) for k in sorted(set(DISC.values())) for p in POS}
BOARD, BLANK = alloc("BOARD"), alloc("BLANK")
MSG = {TI: "your turn", TL: "column full", TUW: "you win!", TFW: "the font wins", TDRAW: "a draw", TSTART: "type 1 to 7"}
STAT = {t: alloc("STAT", m) for t, m in MSG.items()}
program(MOVES)
# spaces between moves vanish, but give them back in ordinary text that just happens to hold numbers
rev([Rule({DEL: CHR[" "]}, back=[set(DG.values())])], free=False)
single({**{M[c, p]: Z[DISC[c], p] if c in DISC else BLANK for (c, p) in M}, HI: BOARD, **STAT,
        **{DG[d,]: CHR[str(d + 1)] for d in range(7)}})
multiple({g: [] for g in [PAD, DONE, DEL, BLANK, *KN.values(), KROOT]})
# Browsers decide what to reuse while you type from "unsafe to break" flags; make sure the whole run is flagged.
out = {*STAT.values(), *CHR.values(), *Z.values(), BOARD}
rev([Rule({g: g for g in out}, back=[out])], free=False)

# ------------------------------------------------------------ outlines
mono = TTFont(DEJAVU + "DejaVuSansMono-Bold.ttf"); base = TTFont(DEJAVU + "DejaVuSansMono.ttf")
UPM, CELL, TOP = 1000, 1000, -1150
def text(pen, font, t, x, y, sc):
    gs, cm = font.getGlyphSet(), font.getBestCmap(); s = sc * UPM / font["head"].unitsPerEm
    for c in t:
        r = DecomposingRecordingPen(gs); gs[cm[ord(c)]].draw(r); r.replay(TransformPen(pen, (s, 0, 0, s, x, y))); x += gs[cm[ord(c)]].width * s
def circle(p, x, y, r, cw=True):
    n = 8; k = r / math.cos(math.pi / n); q = [(x + (r if i % 2 == 0 else k) * math.cos(math.pi * i / n), y + (r if i % 2 == 0 else k) * math.sin(math.pi * i / n)) for i in range(2 * n)]
    if cw: q = [q[0]] + q[:0:-1]
    q = [(round(a), round(b)) for a, b in q]
    p.moveTo(q[0]); 
    for i in range(1, 2 * n, 2): p.qCurveTo(q[i], q[(i + 1) % (2 * n)])
    p.closePath()
def rrect(p, x0, y0, x1, y1, r):
    p.moveTo((x0 + r, y0)); p.lineTo((x0 + r, y0))
    p.qCurveTo((x0, y0), (x0, y0 + r)); p.lineTo((x0, y1 - r)); p.qCurveTo((x0, y1), (x0 + r, y1)); p.lineTo((x1 - r, y1))
    p.qCurveTo((x1, y1), (x1, y1 - r)); p.lineTo((x1, y0 + r)); p.qCurveTo((x1, y0), (x1 - r, y0)); p.closePath()
def draw(f):
    p = TTGlyphPen(None); f(p); return p.glyph()
XC = lambda c: 60 + c * CELL + CELL // 2
YC = lambda r: TOP - 60 - r * CELL - CELL // 2
RAD = 400
gl, helpers, layers, adv = {}, {}, {}, {}
name = lambda g: "g%05d" % g
s = UPM / base["head"].unitsPerEm; CWD = round(base["hmtx"]["a"][0] * s)
for c, g in CHR.items(): gl[name(g)] = draw(lambda p: text(p, base, c, 0, 0, 1)); adv[g] = CWD
def cells(r): return lambda p: [circle(p, XC(c), YC(q), r) for q in range(6) for c in range(7)]
def frame(p):
    rrect(p, 0, TOP - 6 * CELL - 120, 7 * CELL + 120, TOP, 260)
    for q in range(6):
        for c in range(7): circle(p, XC(c), YC(q), RAD, False)
def feet(p):
    y = TOP - 6 * CELL - 120
    for x in (260, 7 * CELL - 540): rrect(p, x, y - 210, x + 400, y + 100, 60)
helpers["frame"] = draw(frame); helpers["shade"] = draw(lambda p: rrect(p, 0, TOP - 6 * CELL - 190, 7 * CELL + 120, TOP - 400, 260)); helpers["feet"] = draw(feet)
helpers["holes"] = draw(cells(RAD + 34)); helpers["back"] = draw(cells(RAD))
helpers["nums"] = draw(lambda p: [text(p, mono, str(c + 1), XC(c) - 151, TOP + 150, .5) for c in range(7)])
def unit(nm, f):
    helpers[nm] = draw(f)
unit("disc", lambda p: circle(p, 0, 0, RAD)); unit("inner", lambda p: (circle(p, 0, 0, 300), circle(p, 0, 0, 262, False))); unit("dot", lambda p: circle(p, 0, 0, 95))
unit("ring", lambda p: (circle(p, 0, 0, RAD + 6), circle(p, 0, 0, 300, False))); unit("low", lambda p: circle(p, 0, -0, RAD))
def comp(h, x, y):
    g = Glyph(); g.numberOfContours = -1; c = GlyphComponent(); c.glyphName, c.x, c.y, c.flags = h, x, y, 6; g.components = [c]; return g
PAL = ["#2456C8", "#183C94", "#0F2A6B", "#E5383B", "#A81E24", "#FFC93C", "#D99A12", "#FFFFFF", "#3A2A00"]
BLUE, DEEP, HOLE, RED, RED2, YEL, YEL2, WHITE, INK = range(9)
def put(h, p):
    n = "%s_%d" % (h, p)
    if n not in helpers: helpers[n] = comp(h, XC(COL(p)), YC(p // 7))
    return n
for (k, p), g in Z.items():
    a, b = (RED, RED2) if k.startswith("you") else (YEL, YEL2)
    L = [(put("disc", p), a), (put("inner", p), b)]
    if k == "fontlast": L.append((put("dot", p), INK))
    if k.endswith("win"): L.append((put("ring", p), WHITE))
    layers[name(g)] = L; gl[name(g)] = comp("disc", XC(COL(p)), YC(p // 7))
layers[name(BOARD)] = [("feet", DEEP), ("shade", DEEP), ("back", HOLE), ("frame", BLUE), ("nums", 0xFFFF)]
gl[name(BOARD)] = draw(lambda p: (frame(p), [text(p, mono, str(c + 1), XC(c) - 151, TOP + 150, .5) for c in range(7)]))
for t, g in STAT.items(): gl[name(g)] = draw(lambda p: text(p, base, MSG[t], 7 * CELL + 120 - len(MSG[t]) * CWD * .62, 0, .62))

order = [name(i) for i in range(len(G))] + sorted(helpers)
empty = TTGlyphPen(None).glyph(); full = {n: empty for n in order}; full.update(gl); full.update(helpers)
fb = FontBuilder(UPM, isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap({ord(c): name(g) for c, g in CHR.items()}); fb.setupGlyf(full)
ASC, DESC = 900, TOP - 6 * CELL - 420
fb.setupHorizontalMetrics({n: (adv.get(i, 0), getattr(full[n], "xMin", 0) or 0) for i, n in enumerate(order)})
fb.setupHorizontalHeader(ascent=ASC, descent=DESC)
fb.setupNameTable({"familyName": "Four Sans", "styleName": "Regular", "copyright": "Letter outlines derived from DejaVu Sans Mono (Bitstream Vera license)."})
fb.setupOS2(sTypoAscender=ASC, sTypoDescender=DESC, sTypoLineGap=0, usWinAscent=ASC, usWinDescent=-DESC, fsSelection=0xC0, version=4); fb.setupPost(keepGlyphNames=False)
f = fb.font
f["COLR"] = buildCOLR(layers, version=0, glyphMap=f.getReverseGlyphMap())
f["CPAL"] = buildCPAL([[tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (1,) for c in PAL]])
write_tables(f, range(FIRST, LAST), pad=int(os.environ.get("PADDING", 300000)))
print("glyphs", len(order)); assert len(order) < 65536
f.save(OUT + ".ttf"); f.flavor = "woff2"; f.save(OUT + ".woff2")
print({e: os.path.getsize(OUT + e) for e in (".ttf", ".woff2")})
pickle.dump({v: k for k, v in G.items()}, open("glyphs.pkl", "wb"))
