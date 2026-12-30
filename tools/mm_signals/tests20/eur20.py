# the separate rules of v1.9 and v1.10 on the user's EURUSD candles (MT5 + HeatCharting) at all photo moments, several history lengths and tiny feed differences
import sys,importlib.util as U;sys.path.insert(0,'../c20')
import numpy as np,pandas as pd
from concurrent.futures import ProcessPoolExecutor
from a6 import ST
import ref20 as N,a3b
from eng import agg,m1
L={1:(5000,6000,7000),3:(5000,6000,7000),5:(5000,6000,7000),15:(4000,5000,5600),60:(1100,1300,1450)}
class R_:pass
def rr(y):
    r=R_();r.o,r.h,r.l,r.c=[y[q].values.astype(float) for q in('open','high','low','close')];r.t=y.index.tz_convert('UTC').as_unit('ns');p=np.r_[r.c[0],r.c[:-1]];r.tr=np.maximum(r.h,p)-np.minimum(r.l,p);return r
def job(a):
    n,seed,ln,gap=a;y=agg(a3b.patched(seed or None),n).iloc[-ln:];r=rr(y);k={1:'1m',3:'3m',5:'5m',15:'15m',60:'1h'}[n];kw={} if gap else {}
    S=N.states(r,k,.00001,10,cont=dict(N.CONT,gap=gap) if gap else None,keep=1 if gap else 0);o=[]
    for m,t,kd,d,e in ST:
        if m!=n:continue
        i=y.index.searchsorted(pd.Timestamp('2026-12-'+t,tz='Asia/Kolkata'));s=S[i];z=s['z'];g=(('C' if z[6] else 'R' if z[4] else 'W'),z[0],z[1]) if z else ('A',s['arm'][0],s['arm'][1]) if s['arm'] else None
        o.append((g is None) if kd=='-' else bool(g) and (g[0] in 'AW' if kd=='A' else g[0]==kd) and g[1]==d and abs((g[2]-1.06)*1e5-e)<=(30 if kd=='C' else 1))
    return n,gap,o
if __name__=='__main__':
    J=[(n,s,l,g) for n in L for s in range(0,5) for l in L[n] for g in(0,7,8,9)];A={}
    with ProcessPoolExecutor(4) as p:
        for n,g,o in p.map(job,J,chunksize=4):A.setdefault((g,n),[]).append(o)
    for g in(0,7,8,9):
        v=np.concatenate([np.mean(A[g,n],axis=0) for n in L]);print('v1.9 ' if not g else 'v1.10 gap %d'%g,'%.1f of %d'%(v.sum(),len(v)),(v*100).round().astype(int))
