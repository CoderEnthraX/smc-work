"""signals of the last two years, FxPro until 2 Oct 2026, then the user's OANDA file; state today"""
from yr15 import *
import lib
def _now():
    A=tf('NEW',900);O=data('OANDA');cut=u('2026-10-02T21:00:00');k=O['t']>=cut;f=lambda x,y:np.r_[A[x],O[y][k]];return dict(t=f('t','t'),o=f('o','o'),h=f('h','h'),l=f('l','l'),c=f('c','c'),v=np.r_[A['v'],O['v'][k]],sp=np.r_[A['sp'],np.full(k.sum(),.30)])
_mk0=lib._mk
def _mk1(name): return _now() if name=='NOW' else _mk0(name)
lib._mk=_mk1
nm='NOW'
import datetime as dt
ist=lambda t:(dt.datetime.fromtimestamp(int(t),dt.timezone.utc)+dt.timedelta(minutes=330)).strftime('%a %d %b %Y %H:%M')
B=tf(nm,900);f=score_(nm,'raw.5',RN);C=calm_(nm);y=year_(nm);print('candles until',ist(B['t'][-1]))
D=T=walk_(nm,sig_(nm,'raw.5',RN,.37,1.,1));S_=walk_(nm,sig_(nm,'raw.5',RN,.42,1.,1));g=(T['t']>=u('2024-12-01'));star=set(S_['i'][(y[S_['i']]*S_['d']>=1.25)])
def out(T,j,q): r=T['r'][j,q];return 'open' if np.isnan(r) else 'won' if r>0 else 'lost'
for j in np.flatnonzero(g):
    i=T['i'][j];ym=y[i]*T['d'][j]
    if ym>=.8: print(ist(B['t'][i]+900),'BUY ' if T['d'][j]>0 else 'SELL','STAR' if i in star else 'dot ','place %3.0f%% calm %.2f year %+.2f entry %.2f stop %.2f risk %.1f | 1R %s 2R %s 3R %s'%(100*(f[i]+.5),C[i],y[i],T['x'][j],T['x'][j]-T['d'][j]*T['risk'][j],T['risk'][j],out(T,j,0),out(T,j,1),out(T,j,2)))
day=B['day'];s=np.flatnonzero(np.r_[day[1:]!=day[:-1],True]);print('state at the day ends (every 5th day of the last 12 months): place, calm, year')
for i in s[-262::8]: print(ist(B['t'][i]),'close %.0f place %3.0f%% calm %.2f year %+.2f'%(B['c'][i],100*(f[i]+.5),C[i],y[i]))
