"""the state of the five facts at the end of each of the last New York days of the user's OANDA file"""
import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from whole import *
import datetime as dt
t=B['t'];ist=lambda t:(dt.datetime.fromtimestamp(int(t),dt.timezone.utc)+dt.timedelta(minutes=330)).strftime('%a %d %b %Y %H:%M')
D,ix=daily(B)
n=len(t);dd=ix[np.arange(n)];e=np.flatnonzero(np.r_[dd[1:]!=dd[:-1],True]);e=e[e>=n-96*25]
same=(d!=0)&(sg(y6)==d)&(sg(y12)==d)
for i in e: print(ist(t[i]+900),'IST close %.2f'%B['c'][i],'dir %+d same %d'%(d[i],same[i]),'year %.2f'%y[i],'calm %.2f'%C[i],'place %.2f'%f8[i],'star',int(star[i]))
k=(t>=u('2026-10-01'));print('since 1 Oct: strongest sell year',np.nanmin(y[k]),'on',ist(t[k][np.nanargmin(y[k])]),'candles with year <= -0.8:',int((y[k]<=-.8).sum()),'and calm:',int(((y[k]<=-.8)&(C[k]<1)).sum()),'and place:',int(((y[k]<=-.8)&(C[k]<1)&(f8[k]<=-.37)).sum()))
