import sys,numpy as np,pandas as pd,eng as E,cont as C
rng=np.random.default_rng(1)
for sec in map(int,sys.argv[1].split(',')):
    acc={}
    for t,O,H,L,S,st,en,o,h,l,c in E.series(sec):
        n=len(c);pc=np.r_[c[0],c[:-1]];at=E.wma(np.maximum(h,pc)-np.minimum(l,pc),14);d=np.diff(E.wma(c,14),prepend=np.nan);u=d>1e-7*c;v=d<-1e-7*c;tu=u&~np.r_[False,u[:-1]];td=v&~np.r_[False,v[:-1]]
        ok,T=C.big(t[en-1],c);y=(pd.DatetimeIndex(pd.to_datetime(t[st],unit='s')).year.values-2004).astype(np.int64);sp=60000 if sec<900 else 10**9
        B,D,F=E.events(h,l,E.roll(h,360,1),E.roll(l,360,-1));A=C.sig(B,D,h,l,c,at,tu,td,2.,True)
        w=ok[A[:,0]]&(T[A[:,0]]==A[:,2])
        i=np.flatnonzero(ok&(T!=0));i=i[(i>60)&(i<n-2)];i=np.sort(rng.choice(i,min(len(i),30000),replace=False))
        def mk(i,s):
            lw=np.array([k-49+np.argmin(l[k-49:k+1]) if g==1 else k-49+np.argmax(h[k-49:k+1]) for k,g in zip(i,s)]);return np.c_[i,lw,s].astype(np.int64)
        for g,a in(('signal',A[w]),('random with',mk(i,T[i].astype(int))),('rnd buy',mk(i[T[i]==1],T[i[T[i]==1]].astype(int))),('rnd sell',mk(i[T[i]==-1],T[i[T[i]==-1]].astype(int)))):
            E.score(a,O,H,L,S,en,h,l,np.nan_to_num(at),y,23,sp,acc.setdefault(g,np.zeros((23,14))))
    for g,R in acc.items():
        q=R.sum(0);print(sec//60,g,int(q[9]),*['%.1f'%(100*q[3*k+1]/max(q[3*k],1)) for k in range(3)],*['%+.3f'%(q[3*k+2]/max(q[3*k],1)) for k in range(3)])
