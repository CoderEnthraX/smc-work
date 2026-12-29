"""a middle grade: the star on 120 / 60 days in the direction of the year, on candles that are not a star. usage mid.py PERIOD"""
import sys
sys.argv=[sys.argv[0],sys.argv[1],'mid']
from fin import *
d_,dot,star,t_=rule();y20=year_(nm,900,20);y60=year_(nm,900,60);y120=year_(nm,900,120)
def calmk(a,b): D,ix=daily(B); return None
B_=B;P8=lambda ks:np.mean([np.clip(P[k],-.5,.5) for k in ks],0)
import inspect
A14=a_ if isinstance(a_,np.ndarray) else None
D,ix=daily(B);tr1=np.abs(np.diff(np.log(D['c']),prepend=np.log(D['c'][0])))
def cal2(a,b): return (lag(sma(tr1,a),1)/np.maximum(lag(sma(tr1,b),1),1e-12))[ix]
R7=('day','yday','week','r10','r20','r50','r100');R6=R7[:-1]
print(lb,'range names',[k for k in P][:12])
for tag,mv,ks,cb,sm in(('120-day copy',y120,R7,120,(y20,y60)),('60-day copy',y60,R6,60,(y20,))):
    d2=np.sign(np.nan_to_num(mv));a=np.ones(len(d2),bool)
    for z in sm: a&=sg(z)==d2
    k=ok&(d2!=0)&a&(abs(mv)>=.8)&(cal2(14,cb)<1)&(P8(ks)*d2>=.37)
    yr1=sg(y)==d2
    for tg,m in(('all',k),('with the year, not a star',k&yr1&~star),('against the year',k&~yr1)):
        q=(q50*d)*d2;T=tr_(d2,m,q>=.4);show_(f'{tag} {tg}',T)
        if 'not a star' in tg:
            show_('   buys',T,T['d']>0);show_('   sells',T,T['d']<0)
