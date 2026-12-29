"""star phases (star signals less than 10 days apart = one phase) and share of time the star state / dot direction is on. usage runs.py PERIOD"""
import sys
sys.argv=[sys.argv[0],sys.argv[1],'runs']
from acm import *
from fin import *
import datetime as dt
d_,dot,star,t_=rule();T=tr_(d_,dot,t_);s=star[T['i']];ist=lambda t:(dt.datetime.fromtimestamp(int(t),dt.timezone.utc)+dt.timedelta(minutes=330)).strftime('%d %b %Y')
yy=np.array([np.datetime64(int(x),'s') for x in B['t']]).astype('datetime64[Y]').astype(int)+1970
print(lb,'share of candles by year: star state / direction (dot possible)',' '.join('%d %.0f/%.0f%%'%(q,100*star[ok&(yy==q)].mean(),100*dot[ok&(yy==q)].mean()) for q in np.unique(yy[ok])),'| all %.0f/%.0f%%'%(100*star[ok].mean(),100*dot[ok].mean()))
k=np.flatnonzero(s);g=np.flatnonzero(np.r_[True,np.diff(T['t'][k])>10*86400]);print(' phases',len(g))
for a,b in zip(g,np.r_[g[1:],len(k)]):
    z=k[a:b];r=T['r'][z];print('  %s - %s %s %3d stars | 1R %d of %d, 2R %d of %d, 3R %d of %d | price %.0f -> %.0f'%(ist(T['t'][z[0]]),ist(T['t'][z[-1]]),'BUY ' if T['d'][z[0]]>0 else 'SELL',len(z),(r[:,0]>0).sum(),(~np.isnan(r[:,0])).sum(),(r[:,1]>0).sum(),(~np.isnan(r[:,1])).sum(),(r[:,2]>0).sum(),(~np.isnan(r[:,2])).sum(),T['x'][z[0]],T['x'][z[-1]]))
