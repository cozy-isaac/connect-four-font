"""Play random games through HarfBuzz and compare every board with the C++ reference engine.
usage: python3 check.py Four.ttf 300      (needs solver/ref, see the Makefile)"""
import uharfbuzz as hb,pickle,random,subprocess,sys,collections
rev=pickle.load(open("glyphs.pkl","rb")); F=hb.Font(hb.Face(hb.Blob.from_file_path(sys.argv[1]))); N=int(sys.argv[2])
def run(t,feat={}):
    b=hb.Buffer();b.add_str(t);b.guess_segment_properties();hb.shape(F,b,feat);g=["."]*42;st=None;junk=[]
    for i in b.glyph_infos:
        k=rev[i.codepoint]
        if k[0]=="Z": g[k[2]]="U" if k[1].startswith("you") else "F"
        elif k[0]=="STAT": st=k[1]
        elif k[0]!="BOARD": junk.append(k)
    return "".join(g)+"|"+str(st),junk
def ref(L): return subprocess.run(["solver/ref","table.txt","solver/book.txt"],input="\n".join(L)+"\n",capture_output=True,text=True).stdout.split("\n")[:-1]
R=random.Random(int(5)); G=[""]*N; live=set(range(N)); 
# grow games: mostly sensible random moves chosen by looking for wins/blocks through the reference
def wins(b,c,w):
    r=max((r for r in range(6) if b[r*7+c]=="."),default=None)
    if r is None: return False
    b=list(b); b[r*7+c]=w
    for dr,dc in((0,1),(1,0),(1,1),(1,-1)):
        n=1
        for s in(1,-1):
            y,x=r+s*dr,c+s*dc
            while 0<=y<6 and 0<=x<7 and b[y*7+x]==w: n+=1;y+=s*dr;x+=s*dc
        if n>=4: return True
    return False
state=["."*42]*N
for t in range(22):
    for i in live:
        b=state[i]; o=[c for c in range(7) if b[c]=="."]
        if i%5==0 and R.random()<.05: o=list(range(7))
        if i%3: 
            for w in "UF":
                k=[c for c in o if wins(b,c,w)]
                if k: o=k;break
        G[i]+=str(R.choice(o)+1)
    for i,r in zip(range(N),ref(G)):
        if i in live:
            state[i]=r[:42]
            if not r.endswith("your turn"): live.discard(i)
    if not live: break
E=ref(G); C=collections.Counter(); bad=0; rep=0
for g,e in zip(G,E):
    o,j=run("four "+" ".join(g))
    if o==e and run(" ".join(g),{"ss01":True})!=(o,j): o="ss01 differs"
    C[e[43:]]+=1; rep+=e.count("F")
    if o!=e or j: bad+=1; print(g,"\n font",o,j[:3],"\n want",e) if bad<4 else None
print("games",N,"font replies",rep,"mismatched",bad,dict(C))

sys.exit(bad>0)
