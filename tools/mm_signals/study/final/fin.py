"""final design. DOT = 60, 120, 250 days all point the same way + 15m close in the top 10% of the last 50 candles. STAR = dot + strong year (>= .8) + calm (< 1) + price in the upper 40% of 20 days + 8 ranges >= 87%.
usage fin.py PERIOD part (main / nb / ctl)"""
import sys,io,contextlib
_w=sys.argv[2];sys.argv=[sys.argv[0],sys.argv[1],'none']
from base1 import *
sg=lambda x:np.sign(np.nan_to_num(x));q50=pl(50)
def rule(dl=(60,120),y0=.8,cal=1.,p20=.1,p8=.37,trig=.4,n50=50,ny=250,rn=RN):
    yy=year_(nm,900,ny) if ny!=250 else y;d_=sg(yy);a=np.ones(len(d_),bool)
    for k in dl: a&=sg(year_(nm,900,k))==d_
    q=(pl(n50)*d)*d_ if n50!=50 else (q50*d)*d_
    f=f8 if rn is RN else np.clip(score_(nm,'raw.5',rn),-.5,.5)
    dot=ok&(d_!=0)&a;star=dot&(abs(yy)>=y0)&(C<cal)&(np.nan_to_num(P['r20'],nan=-9)*d_>=p20)&(f*d_>=p8);t_=q>=trig-1e-9-1e-9
    return d_,dot,star,t_
def tr_(d_,m,t_,st=('low',100,0.),cool=16): return walk_(nm,edges(m&t_&(d_>0),m&t_&(d_<0),cool),st)
def show_(tag,T,g=None): g=np.ones(len(T['t']),bool) if g is None else g;yrs_=(T['t'][-1]-T['t'][0])/31557600 if len(T['t'])>1 else 1;print('%-12s %-40s %4.0f/y'%(lb,tag,g.sum()/yrs_),txt(T,g),flush=True)
def yl(T,g):
    for q in(0,1,2):
        s='     %dR by year:'%(q+1);yy=T['t'].astype('datetime64[s]').astype('datetime64[Y]').astype(int)+1970
        for z in np.unique(yy[g]): k=(yy==z)&g&~np.isnan(T['r'][:,q]);s+=' %02d:%d %.0f%% %+.2f'%(z%100,k.sum(),100*(T['r'][k,q]>0).mean() if k.any() else np.nan,(T['r'][:,q]-T['c'])[k].mean() if k.any() else np.nan)
        print(s,flush=True)
if __name__=='__main__':
    d_,dot,star,t_=rule();T=tr_(d_,dot,t_);s=star[T['i']];al=np.ones(len(s),bool)
    if _w=='main':
        show_('all signals',T);show_('STAR',T,s);show_('DOT (without stars)',T,~s)
        for n,g in(('STAR',s),('DOT',~s)): show_('  %s buys'%n,T,g&(T['d']>0));show_('  %s sells'%n,T,g&(T['d']<0))
        n4=np.sum([(abs(y)>=.8),(C<1),(np.nan_to_num(P['r20'],nan=-9)*d_>=.1),(f8*d_>=.37)],0)[T['i']]
        for k in range(5): show_('  extra facts %d of 4'%k,T,n4==k)
        print('   STAR');yl(T,s);print('   DOT');yl(T,~s)
        for n,g in(('all',al),('STAR',s),('DOT',~s)):
            for q in(0,1,2): show_('  one trade at a time %s %dR'%(n,q+1),T,one_at(T,q,nm,g))
    if _w=='nb':
        for tag,k in(('base',{}),('lengths 40 100',dict(dl=(40,100))),('lengths 60 only',dict(dl=(60,))),('lengths 90 only',dict(dl=(90,))),('lengths 20 60 120',dict(dl=(20,60,120))),('lengths 80 160',dict(dl=(80,160))),('year 200 days',dict(ny=200)),('year 300 days',dict(ny=300)),('1y >= .6',dict(y0=.6)),('1y >= 1.0',dict(y0=1.)),('calm < .9',dict(cal=.9)),('calm < 1.1',dict(cal=1.1)),('p8 >= .33',dict(p8=.33)),('p8 >= .40',dict(p8=.40)),('p8 >= .42',dict(p8=.42)),('trigger 85%',dict(trig=.35)),('trigger 95%',dict(trig=.45)),('trigger of 30 candles',dict(n50=30)),('trigger of 100 candles',dict(n50=100))):
            a=rule(**k);U=tr_(a[0],a[1],a[3]);z=a[2][U['i']];show_(tag+' STAR',U,z);show_(tag+' DOT',U,~z)
        for st in(('low',50,0.),('low',200,0.),('atr',6.)): U=tr_(d_,dot,t_,st);z=star[U['i']];show_('stop %s STAR'%(st,),U,z);show_('stop %s DOT'%(st,),U,~z)
