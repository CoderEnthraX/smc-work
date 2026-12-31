import pandas as pd,numpy as np,os
q=np.load('/home/user/smc-work/tools/data/gold_m1_utc.npz');k=[x for x in q.files];t=q['t'] if 't' in k else None
import eng as E,cont as C
for tf in '1m 5m 15m 30m 1h 2h 3h 4h'.split():
    D=pd.read_pickle('../mt/%s.pkl'%tf);tt=pd.DatetimeIndex(D.t).tz_convert('UTC').as_unit('s').asi8
    j=np.searchsorted(C.day,C.lo(tt))-1;p=lambda m:C.dc[np.maximum(j-m+1,0)];c=D.en.values
    T=np.where((c>p(60))&(c>p(120))&(c>p(250)),1,np.where((c<p(60))&(c<p(120))&(c<p(250)),-1,0));g=T*D.d.values;ok=tt<C.day.max()*86400+10**12;yr=pd.DatetimeIndex(D.t).year
    for nm,m in(('all',g>-9),('with',g==1),('neutral',g==0),('against',g==-1)):
        x=D[m];print('%-4s %-8s n%5d '%(tf,nm,len(x)),' '.join('%dR %3.0f%% %+.2f'%(r,100*(x['r%d'%r]==1).sum()/max((x['r%d'%r]!=0).sum(),1),x['r%dn'%r].mean()) for r in(1,2,3)),' halves 2R %+.2f %+.2f'%(D[m&(yr<=2023)].r2n.mean(),D[m&(yr>2023)].r2n.mean()),' buys %.0f%%'%(100*(x.d==1).mean()))
print(pd.to_datetime(C.day[-1]*86400-345600+3*86400+17*3600,unit='s'))
