"""final design: target table 0.5R .. 5R with every cost: spread + commission + swap estimate (buy 4 %, sell 1 % of the price a year, Wednesday x 3), hours held, losing runs. usage ftab.py PERIOD"""
import sys
sys.argv=[sys.argv[0],sys.argv[1],'ftab']
from acm import *
from fin import *
import acm
LVX=np.array([.5,1.,1.5,2.,3.,5.])
d_,dot,star,t_=rule();sig=edges(dot&t_&(d_>0),dot&t_&(d_<0),16);c=CL(nm,900);i=np.flatnonzero(sig!=0);k0=c.B['i1'][i];g=k0<len(c.M['t']);i=i[g];k0=k0[g];d=sig[i].astype(np.int64);x=c.M['o'][k0];sp=stops(c,i,d,x,('low',100,0.))
mb=1440*60 if nm in('OLD','NEW') else 96*60;W=walk(c.M['h'],c.M['l'],c.M['o'],c.M['c'],k0,d,sp,0.,mb,LVX);risk=(x-sp)*d;v=risk>0;co=(c.M['sp'][k0]+.07)/np.where(v,risk,np.nan);s=star[i];t=c.M['t'][k0];day=np.asarray(c.M['day'] if 'day' in c.M else data(nm)['day']).astype(np.int64)
def nights(a,b):
    """17:00 New York rollovers between the minutes a and b: calendar nights are paid Monday - Friday, Wednesday 3 of them"""
    o=np.zeros(len(a))
    for j in range(len(a)):
        q=np.arange(day[a[j]],day[b[j]]);w=(q+3)%7;o[j]=(np.where(w==2,3,np.where(w<5,1,0))).sum()
    return o
yy=(t[-1]-t[0])/31557600;print('%s: stars %d (%.0f a year), dots %d (%.0f a year); stop: median %.2f%% of the price (star), %.2f%% (dot)'%(lb,s.sum(),s.sum()/yy,(~s).sum(),(~s).sum()/yy,100*np.median((risk/x)[s&v]),100*np.median((risk/x)[~s&v])))
for tag,g in(('STAR',s),('DOT ',~s)):
    for q,tg in enumerate(LVX):
        h=W[:,2+q];z=W[:,0];win=(h>=0)&((z<0)|(h<z));lo=~win&(z>=0);k=np.flatnonzero(g&v&(win|lo));e=np.where(win,h,z)[k].astype(np.int64);r=np.where(win[k],tg,-1.)-co[k];n=nights(k0[k],e);sw=n*np.where(d[k]>0,.04,.01)/365*x[k]/risk[k];rn_=r-sw;hh=(c.M['t'][e]-t[k])/3600.
        fr=-1;o=[]
        for a,b in zip(range(len(k)),e):
            if k0[k[a]]>=fr: o.append(a);fr=b+1
        o=np.array(o);wo=win[k][o];run=0;m=0
        for w in wo:
            run=0 if w else run+1;m=max(m,run)
        print('  %s target %3.1fR | all %4d: win %4.1f%%  before swap %+.2fR  after swap %+.2fR (t %+.1f) | held median %3.0f h, 90%% under %4.0f h, nights %4.1f = %.2fR | one trade at a time %4d (%2.0f a year): win %4.1f%% %+.2fR, longest losing run %d'%(tag,tg,len(k),100*win[k].mean(),r.mean(),rn_.mean(),wt(rn_,t[k]),np.median(hh),np.percentile(hh,90),n.mean(),sw.mean(),len(o),len(o)/yy,100*wo.mean(),rn_[o].mean(),m),flush=True)
