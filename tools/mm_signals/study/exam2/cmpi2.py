from exam import *
import pandas as pd
from fractions import Fraction
u=lambda s:int(np.datetime64(s,'s').astype('int64'))
for f,nm,a,b in(('gold_2011_2014','OLD','2011-01-01','2015-01-01'),('gold_2021_2026','NEW','2021-01-01','2027-01-01')):
    c=CL(nm,900);v=vote(c,*D6);p=rpos(c,50);r=rval(c);l=last(c,500);tt=c.B['t'];H=rmax_(c,50);L=rmin_(c,50)
    for lo,ln in((0.,'0'),(.6,'0.6'),(1.,'1.0')):
        T=runx(900,S_(lo),{'x':(nm,u(a),u(b))})['x'];w=T['valid'];t=tt[T['i']][w]
        d=pd.read_csv(f'../indep/out_{f}_{ln}.csv');A={(int(x.candle_open),int(x.side)) for x in d.itertuples()};M={(int(t[j]),int(T['d'][w][j])) for j in range(len(t))}
        for k in sorted(A^M):
            i=int(np.searchsorted(tt,k[0]));q=Fraction(int(round((c.B['c'][i]-L[i])*2000)),int(round((H[i]-L[i])*2000)))
            print(f,ln,'mine' if k in M else 'agent',str(np.datetime64(k[0],'s')),'side',k[1],'vote %.3f'%v[i],'rest %.4f'%r[i],'last',l[i],'place',repr(p[i]+.5),'exact',q,float(q),'candle before place',repr(p[i-1]+.5))
