"""why was there no star in 2026: share of 15m candles with every fact true, per quarter; also how often each fact alone blocked a dot from being a star"""
import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from whole import *
t=B['t'];same=(d!=0)&(sg(y6)==d)&(sg(y12)==d);F={'direction':same,'strong year':abs(y)>=.8,'calm':C<1,'near highs/lows 87%':f8*d>=.37}
for a,b in(('2024-01-01','2025-01-01'),('2025-01-01','2026-01-01'),('2026-01-01','2026-02-01'),('2026-02-01','2026-05-01'),('2026-05-01','2026-08-01'),('2026-08-01','2026-10-01'),('2026-10-01','2026-12-23')):
    k=(t>=u(a))&(t<u(b));print(a,b,' '.join('%s %.0f%%'%(n,100*f[k].mean()) for n,f in F.items()),'| all %.1f%%'%(100*star[k].mean()),'calm value %.2f .. %.2f'%(np.nanmin(C[k]),np.nanmax(C[k])),'year %.2f .. %.2f'%(np.nanmin(y[k]),np.nanmax(y[k])))
k=(T['t']>=u('2026-01-01'));i=T['i'][k];print('2026 dots',k.sum(),'| not a star because: strong year %d, calm %d, near highs %d'%((abs(y[i])<.8).sum(),(C[i]>=1).sum(),(f8[i]*d[i]<.37).sum()),'| only one of them missing: strong year %d, calm %d, near highs %d'%(((abs(y[i])<.8)&(C[i]<1)&(f8[i]*d[i]>=.37)).sum(),((abs(y[i])>=.8)&(C[i]>=1)&(f8[i]*d[i]>=.37)).sum(),((abs(y[i])>=.8)&(C[i]<1)&(f8[i]*d[i]<.37)).sum()))
