"""reached 0.5 / 1 / 1.5 / 2R before the stop, cost, risk (from vol/sig4.py)"""
import numpy as np,numba as nb
@nb.njit(cache=True)
def out4(I,D,ST,O,H,L,S,en,mx):
    G=(.5,1.,1.5,2.);R=np.full((len(I),6),np.nan)
    for q in range(len(I)):
        p=en[I[q]];s=D[q]
        if p>=len(O):continue
        ent=O[p];r=s*(ent-ST[q])
        if r<=0:continue
        R[q,4]=(S[p]+.07)/r;R[q,5]=r;k=0
        for j in range(p,min(len(O),p+mx)):
            if (L[j]<=ST[q] if s==1 else H[j]>=ST[q]):
                for z in range(k,4):R[q,z]=0
                break
            while k<4 and (H[j]>=ent+G[k]*r if s==1 else L[j]<=ent-G[k]*r):R[q,k]=1;k+=1
            if k==4:break
    return R
