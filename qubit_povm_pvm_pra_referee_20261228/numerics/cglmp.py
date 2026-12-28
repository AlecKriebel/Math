"""Independent checks for the closed-form two-setting qubit bound and CGLMP I_d."""
import numpy as np, itertools, sys
from math import sqrt, pi, sin, floor
def cglmp(d):
    # c[x,y,a,b]; I_d of Collins et al. 2002, A1,A2 -> x=0,1; B1,B2 -> y=0,1
    c=np.zeros((2,2,d,d))
    for k in range(d//2):
        w=1-2*k/(d-1)
        for v in range(d):
            m=lambda t:t%d
            # P(A1=B1+k), P(B1=A2+k+1), P(A2=B2+k), P(B2=A1+k)
            c[0,0,m(v+k),v]+=w; c[1,0,v,m(v+k+1)]+=w; c[1,1,m(v+k),v]+=w; c[0,1,v,m(v+k)]+=w
            # minus P(A1=B1-k-1), P(B1=A2-k), P(A2=B2-k-1), P(B2=A1-k-1)
            c[0,0,m(v-k-1),v]-=w; c[1,0,v,m(v-k)]-=w; c[1,1,m(v-k-1),v]-=w; c[0,1,v,m(v-k-1)]-=w
    return c
def local(c):
    d=c.shape[2]; best=-9
    for a0 in range(d):
        for a1 in range(d):
            best=max(best,(c[0,0,a0]+c[1,0,a1]).max()+(c[0,1,a0]+c[1,1,a1]).max())
    return best
Z=np.diag([1.,-1]);X=np.array([[0,1.],[1,0]]);I=np.eye(2)
def bellmax(c,la,lb,t,p):
    def pr(th,l):
        O=np.cos(th)*Z+np.sin(th)*X
        return [(l[0],(I+O)/2),(l[1],(I-O)/2)]
    A=[pr(0,la[0]),pr(t,la[1])];B=[pr(0,lb[0]),pr(p,lb[1])]
    M=np.zeros((4,4))
    for x in range(2):
        for y in range(2):
            for a,P in A[x]:
                for b,Q in B[y]:
                    if c[x,y,a,b]: M+=c[x,y,a,b]*np.kron(P,Q)
    return np.linalg.eigvalsh(M)[-1]
from scipy.optimize import minimize, linprog
def qubit(c,grid=7):
    d=c.shape[2]; best=-9; arg=None
    pairs=list(itertools.product(range(d),repeat=2))
    g=np.linspace(0,pi,grid)
    for la in itertools.product(pairs,repeat=2):
        for lb in itertools.product(pairs,repeat=2):
            v,t,p=max((bellmax(c,la,lb,t,p),t,p) for t in g for p in g)
            if v>best-0.35:
                r=minimize(lambda z:-bellmax(c,la,lb,*z),[t,p],method='Nelder-Mead',options=dict(xatol=1e-9,fatol=1e-13))
                if -r.fun>best: best,arg=-r.fun,(la,lb,r.x)
    return best,arg
def nsmax(c):
    d=c.shape[2]; n=4*d*d; idx=lambda x,y,a,b:((x*2+y)*d+a)*d+b
    A=[];b=[]
    for x in range(2):
        for y in range(2):
            r=np.zeros(n); r[idx(x,y,0,0):idx(x,y,0,0)+d*d]=1; A.append(r); b.append(1)
    for x in range(2):
        for a in range(d):
            r=np.zeros(n)
            for bb in range(d): r[idx(x,0,a,bb)]+=1; r[idx(x,1,a,bb)]-=1
            A.append(r); b.append(0)
    for y in range(2):
        for bb in range(d):
            r=np.zeros(n)
            for a in range(d): r[idx(0,y,a,bb)]+=1; r[idx(1,y,a,bb)]-=1
            A.append(r); b.append(0)
    return -linprog(-c.reshape(-1),A_eq=np.array(A),b_eq=b,bounds=(0,1)).fun
def qudit(d):
    # Fourier settings of Collins et al./Acin et al.; returns (value on MES, largest eigenvalue)
    c=cglmp(d); al=[0,.5]; be=[.25,-.25]; j=np.arange(d)
    def A(x,a): v=np.exp(2j*pi*j*(a+al[x])/d)/sqrt(d); return np.outer(v,v.conj())
    def B(y,b): v=np.exp(2j*pi*j*(-b+be[y])/d)/sqrt(d); return np.outer(v,v.conj())
    M=sum(c[x,y,a,b]*np.kron(A(x,a),B(y,b)) for x in range(2) for y in range(2) for a in range(d) for b in range(d))
    phi=np.eye(d).reshape(-1)/sqrt(d)
    return (phi@M@phi).real,np.linalg.eigvalsh(M)[-1]
if __name__=="__main__":
    print("2sqrt2",2*sqrt(2))
    for d in range(2,9): print(d,"local",round(local(cglmp(d)),12),"NS",round(nsmax(cglmp(d)),9) if d<7 else '-',"qudit MES,opt",qudit(d))
    for d in (2,3): print(d,"qubit two-angle",qubit(cglmp(d)))
