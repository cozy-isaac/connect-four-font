from fit import *
def pot(p,m):
    """empty cells on a line with two of mine and one more empty"""
    E=(BRD^m)&BRD; s=lambda x,k: x<<U(k) if k>0 else x>>U(-k); r=np.zeros_like(p)
    for d in(1,7,6,8):
        for i in range(4):
            o=[j-i for j in range(4) if j!=i]
            if d==1 and i!=3 and False: continue
            for e in range(3):
                q=np.full_like(p,U(0xffffffffffffffff))
                for k,x in enumerate(o): q=q&s(E if k==e else p,x*d)
                r=r|q
    return r&E
def feats2(me,op,level=2):
    m=me|op; ta,tb=bits(wins(me,m)),bits(wins(op,m)); pa,pb=bits(pot(me,m)),bits(pot(op,m))
    A=np.where(ta,2,pa); B=np.where(tb,2,pb)
    E=A+3*B; f=bits(me);u=bits(op)
    return np.where(f,9,np.where(u,10,E))
def train(S,K,y,ep=60,lr=.02,sy=True,l2=1e-5,seed=0,verbose=True):
    sym=np.array([r*4+min(c,6-c) for r in range(6) for c in range(7)]); idx=S.astype(int)*24+sym
    N=len(y); R=np.random.default_rng(seed); p=R.permutation(N); nt=min(8000,N//8); tr,te=p[:-nt],p[-nt:]
    w=np.zeros(K*24); bias=0.; t=(y+1)/2; mW=np.zeros_like(w); vW=np.zeros_like(w); k=0
    for e in range(ep):
        R.shuffle(tr)
        for i in range(0,len(tr),1024):
            j=tr[i:i+1024]; z=w[idx[j]].sum(1)+bias; g=1/(1+np.exp(-z))-t[j]
            G=np.bincount(idx[j].ravel(),np.repeat(g,42),K*24)/len(j)+l2*w; k+=1
            mW=.9*mW+.1*G; vW=.999*vW+.001*G*G; w-=lr*(.95**e)*mW/(1-.9**k)/(np.sqrt(vW/(1-.999**k))+1e-8); bias-=lr*g.mean()
    r=[]
    for j in(tr,te):
        z=w[idx[j]].sum(1)+bias; d=y[j]!=0; r.append(((z>0)==(y[j]>0))[d].mean())
    if verbose: print("K",K,"train/test accuracy",r)
    return w,bias
if __name__=="__main__":
    print(len(y)); train(feats(me,op),6,y); w,b=train(feats2(me,op),11,y); np.save("w2.npy",np.append(w,b))
