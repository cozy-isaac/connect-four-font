import numpy as np,sys
def export(w,b,S=150,scale=12.,fn="table.txt"):
    K=len(w)//24; T=np.zeros((K,42),int)
    for k in range(K):
        for p in range(42):
            r,c=5-p//7,p%7      # pos 0 = top left
            T[k,p]=round(scale*w[k*24+r*4+min(c,6-c)])
    open(fn,"w").write("%d %d %d\n"%(K,S,round(S/2+scale*b))+"\n".join(" ".join(map(str,r)) for r in T)+"\n"); return T
if __name__=="__main__":
    w=np.load(sys.argv[1]); export(w[:-1],w[-1],int(sys.argv[2]),float(sys.argv[3]),sys.argv[4])
