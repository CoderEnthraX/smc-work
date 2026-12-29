"""the two remaining pieces for the independent program: Nov 2020 - Jan 2022 and Sep - Dec 2026, from the continuous series"""
import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from whole import *
F='../indep2/'
for n,a,b in(('gold_p4','2019-09-15','2022-03-01'),('gold_p5','2025-07-01','2026-12-30')):
    k=(M['t']>=u(a))&(M['t']<u(b));np.savez(F+n+'.npz',**{q:M[q][k] for q in('t','o','h','l','c','sp')});print(n,k.sum())
sp=T['x']-T['d']*T['risk'];i=T['i'];np.savez('m17/mine_all.npz',ts=B['t'][i],d=T['d'],s=s,stop=sp,x=T['x'],r=T['r'],c=T['c'],q=q50[i]*1.,f=f8[i],C=C[i],y=y[i],y6=y6[i],y12=y12[i]);print('mine',len(i))
