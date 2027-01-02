"""every method x estimate x version x n x m x limit for the 4 groups of arrows of one chart; robust choice, hidden parts, luck. python3 scan.py sec"""
import sys,pickle,time,numpy as np,pandas as pd,numba as nb;from feat import *;from scipy.ndimage import uniform_filter
P='/tmp/claude-0/s/626716654269/scratchpad/st31/bs/';ED=[2013,2015,2020,2023,2025];NB=6
def load(s):
    f,o=pickle.load(open(P+'s%s.pk'%s,'rb'));y=pd.to_datetime(f.t,unit='s').dt.year.values;f['b']=np.searchsorted(ED,y,side='right');return f,o
def best(s):return 3 if s<=1800 else 2
def groups(f,s):
    k=f.k.values;t=f.big.values==1
    return {'BO1':f[k==1],'BO1 + big trend':f[(k==1)&t],'Best BO':f[k==best(s)],'Best BO + big trend':f[(k==best(s))&t]}
def cum(o,sp):
    b=o['B%d'%sp];v=o['v3'] if sp==3 else o['v'];z=lambda x:np.r_[0.,np.cumsum(x)];return v,z(b),z(v-b),z(v)
def raw(k,w,g,o,sp,C=None):
    v,cb,cs,cv=C or cum(o,sp);return feat(k,w,g.i.values,g.q.values,g.d.values,o['o'],o['h'],o['l'],o['c'],o['at'],v,cb,cs,cv,NS,MS)
@nb.njit(cache=True)
def binn(X,L):
    a,b,c=X.shape;Z=np.zeros((a,b,c),np.uint8)
    for x in range(a):
        for y in range(b):
            for z in range(c):
                u=X[x,y,z];q=0
                if u==u:
                    while q<len(L) and u>=L[q]-1e-6:q+=1
                Z[x,y,z]=q
    return Z
@nb.njit(cache=True,parallel=True)
def count(Z,a,blk,nl,nbk):
    A,B,n=Z.shape;C=np.zeros((A,B,nl,nbk));S=np.zeros((A,B,nl,nbk))
    for x in nb.prange(A):
        for y in range(B):
            t=np.zeros((nl+1,nbk));r=np.zeros((nl+1,nbk))
            for z in range(n):q=Z[x,y,z];t[q,blk[z]]+=1;r[q,blk[z]]+=a[z]
            for b in range(nbk):
                u=0.;w=0.
                for q in range(nl,0,-1):u+=t[q,b];w+=r[q,b];C[x,y,q-1,b]=u;S[x,y,q-1,b]=w
    return C,S
@nb.njit(cache=True,parallel=True)
def lucky(Z,AL,nl):
    """sums for many shifted result rows at once"""
    A,B,n=Z.shape;K=AL.shape[1];S=np.zeros((A,B,nl+1,K))
    for x in nb.prange(A):
        for y in range(B):
            r=S[x,y]
            for z in range(n):
                q=Z[x,y,z]
                if q:
                    for j in range(K):r[q,j]+=AL[z,j]
            for q in range(nl-1,0,-1):
                for j in range(K):r[q,j]+=r[q+1,j]
    return S[:,:,1:]
def tv(n,s,N,S,sd,mn):
    with np.errstate(all='ignore'):t=(s/n-(S-s)/(N-n))/sd/np.sqrt(1/n+1/(N-n))
    return np.where((n>=mn)&(N-n>=mn),t,-99.)
def smooth(t,one=False):
    ok=t>-50;sz=(3,1,3) if one else (3,3,3)
    if t.ndim==4:sz=sz+(1,)
    return np.where(ok,uniform_filter(np.where(ok,t,0.),sz,mode='nearest'),-99.)
if __name__=='__main__':
    sec=int(sys.argv[1]);nb.set_num_threads(int(sys.argv[2]) if len(sys.argv)>2 else 4);f,o=load(sec);CU=[cum(o,j) for j in range(4)];out={};T0=time.time()
    for gn,g in groups(f,sec).items():
        if len(g)<150:continue
        g=g.sort_values('t',kind='stable');a=g.a.values;bl=g.b.values.astype(np.int64);N=np.bincount(bl,minlength=NB).astype(float);S=np.bincount(bl,a,NB);sd=a.std();mn=max(30,.05*len(g))
        K=24 if len(g)>20000 else 48 if len(g)>8000 else 200;rng=np.random.default_rng(7);AL=np.stack([np.roll(a,rng.integers(20,len(a)-20)) for _ in range(K)],1)
        fam=np.full(K,-99.);R=[]
        for k,(nm,vs,lim) in M.items():
            lk=np.full(K,-99.);B=None;hid=[None]*NB;npos=nall=0
            for sp in range(3 if k not in(19,) else 1):
                if sec==60 and sp==1:continue          # the same as 2 on a 1m chart
                for w in range(len(vs)):
                    Z=binn(raw(k,w,g,o,sp,CU[sp]),lim);C,A=count(Z,a,bl,len(lim),NB);c,s=C.sum(3),A.sum(3);one=k in(13,17);t=tv(c,s,len(g),a.sum(),sd,mn);ss=smooth(t,one);ok=t>-50;nall+=ok.sum();npos+=(t[ok]>0).sum()
                    p=np.unravel_index(np.argmax(ss),ss.shape)
                    if B is None or ss[p]>B[0]:B=(ss[p],sp,w,p,t[p])
                    for b in range(NB):
                        x=smooth(tv(c-C[...,b],s-A[...,b],len(g)-N[b],a.sum()-S[b],sd,mn*.8),one);q=np.unravel_index(np.argmax(x),x.shape)
                        if hid[b] is None or x[q]>hid[b][0]:hid[b]=(x[q],sp,w,q,C[q+(b,)],A[q+(b,)])
                    if len(g)>20000:Z2=Z[::1]
                    LS=lucky(Z,AL,len(lim));x=smooth(tv(c[...,None],LS,len(g),a.sum(),sd,mn),one);lk=np.maximum(lk,x.reshape(-1,K).max(0))
            fam=np.maximum(fam,lk)
            hn=sum(h[4] for h in hid);hs=sum(h[5] for h in hid);R.append(dict(k=k,B=B,hid=hid,hn=hn,hR=hs/max(hn,1),hrest=(a.sum()-hs)/max(1,len(g)-hn),luck=(lk>=B[0]).mean(),pos=npos/max(1,nall),nset=int(nall)))
        for r in R:r['fam']=(fam>=r['B'][0]).mean()
        out[gn]=dict(R=R,n=len(g),base=a.mean());print(sec,gn,len(g),'%.0fs'%(time.time()-T0),flush=True)
    pickle.dump(out,open(P+'r%d.pk'%sec,'wb'))
