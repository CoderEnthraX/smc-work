"""wider rule: STATE (calm, 1-year move >= Y, price in the upper part of its last 20 days) + 15m trigger. usage wide.py PERIOD part"""
import warnings;warnings.filterwarnings('ignore')
from yr15 import *
lb=sys.argv[1].replace('_',' ');nm,a,b=PER[lb];W_=sys.argv[2] if len(sys.argv)>2 else 'main'
B=tf(nm,900);P,a_,nd,_=parts_(nm);C=calm_(nm);y=year_(nm);d=np.sign(np.nan_to_num(y));t=B['t'];ok=(nd>=250)&(t>=u(a))&(t<u(b));c=CL(nm,900);cl=B['c'];f8=np.clip(score_(nm,'raw.5',RN),-.5,.5)
def st_(Y=.8,p=.1,calm=1.,rn='r20'): return ok&(abs(y)>=Y)&(C<calm)&(np.nan_to_num(P[rn],nan=-9)*d>=p)
def pl(n): H=rmax_(c,n);L=rmin_(c,n);return np.where(H>L,(cl-L)/np.maximum(H-L,1e-9)-.5,0)*d
def brk(n): H=lag(rmax_(c,n),1);L=lag(rmin_(c,n),1);return np.where(d>0,cl>H,cl<L)
def go(tag,m,trig,cool=16,st=('low',100,0.),pr=True):
    T=walk_(nm,edges(m&trig&(d>0),m&trig&(d<0),cool),st)
    if pr: print('%-12s %-46s days %4d '%(lb,tag,len(np.unique(B['day'][T['i']]))),txt(T),flush=True)
    return T
M0=st_();TR=pl(50)>=.4
if W_=='main':
    T=go('BASE state + place50 >= 90%',M0,TR);print('     buys',txt(T,T['d']>0));print('     sells',txt(T,T['d']<0))
    for q in(0,1,2): print('     one trade at a time, target %dR'%(q+1),txt(T,one_at(T,q,nm,np.ones(len(T['t']),bool))))
    go('strong: 1y >= 1.25',st_(1.25),TR);T2=go('star: BASE and 8 ranges >= 87%',M0&(f8*d>=.37),TR);go('star2: 8 ranges >= 87%, 1y >= 1.25',st_(1.25)&(f8*d>=.37),TR)
    for q in(0,1,2): print('     star one trade at a time, target %dR'%(q+1),txt(T2,one_at(T2,q,nm,np.ones(len(T2['t']),bool))))
    go('BASE without star candles',M0&(f8*d<.37),TR)
    for q in(0,1):
        s='     %dR by year:'%(q+1);yy=T['t'].astype('datetime64[s]').astype('datetime64[Y]').astype(int)+1970
        for z in np.unique(yy): k=(yy==z)&~np.isnan(T['r'][:,q]);s+=' %02d:%d %.0f%% %+.2f'%(z%100,k.sum(),100*(T['r'][k,q]>0).mean() if k.any() else np.nan,(T['r'][:,q]-T['c'])[k].mean() if k.any() else np.nan)
        print(s)
if W_=='trig':
    for n in(20,30,40,75,100,150): go(f'place{n} >= 90%',M0,pl(n)>=.4)
    for z in(.25,.35,.45): go(f'place50 >= {50+100*z:.0f}%',M0,pl(50)>=z)
    for n in(20,50,100,200): go(f'close beyond the last {n} candles',M0,brk(n))
    go('place today >= 90%',M0,P['day']*d>=.4);go('place today+yday+week average >= 87%',M0,(np.clip(P['day'],-.5,.5)+np.clip(P['yday'],-.5,.5)+np.clip(P['week'],-.5,.5))/3*d>=.37)
    for k in(1,8,32,96): go(f'pause {k} candles',M0,TR,k)
if W_=='stat':
    for Y in(.4,.6,1.,1.25,1.5): go(f'1y >= {Y}',st_(Y),TR)
    for p in(-.1,0.,.2,.3,.4): go(f'place of 20 days >= {50+100*p:.0f}%',st_(p=p),TR)
    for r in('r10','r50','r100'): go(f'place of {r[1:]} days >= 60%',st_(rn=r),TR)
    for q in(.8,.9,1.1,1.2): go(f'calm < {q}',st_(calm=q),TR)
    for s in(('low',50,0.),('low',200,0.),('atr',5.),('atr',8.)): go(f'stop {s}',M0,TR,st=s)
    go('CONTROL not calm',ok&(abs(y)>=.8)&(C>=1)&(P['r20']*d>=.1),TR);go('CONTROL 1y < .8',ok&(abs(y)<.8)&(C<1)&(P['r20']*d>=.1),TR);go('CONTROL place of 20 days < 60%',ok&(abs(y)>=.8)&(C<1)&(P['r20']*d<.1),TR);go('CONTROL no state at all',ok,TR);go('CONTROL opposite side, stop 8 ATR',M0,TR,st=('atr',8.),pr=False)
