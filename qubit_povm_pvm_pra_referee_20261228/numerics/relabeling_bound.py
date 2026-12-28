"""Local value L, relabeled-PR value N2 and lifted Tsirelson value for two-setting functionals.
Optional argument: number of random functionals (default 30, about 45 s; the recorded run used 60)."""
import numpy as np, itertools, sys
from fractions import Fraction as F
from math import sqrt
sys.path.insert(0,'.')
from cglmp import cglmp, local, bellmax
def pieces(c):
    d=c.shape[2]; prs=list(itertools.product(range(d),repeat=2)); a=np.array(prs)
    i,ip=a[:,0],a[:,1]
    same=lambda x,y:.5*(c[x,y][np.ix_(i,i)]+c[x,y][np.ix_(ip,ip)])
    swap=lambda x,y:.5*(c[x,y][np.ix_(i,ip)]+c[x,y][np.ix_(ip,i)])
    return prs,same,swap
def pr_and_tsirelson(c):
    prs,same,swap=pieces(c); n=len(prs)
    def best(e,f):   # correlated weight e, anticorrelated weight f
        G=lambda x,y:e*same(x,y)+f*swap(x,y); H=lambda x,y:f*same(x,y)+e*swap(x,y)
        t0=(G(0,0)[:,:,None]+G(0,1)[:,None,:]); t1=(G(1,0)[:,:,None]+H(1,1)[:,None,:])
        tot=t0.max(0)+t1.max(0); k=np.unravel_index(tot.argmax(),tot.shape)
        return tot.max(),(prs[t0[:,k[0],k[1]].argmax()],prs[t1[:,k[0],k[1]].argmax()],prs[k[0]],prs[k[1]])
    s=1/sqrt(2)
    return best(1,0),best((1+s)/2,(1-s)/2)
if __name__=="__main__":
    for d in range(2,11):
        c=cglmp(d); L=2 if d>6 else local(c); (N,ln),(T,lt)=pr_and_tsirelson(c)
        ub=L+(sqrt(2)-1)*max(0,N-L)
        print(d,"L",L,"N2",F(N).limit_denominator(1000),ln,"upper",round(ub,12),"Tsirelson lift",round(T,12),"tight",abs(ub-T)<1e-9)
    # random functionals: bound valid and how tight?
    rng=np.random.default_rng(5); worst=9; 
    for t in range(int(sys.argv[1]) if len(sys.argv)>1 else 30):  # the recorded run used 60
        d=3; c=rng.integers(-3,4,(2,2,d,d)).astype(float); L=local(c); (N,_),(T,_)=pr_and_tsirelson(c)
        ub=L+(sqrt(2)-1)*max(0,N-L); q=-9
        P=list(itertools.product(range(d),repeat=2)); g=np.linspace(0,np.pi,5)
        idx=rng.choice(len(P),(400,4))
        for i in idx:
            la=(P[i[0]],P[i[1]]);lb=(P[i[2]],P[i[3]])
            q=max(q,max(bellmax(c,la,lb,a,b) for a in g for b in g))
        worst=min(worst,ub-max(q,L))
    print("min(upper - sampled qubit value) over random functionals",worst)
