"""export three overlapping parts of the 2010-2020 prices for the independent program, and my own signals of the same years"""
import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from whole import *
F='../indep2/';P3=(('gold_p1','2010-03-01','2014-06-01','2011-05-01'),('gold_p2','2012-10-01','2017-09-01','2014-06-01'),('gold_p3','2016-03-01','2021-01-01','2017-09-01'))
X=data('XK:2004-06:2025-09');t=X['t']
for n,a,b,c in P3:
    k=(t>=u(a))&(t<u(b));np.savez(F+n+'.npz',**{q:X[q][k] for q in('t','o','h','l','c','sp')});print(n,k.sum())
sp=T['x']-T['d']*T['risk'];k=(T['t']>=u('2011-05-01'))&(T['t']<u('2021-01-01'));i=T['i'][k]
np.savez('m17/mine_1120.npz',ts=B['t'][i],d=T['d'][k],s=s[k],stop=sp[k],x=T['x'][k],r=T['r'][k],c=T['c'][k],q=q50[i]*1.,f=f8[i],C=C[i],y=y[i],y6=y6[i],y12=y12[i]);print('mine',k.sum(),'stars',s[k].sum(),'sell stars',(s[k]&(T['d'][k]<0)).sum())
