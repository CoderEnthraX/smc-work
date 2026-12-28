"""is the bad exam result real? the same hidden years from the second source; and holes in the data"""
from exam import *
u=lambda s:int(np.datetime64(s,'s').astype('int64'))
P1={'15':('OLD',u('2015-01-01'),u('2016-01-01')),'16':('OLD',u('2016-01-01'),u('2017-01-01')),'17':('OLD',u('2017-01-01'),u('2018-01-01')),'18a':('OLD',u('2018-01-01'),u('2018-06-15'))}
P2={k:('EJ_XAUUSD:2014:2018',a,b) for k,(n,a,b) in P1.items()}
for lo,n in((1.,'strong'),(.6,'normal')):
    A=runx(900,S_(lo),P1);B=runx(900,S_(lo),P2);sc(f'{n} Dukascopy minutes',A);sc(f'{n} ejtrader 15m candles',B)
    print('   same signal within 2 h: %.0f%%'%(100*np.mean([np.abs(B[e]['t']-q).min()<=7200 for e in A for q in A[e]['t']])))
d=data('OLD');m=d['t'].astype('datetime64[s]').astype('datetime64[M]');q,k=np.unique(m,return_counts=True);z={str(a):int(b) for a,b in zip(q,k)}
print('minutes per month, smallest:',sorted((v,a) for a,v in z.items())[:8],'typical',int(np.median(k)))
