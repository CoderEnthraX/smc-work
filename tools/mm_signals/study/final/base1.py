"""the simple version: direction = sign of the 1-year move, trigger = 15m close in the top 10% of the last 50 candles. what does each part add? usage base1.py PERIOD part"""
from wide import *
import sys
ALLK=ok&(d!=0)
def anyc(tag,dd,m): k=np.zeros(len(d),bool);k[::4]=True;T=walk_(nm,np.where(k&m,dd,0).astype(np.int8));print('%-12s %-58s'%(lb,tag),txt(T),flush=True)
def yrs(T,q):
    s='     %dR by year:'%(q+1);yy=T['t'].astype('datetime64[s]').astype('datetime64[Y]').astype(int)+1970
    for z in np.unique(yy): k=(yy==z)&~np.isnan(T['r'][:,q]);s+=' %02d:%d %.0f%% %+.2f'%(z%100,k.sum(),100*(T['r'][k,q]>0).mean() if k.any() else np.nan,(T['r'][:,q]-T['c'])[k].mean() if k.any() else np.nan)
    print(s,flush=True)
if __name__=='__main__':
    if W_=='a':
        T=go('YEAR + 15m strength',ALLK,TR);print('     buys ',txt(T,T['d']>0));print('     sells',txt(T,T['d']<0));yrs(T,0);yrs(T,1)
        for q in(0,1,2): print('     one trade at a time, target %dR'%(q+1),txt(T,one_at(T,q,nm,np.ones(len(T['t']),bool))))
        o=np.ones(len(d));anyc('any candle, with the year',d,ALLK);anyc('any candle, buys only',o,ok);anyc('any candle, sells only',-o,ok)
        c50=pl(50)*d       # place in the last 50 candles without the year direction
        T=walk_(nm,edges(ok&(c50>=.4),ok&(c50<=-.4),16));print('%-12s %-58s'%(lb,'15m strength both ways, no year'),txt(T));dy=d[T['i']];print('     with the year ',txt(T,T['d']==dy));print('     against       ',txt(T,T['d']==-dy))
        T=walk_(nm,edges(ALLK&(pl(50)<=-.4)&(d>0),ALLK&(pl(50)<=-.4)&(d<0),16),('atr',8.));print('%-12s %-58s'%(lb,'with the year, 15m WEAKNESS (dip), stop 8 ATR'),txt(T))
        T=walk_(nm,edges(ALLK&TR&(d>0),ALLK&TR&(d<0),16),('atr',8.));print('%-12s %-58s'%(lb,'with the year, 15m strength, stop 8 ATR'),txt(T),flush=True)
    if W_=='b':
        for n in(20,30,75,100,150,200): go(f'place{n} >= 90%',ALLK,pl(n)>=.4)
        for z in(.25,.45): go(f'place50 >= {50+100*z:.0f}%',ALLK,pl(50)>=z)
        for n in(60,120,180,300,400):
            y2=year_(nm,900,n);d2=np.sign(np.nan_to_num(y2));c50=pl(50)*d;T=walk_(nm,edges(ok&(d2>0)&(c50>=.4),ok&(d2<0)&(c50<=-.4),16));print('%-12s %-58s'%(lb,f'direction of the last {n} days'),txt(T),flush=True)
        for Y in(.4,.8,1.25): go(f'|1y| >= {Y}',ALLK&(abs(y)>=Y),TR)
        go('calm only',ALLK&(C<1),TR);go('calm < 1.2',ALLK&(C<1.2),TR);go('not calm',ALLK&(C>=1),TR);go('place of 20 days >= 60%',ALLK&(P['r20']*d>=.1),TR);go('place of 20 days < 60%',ALLK&(P['r20']*d<.1),TR)
        go('calm < 1.2, 1y >= .4, place 20 days >= 50%',st_(.4,0.,1.2),TR);go('calm < 1.1, 1y >= .4, place 20 days >= 50%',st_(.4,0.,1.1),TR)
