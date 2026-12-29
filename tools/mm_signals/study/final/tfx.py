"""final design on other chart timeframes, the chart's own candles for trigger (n50) and stop (n100). usage tfx.py PERIOD sec..."""
import sys,os,warnings;warnings.filterwarnings('ignore')
_a=sys.argv[1:];sys.argv=[sys.argv[0]]
from yr15 import *
from rules import rmax_,rmin_,edges
lb=_a[0].replace('_',' ');nm,a,b=PER[lb]
sg=lambda x:np.sign(np.nan_to_num(x))
def des(nm,sec,n50=50,n100=100,cool=16,y0=.8):
    B=tf(nm,sec);P,_,nd,_=parts_(nm,sec);C=calm_(nm,14,250,sec);y=year_(nm,sec);d=sg(y);ok=(nd>=250)&(B['t']>=u(a))&(B['t']<u(b))&(d!=0)
    ag=ok&(sg(year_(nm,sec,60))==d)&(sg(year_(nm,sec,120))==d);f=np.clip(score_(nm,'raw.5',RN,sec),-.5,.5)
    st=ag&(abs(y)>=y0)&(C<1)&(np.nan_to_num(P['r20'],nan=-9)*d>=.1)&(f*d>=.37);c=CL(nm,sec);H=rmax_(c,n50);L=rmin_(c,n50);q=np.where(H>L,(B['c']-L)/np.maximum(H-L,1e-9)-.5,0)*d
    T=walk_(nm,edges(ag&(q>=.4-1e-9)&(d>0),ag&(q>=.4-1e-9)&(d<0),cool),('low',n100,0.),sec);return T,st[T['i']],B
if __name__=='__main__':
    for sec in map(int,_a[1:]):
        for tag,k in(('own 50 / 100 candles',{}),)+((('same hours as 15m',dict(n50=max(2,50*900//sec),n100=max(3,100*900//sec),cool=max(1,16*900//sec))),) if sec!=900 else ()):
            T,s,B=des(nm,sec,**k);yy=(T['t'][-1]-T['t'][0])/31557600
            print('%-12s %5s %-22s STAR %3.0f/y'%(lb,{60:'1m',180:'3m',300:'5m',900:'15m',1800:'30m',3600:'1h',7200:'2h',14400:'4h',86400:'1D'}[sec],tag,s.sum()/yy),txt(T,s),'risk %.2f%%'%(100*np.nanmedian((T['risk']/T['x'])[s]) if s.any() else np.nan),flush=True)
            print('%-12s %5s %-22s DOT  %3.0f/y'%('','','',(~s).sum()/yy),txt(T,~s),'risk %.2f%%'%(100*np.nanmedian((T['risk']/T['x'])[~s])),flush=True)
