"""Unrestricted qubit POVM see-saw on CGLMP I_d; compare with 2+(sqrt2-1)d/(d-1)."""
import numpy as np, sys
from math import sqrt
from cglmp import cglmp
d=int(sys.argv[1]); runs=int(sys.argv[2]); rng=np.random.default_rng(100+d); c=cglmp(d)
def isq(M,p):
    w,v=np.linalg.eigh(M); w=np.clip(w,1e-14,None); return (v*w**p)@v.conj().T
def rpovm():
    G=rng.normal(size=(d,2,2))+1j*rng.normal(size=(d,2,2)); G[:,:,1]*=rng.random()
    M=G@G.conj().transpose(0,2,1); s=isq(M.sum(0),-.5); return s@M@s
def improve(K,M,n=6):
    sh=min(np.linalg.eigvalsh(k)[0] for k in K); K=K+(0.05-sh)*np.eye(2)
    for _ in range(n):
        T=K@M@K; L=isq(T.sum(0),-.5); M=L@T@L; M=(M+M.conj().transpose(0,2,1))/2
    return M
best=-9; vals=[]
for r in range(runs):
    A=np.array([rpovm(),rpovm()]);B=np.array([rpovm(),rpovm()]); old=-9
    for it in range(400):
        Op=np.einsum('xyab,xaij,ybkl->ikjl',c,A,B).reshape(4,4); w,v=np.linalg.eigh(Op); psi=v[:,-1].reshape(2,2)
        if w[-1]-old<1e-11 and it>30: break
        old=w[-1]
        for x in range(2):
            K=np.einsum('yab,ybkl,ik,jl->aji',c[x],B,psi,psi.conj()) # Tr(K_a M_a)
            K=np.einsum('yab,mk,ybkl,nl->anm',c[x],psi.conj(),B,psi); A[x]=improve(K,A[x])
        for y in range(2):
            K=np.einsum('xab,km,xakl,ln->bnm',c[:,y],psi.conj(),A,psi); B[y]=improve(K,B[y])
    vals.append(w[-1])
q=2+(sqrt(2)-1)*d/(d-1); v=np.array(vals)
print(d,"max POVM see-saw",v.max(),"closed form",q,"excess",v.max()-q,"hits within 1e-6:",int((v>q-1e-6).sum()),"/",runs)
