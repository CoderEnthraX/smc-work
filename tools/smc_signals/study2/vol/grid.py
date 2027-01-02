"""volume surge grid: mean volume of the last n candles / mean of the m candles before them >= limit. n 1..50, m 20..150, limit 1.2..5.0 = 255,450 settings x 30 kinds of signals. python3 grid.py sec [market]"""
import sys,numpy as np,numba as nb,pandas as pd,pickle
SP='/tmp/claude-0/s/626716654269/scratchpad/st31/';NS=np.arange(1,51);MS=np.arange(20,151);LM=np.round(np.arange(1.2,5.01,.1),1);NL=len(LM)
@nb.njit(cache=True)
def fill(cv,I,blk,a,w1,w2,w3,NS,MS,NL,nbk):
    C=np.zeros((len(NS),len(MS),NL,nbk));A=np.zeros((len(NS),len(MS),NL,nbk));Q=np.zeros((len(NS),len(MS),NL));W=np.zeros((3,len(NS),len(MS),NL))
    for s in range(len(I)):
        e=I[s]+1
        for x in range(len(NS)):
            n=NS[x];u=(cv[e]-cv[e-n])/n
            for y in range(len(MS)):
                m=MS[y];v=(cv[e-n]-cv[e-n-m])/m
                if v<=0:continue
                z=int((u/v-1.2)/.1+1e-6) if u/v>=1.2-1e-9 else -1
                if z<0:continue
                if z>=NL:z=NL-1
                C[x,y,z,blk[s]]+=1;A[x,y,z,blk[s]]+=a[s];Q[x,y,z]+=a[s]*a[s];W[0,x,y,z]+=w1[s];W[1,x,y,z]+=w2[s];W[2,x,y,z]+=w3[s]
    for z in range(NL-2,-1,-1):
        C[:,:,z]+=C[:,:,z+1];A[:,:,z]+=A[:,:,z+1];Q[:,:,z]+=Q[:,:,z+1];W[:,:,:,z]+=W[:,:,:,z+1]
    return C,A,Q,W
def tv(n,s,N,S,sd,mn):
    """how clearly better than the rest (t value)"""
    with np.errstate(all='ignore'):t=(s/n-(S-s)/(N-n))/sd/np.sqrt(1/n+1/(N-n))
    return np.where((n>=mn)&(N-n>=mn),t,-9)
def blocks(sec):return [(2011,2012),(2013,2014),(2015,2018),(2021,2022),(2023,2024),(2025,2026)] if sec<900 else [(2004,2008),(2009,2012),(2013,2016),(2017,2020),(2021,2023),(2024,2026)]
def pops(f):
    F={'all':np.ones(len(f),bool),'big trend with':f.big==1,'New York 08-12':(f.hr>=8)&(f.hr<12),'higher tf structure with':f.h0==1,'big trend + New York':(f.big==1)&(f.hr>=8)&(f.hr<12)}
    for k in f.k.unique():
        for n,m in F.items():yield k,n,f[(f.k==k)&m]
if __name__=='__main__':
    sec=int(sys.argv[1]);mk=sys.argv[2] if len(sys.argv)>2 else '';f=pd.read_pickle(SP+'vg%d%s.pkl'%(sec,mk));cv=np.load(SP+'vg%d%s.npy'%(sec,mk));y=pd.to_datetime(f.t,unit='s').dt.year.values;B=blocks(sec);f['b']=-1
    for j,(p,q) in enumerate(B):f.loc[(y>=p)&(y<=q),'b']=j
    f=f[f.b>=0];f['a']=f.w2*3-1-f.cost;mo=len(np.unique(f.t//2629800));out={};rng=np.random.default_rng(1);cN=np.array([1,2,3,5,7,10,15,20,25,30,40,50]);cM=np.array([20,30,40,50,60,75,100,125,150])
    for k,nm,g in pops(f):
        if len(g)<150:continue
        g=g.sort_values('t',kind='stable');I,bl,a=g.i.values,g.b.values,g.a.values;w=[np.nan_to_num(g[x].values.astype(float)) for x in('w1','w2','w3')]
        C,A,Q,W=fill(cv,I,bl,a,*w,NS,MS,NL,6);N=np.bincount(bl,minlength=6).astype(float);S=np.bincount(bl,a,6);sd=a.std();mn=max(30,.05*len(g));tot,ts=C.sum(3),A.sum(3);t=tv(tot,ts,len(g),a.sum(),sd,mn)
        hn=hs=0.;hb=[]                                      # chosen on 5 parts, checked on the hidden 6th
        for b in range(6):
            tt=tv(tot-C[...,b],ts-A[...,b],len(g)-N[b],a.sum()-S[b],sd,mn*.8);p=np.unravel_index(np.argmax(tt),tt.shape);hn+=C[p+(b,)];hs+=A[p+(b,)];hb.append((NS[p[0]],MS[p[1]],LM[p[2]],C[p+(b,)],A[p+(b,)]))
        def mx(a_):
            c,aa,_,_=fill(cv,I,bl*0,a_,*w,cN,cM,NL,1);return tv(c[...,0],aa[...,0],len(g),a.sum(),sd,mn).max()
        real=mx(a);luck=np.array([mx(np.roll(a,rng.integers(20,len(a)-20))) for _ in range(60 if len(g)>20000 else 200)])
        out[k,nm]=dict(N=len(g),mo=mo,base=[g.w1.mean(),g.w2.mean(),g.w3.mean(),a.mean()],cnt=tot,R=ts,W=W,t=t,sd=sd,C=C,A=A,Nb=N,Sb=S,hid=(hn,hs,hb),luck=(luck>=real).mean(),mn=mn)
    pickle.dump(out,open(SP+'gr%d%s.pk'%(sec,mk),'wb'));print(sec,mk,'done',len(out),flush=True)
