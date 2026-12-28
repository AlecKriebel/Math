"""POVM see-saw and PVM optimization for the 3x2 functional."""
import numpy as np
from math import sqrt
from scipy.optimize import minimize
rng=np.random.default_rng(3); al=[1,-1,1]; be=[1,-1]; sg=[[1,1],[1,-1]]
c=np.zeros((3,2,3,2))
for x in range(2):
    for y in range(2):
        for a in range(3):
            for b in range(2): c[x,y,a,b]=1*sg[x][y]*al[a]*be[b]
c[2,0,0,0]=.6;c[2,0,1,1]=.6;c[2,1,2,0]=.8
def isq(M,p):
    w,v=np.linalg.eigh(M); return (v*np.clip(w,1e-14,None)**p)@v.conj().T
def rp(d):
    G=rng.normal(size=(d,2,2))+1j*rng.normal(size=(d,2,2)); M=G@G.conj().transpose(0,2,1); s=isq(M.sum(0),-.5); return s@M@s
def imp(K,M,n=8):
    sh=min(np.linalg.eigvalsh(k)[0] for k in K); K=K+(.02-sh)*np.eye(2)
    for _ in range(n):
        T=K@M@K; L=isq(T.sum(0),-.5); M=L@T@L; M=(M+M.conj().transpose(0,2,1))/2
    return M
best=-9
for r in range(16):
    A=[rp(3) for _ in range(3)];B=[rp(2) for _ in range(2)];old=-9
    for it in range(900):
        Op=np.einsum('xyab,xaij,ybkl->ikjl',c,np.array(A),np.array(B)).reshape(4,4);w,v=np.linalg.eigh(Op);psi=v[:,-1].reshape(2,2)
        if w[-1]-old<1e-12 and it>200:break
        old=w[-1]
        for x in range(3): A[x]=imp(np.einsum('yab,mk,ybkl,nl->anm',c[x],psi.conj(),np.array(B),psi),A[x])
        for y in range(2): B[y]=imp(np.einsum('xab,km,xakl,ln->bnm',c[:,y],psi.conj(),np.array(A),psi),B[y])
    best=max(best,w[-1])
print("POVM",best,"L1",(16+2*sqrt(1258))/25)
Z=np.diag([1.,-1]);X=np.array([[0,1.],[1,0]]);Y=np.array([[0,-1j],[1j,0]]);I=np.eye(2)
O=lambda t,f:np.sin(t)*np.cos(f)*X+np.sin(t)*np.sin(f)*Y+np.cos(t)*Z
def val(z,sup):
    A0,A1,A2,B0,B1=[O(z[2*i],z[2*i+1]) for i in range(5)]
    P=[np.zeros((2,2))]*3; P=list(P); P[sup[0]]=(I+A2)/2; P[sup[1]]=(I-A2)/2
    M=1*(np.kron(A0,B0+B1)+np.kron(A1,B0-B1))+.6*np.kron(P[0],(I+B0)/2)+.6*np.kron(P[1],(I-B0)/2)+.8*np.kron(P[2],(I+B1)/2)
    return -np.linalg.eigvalsh(M)[-1]
print("PVM",{s:max(-minimize(val,rng.uniform(0,np.pi,10),args=(s,),method='BFGS').fun for _ in range(12)) for s in ((0,1),(0,2),(1,2))})
