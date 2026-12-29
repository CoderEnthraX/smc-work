"""final design on the 21-year series, other chart timeframes with their own candles. usage wholetf.py sec..."""
import sys,io,contextlib
secs=list(map(int,sys.argv[1:]));sys.argv=[sys.argv[0]]
with contextlib.redirect_stdout(io.StringIO()):
    from whole import *
def des(sec):
    B=tf(nm,sec);P,_,nd,_=parts_(nm,sec);C=calm_(nm,14,250,sec);y=year_(nm,sec);d=sg(y);ag=(nd>=250)&(d!=0)&(sg(year_(nm,sec,60))==d)&(sg(year_(nm,sec,120))==d);f=np.clip(score_(nm,'raw.5',RN,sec),-.5,.5);c=CL(nm,sec);H=rmax_(c,50);L=rmin_(c,50);q=np.where(H>L,(B['c']-L)/np.maximum(H-L,1e-9)-.5,0)
    st=ag&(abs(y)>=.8)&(C<1)&(f*d>=.37);T=walk_(nm,edges(ag&(q>=.4-1e-9)&(d>0),ag&(q<=-.4+1e-9)&(d<0),16),('low',100,0.),sec);return T,st[T['i']]
for sec in secs:
    T,s=des(sec);yy=(M['t'][-1]-u('2005-06-20'))/31557600
    for n,m in(('STAR',s),('DOT ',~s)): print('%4d min %s %4.0f a year %s stop %.2f%%'%(sec//60,n,m.sum()/yy,txt(T,m),100*np.nanmedian((T['risk']/T['x'])[m])),flush=True)
