"""dot = last 60, 120 and 250 days all point the same way + 15m close in the top 10% of its last 50 candles; star = the state. usage dot3.py PERIOD"""
from base1 import *
y60=year_(nm,900,60);y120=year_(nm,900,120);sg=lambda x:np.sign(np.nan_to_num(x))
AG=ALLK&(sg(y60)==d)&(sg(y120)==d);ST=st_()
def side(T): print('     buys ',txt(T,T['d']>0));print('     sells',txt(T,T['d']<0),flush=True)
def oa(T):
    for q in(0,1,2): print('     one trade at a time, target %dR'%(q+1),txt(T,one_at(T,q,nm,np.ones(len(T['t']),bool))),flush=True)
T=go('1y sign + strength',ALLK,TR);side(T)
T=go('60+120+250 agree + strength',AG,TR);side(T);yrs(T,0);yrs(T,1);oa(T)
T=go('  not all agree',ALLK&~AG,TR);side(T)
T=go('  agree, outside the state',AG&~ST,TR);side(T)
T=go('  agree, calm < 1.2',AG&(C<1.2),TR);side(T)
T=go('  agree, calm < 1.2, upper half of 20 days',AG&(C<1.2)&(P['r20']*d>=0),TR);side(T)
T=go('  agree, not in the state, upper half of 20 days',AG&~ST&(P['r20']*d>=0),TR);side(T)
T=go('  state and agree',AG&ST,TR);side(T);oa(T)
T=go('  state, not agree',ST&~AG,TR)
