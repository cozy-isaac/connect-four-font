"""Loads solved positions (font to move, value -1/0/1) and fits a first, simple evaluation."""
import numpy as np,sys,gzip
def load():
    L=[]
    for f in ["positions.txt.gz"]:
        for l in gzip.open(f,'rt'):
            x=l.split()
            if len(x)==4 and x[3] in("-1","0","1"): L.append(tuple(map(int,x)))
    a=np.array(L,dtype=np.uint64 if False else object); return a
a=load(); me=np.array(a[:,0].tolist(),dtype=np.uint64); op=np.array(a[:,1].tolist(),dtype=np.uint64); y=np.array(a[:,3].tolist()); n=np.array(a[:,2].tolist())
U=np.uint64
BRD=U(sum(((1<<6)-1)<<(7*c) for c in range(7)))
def wins(p,m):
    s=lambda x,k: x<<U(k) if k>0 else x>>U(-k)
    r=s(p,1)&s(p,2)&s(p,3)
    for d in(7,6,8):
        for i in range(4):
            q=~U(0)&np.ones_like(p)*U(0xffffffffffffffff)
            for j in range(4):
                if j!=i: q=q&s(p,(j-i)*d)
            r=r|q
    return r&(BRD^m)&BRD
def bits(x): return np.stack([((x>>U(7*c+r))&U(1)).astype(np.int8) for r in range(6) for c in range(7)],1)
def feats(me,op):
    m=me|op; a=bits(wins(me,m)); b=bits(wins(op,m)); f=bits(me); u=bits(op)
    # states 0 none 1 mine-threat 2 your-threat 3 both 4 mine 5 yours
    return a*(1-b)+2*b*(1-a)+3*a*b+4*f+5*u
if __name__=="__main__":
    S=feats(me,op); print(S.shape,np.bincount(y+1))
    sym=np.array([r*4+min(c,6-c) for r in range(6) for c in range(7)])
    idx=S.astype(int)*24+sym   # feature id
    N=len(y); R=np.random.default_rng(0); p=R.permutation(N); tr,te=p[:-4000],p[-4000:]
    w=np.zeros(6*24); bias=0.; t=(y+1)/2; mW=np.zeros_like(w); vW=np.zeros_like(w); k=0
    for ep in range(60):
        R.shuffle(tr)
        for i in range(0,len(tr),512):
            j=tr[i:i+512]; z=w[idx[j]].sum(1)+bias; g=1/(1+np.exp(-z))-t[j]
            G=np.bincount(idx[j].ravel(),np.repeat(g,42),144)/len(j)+1e-5*w; k+=1
            mW=.9*mW+.1*G; vW=.999*vW+.001*G*G; w-=.02*(.97**ep)*mW/(1-.9**k)/(np.sqrt(vW/(1-.999**k))+1e-8); bias-=.02*g.mean()
    for nm,j in(("train",tr),("test",te)):
        z=w[idx[j]].sum(1)+bias; d=y[j]!=0; print(nm,"decisive accuracy",((z>0)==(y[j]>0))[d].mean(),"z range",np.percentile(z,[1,5,50,95,99]))
    np.save("w.npy",np.append(w,bias)); print(np.round(w.reshape(6,6,4)[1:4],1))
