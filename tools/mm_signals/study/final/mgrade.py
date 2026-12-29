"""grade the 15m gold signals with the model that learned only from 57 other markets (daily, test years left out; m17/tr_gbm5.npy = prediction for gold per futures day). usage mgrade.py PERIOD"""
import sys,io,contextlib
sys.argv=[sys.argv[0],sys.argv[1],'mg']
with contextlib.redirect_stdout(io.StringIO()):
    from acm import *
    from fin import *
    from law import calc
G=calc('GOLD');tG=G['t'].astype('datetime64[D]');Pg=np.load('m17/tr_gbm5.npy');Pl=np.load('m17/tr_lin5.npy');assert len(Pg)==len(tG)
d_,dot,star,t_=rule();day=B['day'];ND=np.array([np.datetime64(int(x),'s') for x in B['t']]).astype('datetime64[D]')
# last futures day strictly before the New York trading day of the candle
ny=(np.asarray(data(nm)['ny'])[np.minimum(B['i1']-1,len(data(nm)['t'])-1)]+25200).astype('datetime64[s]').astype('datetime64[D]') if 'ny' in data(nm) else ND
j=np.searchsorted(tG,ny)-1;fr=(ny-tG[np.maximum(j,0)]).astype(int);g=(j>=0)&(fr<=6)
mg=np.where(g,Pg[np.maximum(j,0)],np.nan);ml=np.where(g,Pl[np.maximum(j,0)],np.nan)
q50=pl(50)*d  # pl gives place * year direction
def series(dr,cond): return walk_(nm,edges(cond&(dr>0),cond&(dr<0),16),('low',100,0.))
raw=pl(50)*d;print(lb,'model days available %.0f%% of the candles, last day'%(100*np.isfinite(mg[ok]).mean()),tG[-1])
T=tr_(d_,dot,t_);s=star[T['i']];x=mg[T['i']]*T['d'];z=ml[T['i']]*T['d'];h=np.isfinite(x)
print('  dots + stars with a model grade',txt(T,h));print('  star                            ',txt(T,h&s))
qs=np.nanquantile(np.abs(mg[ok]),[.5,.7,.8,.9,.95])
for a,b in((-9,0),(0,.03),(.03,.06),(.06,.09),(.09,.13),(.13,9)): print('  model with the signal %5.2f .. %5.2f all %s | stars %d | not stars %s'%(a,b,txt(T,h&(x>=a)&(x<b)),(h&s&(x>=a)&(x<b)).sum(),txt(T,h&~s&(x>=a)&(x<b))))
o=np.sort(x[h])[::-1];k=int((h&s).sum());th=o[k-1] if k else 9;print('  as many signals as stars, best model grade (>= %.3f)'%th,txt(T,h&(x>=th)));o=np.sort(z[h])[::-1];th=o[k-1] if k else 9;print('  the same with the linear model   ',txt(T,h&(z>=th)))
# direction by the model itself, trigger 90 %, no trend facts
for th in(.05,.08,.12,.16):
    dm=np.where(np.isfinite(mg)&(abs(mg)>=th)&ok,np.sign(np.nan_to_num(mg)),0);U=series(dm,(dm!=0)&(raw*dm>=.4-1e-9));print('  direction = model, strength >= %.2f'%th,txt(U),'| also a star %d'%star[U['i']].sum())
