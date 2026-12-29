"""the wider state: calm + strong 1-year move + price in the upper 40% of its last 20 days (buy; sells mirrored). any 15m candle, one entry a day, v1.0 arrows, pullback triggers. usage state.py PERIOD"""
import warnings;warnings.filterwarnings('ignore')
from yr15 import *
from lib import arrows
lb=sys.argv[1].replace('_',' ');nm,a,b=PER[lb]
B=tf(nm,900);P,a_,nd,_=parts_(nm);C=calm_(nm);y=year_(nm);f=score_(nm,'raw.5',RN);d=np.sign(np.nan_to_num(y));n=len(d);t=B['t'];ok=(nd>=250)&(t>=u(a))&(t<u(b))
def S(ymin,p20=.1,calm=1.,ymax=99): return ok&(abs(y)>=ymin)&(abs(y)<ymax)&(C<calm)&(np.nan_to_num(P['r20'],nan=-9)*d>=p20)
def run_(tag,sg,st=('low',100,0.)):
    T=walk_(nm,sg.astype(np.int8),st);dy=len(np.unique(B['day'][T['i']]));print('%-12s %-56s days %4d '%(lb,tag,dy),txt(T),flush=True);return T
if __name__=='__main__':
    dd=len(np.unique(B['day'][ok]));print(lb,'trading days',dd)
    for tag,m in(('state 1y>=.8',S(.8)),('state 1y>=1.25',S(1.25)),('state 1y>=1.5',S(1.5)),('  1y .8-1.25',S(.8,ymax=1.25)),('1y>=.8 calm, place20 below 60%',ok&(abs(y)>=.8)&(C<1)&(P['r20']*d<.1)),('1y>=.8 NOT calm, place20 >= 60%',ok&(abs(y)>=.8)&(C>=1)&(P['r20']*d>=.1))):
        s=np.where(m,d,0);k=np.zeros(n,bool);k[::4]=True;run_('any candle: '+tag,np.where(k,s,0))
    for ym in(.8,1.25):
        m=S(ym);ny=((B['ny']//60)%1440)
        first=m&np.r_[True,(B['day'][1:]!=B['day'][:-1])|~m[:-1]];
        for hh in(3,8,18): z=m&(ny==hh*60);run_(f'one entry a day at {hh}:00 New York, 1y>={ym}',np.where(z,d,0))
        # pullback inside the day: price in the lower / upper part of the last 50 candles, first candle of a run
        c=CL(nm,900);H=rmax_(c,50);L=rmin_(c,50);q=np.where(H>L,(B['c']-L)/np.maximum(H-L,1e-9)-.5,0)*d
        for tg,z in(('15m pullback: lower 25% of 50 candles',q<=-.25),('15m strength: upper 10% of 50 candles',q>=.4)): e=edges(m&z&(d>0),m&z&(d<0),16);run_(f'{tg}, 1y>={ym}',e)
        A=arrows(B,100);i=A[:,1].astype(int);dA=A[:,0];g=m[i]&(dA==d[i]);s=np.zeros(n);s[i[g]]=dA[g];run_(f'v1.0 Minor arrows in the state, 1y>={ym} (stop 100 candles)',s)
        g=(nd[i]>=250)&ok[i]&(abs(y[i])>=ym)&(dA==-d[i]);s=np.zeros(n);s[i[g]]=dA[g];run_(f'v1.0 Minor arrows AGAINST the year, 1y>={ym}',s)
