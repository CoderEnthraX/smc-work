import numpy as np,pandas as pd,eng as E,cont as C
for t,O,H,L,S,st,en,o,h,l,c in E.series(14400):
    n=len(c);pc=np.r_[c[0],c[:-1]];at=E.wma(np.maximum(h,pc)-np.minimum(l,pc),14);w=E.wma(c,14);d=np.diff(w,prepend=np.nan);u=d>1e-7*c;v=d<-1e-7*c;tu=u&~np.r_[False,u[:-1]];td=v&~np.r_[False,v[:-1]]
    ok,T=C.big(t[en-1],c);ts=pd.to_datetime(t[st],unit='s');k=ts>='2026-03-01'
    print(pd.Series(c,ts)[k].resample('10D').last().round(0).to_string());print(pd.Series(T,ts)[k].resample('10D').last().to_string())
    B,D,F=E.events(h,l,E.roll(h,120,1),E.roll(l,120,-1))
    for x in(2.,):
        A=C.sig(B,D,h,l,c,at,tu,td,x,True)
        for i,s,g in A:
            if ts[i]>=pd.Timestamp('2026-03-01'):print(ts[i],'BUY' if g==1 else 'SELL','%.0f stop %.0f bigtrend %d'%(c[i],(l if g==1 else h)[s],T[i]))
