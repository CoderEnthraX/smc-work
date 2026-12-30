# v1.10 rules (ref20) on the new data: what ours shows at the candidate replay moments
import sys;sys.path.insert(0,'/home/user/smc-work/tools/mm_signals/tests20');sys.path.insert(0,'/home/user/smc-work/tools/mm_signals/tests20/cont_search')
sys.path.insert(0,'/tmp/claude-0/s/626716654269/scratchpad/c20')
import new,ref20 as N,numpy as np,pandas as pd
class R:pass
Q=[(1,'29 13:33'),(1,'30 01:13'),(1,'30 14:02'),(1,'30 18:38'),(3,'29 20:57'),(3,'30 14:06'),(3,'30 18:30'),(5,'29 18:20'),(5,'29 22:00'),(5,'30 18:25'),(15,'29 23:00'),(15,'30 00:45'),(15,'30 15:00'),(15,'30 18:15'),(30,'30 14:00'),(30,'30 18:00'),(60,'30 05:30'),(60,'30 17:30'),(120,'30 11:30'),(120,'30 15:30'),(180,'30 15:30'),(240,'30 11:30')]
for n in sorted({q[0] for q in Q}):
    y=new.agg(n).iloc[-6500:];r=R();r.o,r.h,r.l,r.c=[y[q].values.astype(float) for q in('open','high','low','close')];r.t=y.index.tz_convert('UTC').as_unit('ns');p=np.r_[r.c[0],r.c[:-1]];r.tr=np.maximum(r.h,p)-np.minimum(r.l,p)
    k={1:'1m',3:'3m',5:'5m',15:'15m',30:'30m',60:'1h',120:'2h',180:'3h',240:'4h'}[n];S=N.states(r,k,.00001,10,cont=dict(N.CONT))
    f=lambda z:None if z is None else ('CONT' if z[6] else 'MAIN',z[0],'%.5f %.5f'%(z[1],z[2]),('wait','run','TP','SL')[z[4]],y.index[z[5]].strftime('%d %H:%M'))
    for m,t in Q:
        if m==n:
            i=y.index.searchsorted(pd.Timestamp('2026-12-'+t,tz='Asia/Kolkata'));s=S[i];print(k,t,len(y),'now',f(s['z']),'| last',f(s['last']),'| arm',s['arm'] and s['arm'][:2])
