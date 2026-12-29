"""the FINAL design unchanged on silver and currencies, 15m. usage omfin.py MARKET..."""
import sys,warnings;warnings.filterwarnings('ignore')
_a=sys.argv[1:];sys.argv=[sys.argv[0]]
from yr15 import *
from rules import rmax_,rmin_,edges
sg=lambda x:np.sign(np.nan_to_num(x))
def fin(nm,sec=900):
    B=tf(nm,sec);P,_,nd,_=parts_(nm,sec);C=calm_(nm,14,250,sec);y=year_(nm,sec);d=sg(y);ag=(nd>=250)&(d!=0)&(sg(year_(nm,sec,60))==d)&(sg(year_(nm,sec,120))==d);f=np.clip(score_(nm,'raw.5',RN,sec),-.5,.5);c=CL(nm,sec);H=rmax_(c,50);L=rmin_(c,50);q=np.where(H>L,(B['c']-L)/np.maximum(H-L,1e-9)-.5,0)
    st=ag&(abs(y)>=.8)&(C<1)&(f*d>=.37);T=walk_(nm,edges(ag&(q>=.4-1e-9)&(d>0),ag&(q<=-.4+1e-9)&(d<0),16),('low',100,0.),sec);return T,st[T['i']],B
for m in _a:
    nm=MKT[m];T,s,B=fin(nm);yy=(B['t'][-1]-T['t'][0])/31557600
    for n,k in(('STAR',s),('DOT ',~s)): print('%-7s %s %4.0f a year %s | before costs %+.2f %+.2f %+.2f'%(m,n,k.sum()/yy,txt(T,k),*[np.nanmean(T['r'][k,q]) if k.any() else np.nan for q in range(3)]),flush=True)
    np.savez('m17/omf_%s.npz'%m,s=s,**{k:np.asarray(v) for k,v in T.items()})
