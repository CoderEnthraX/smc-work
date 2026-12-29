"""15m trades of the rule split by the 1-year move in the signal direction (fact and borders chosen on other markets)"""
import sys,os
os.environ['EXAM']='1';os.environ['EXAM2']='1'
from acm import *
u=lambda s:int(np.datetime64(s,'s').astype('int64'))
PER={'exam 2005-11':('XK:2004-06:2011-04','2005-06-15','2011-05-01'),'XK 2012-25':('XK:2011-05:2025-09','2012-06-15','2026-01-01'),'OLD 2012-18':('OLD','2012-06-15','2018-06-16'),'EJ 2018-20':('EJ_XAUUSD:2015:2020','2018-06-16','2021-01-01'),'NEW 2022-26':('NEW','2022-01-15','2026-10-03')}
@lru_cache(None)
def year_(nm,sec=900,n=250,m=60):
    """move of the last n days in 'normal n-day moves' (60-day average daily move), at every candle; only closed days + the price now"""
    B=tf(nm,sec);D,ix=daily(B);lc=np.log(D['c']);a=np.abs(np.diff(lc,prepend=lc[0]));s=lag(sma(a,m),1)*1.2533;c0=lag(lc,n);return (np.log(B['c'])-c0[ix])/np.maximum(s[ix]*np.sqrt(n),1e-9)
def one_at(T,q,NM,mask):
    c=CL(NM,900);M=c.M;mb=1440*40 if NM in('OLD','NEW') else 96*40;W=walk(M['h'],M['l'],M['o'],M['c'],T['k0'],T['d'],T['x']-T['d']*T['risk'],0.,mb,R3);k=[];fr=-1
    for j in range(len(T['t'])):
        if not mask[j] or T['k0'][j]<fr or np.isnan(T['r'][j,q]): continue
        e=[v for v in(W[j,0],W[j,2+q]) if v>=0];k.append(j);fr=min(e)
    m=np.zeros(len(T['t']),bool);m[k]=True;return m
if __name__=='__main__':
    for lb in sys.argv[1:]:
        lb=lb.replace('_',' ');nm,a,b=PER[lb]
        for th in(.37,.42):
            T=walk_(nm,sig_(nm,'raw.5',RN,th,1.,1));g=(T['t']>=u(a))&(T['t']<u(b));y=year_(nm)[T['i']]*T['d'];print('%-12s place %.2f      all        '%(lb,th),txt(T,g))
            for q in(.5,.8,1.,1.25,1.5): print('%-12s place %.2f 1-year >= %-4s'%(lb,th,q),txt(T,g&(y>=q)));print('%-12s            1-year <  %-4s'%('',q),txt(T,g&(y<q)))
            for q in(1.,): m=g&(y>=q);print('   1-year >= %s: buys '%q,txt(T,m&(T['d']>0)));print('   1-year >= %s: sells'%q,txt(T,m&(T['d']<0)));[print('   1-year >= %s one trade at a time %dR'%(q,z+1),txt(T,one_at(T,z,nm,m))) for z in(0,1,2)]
        sys.stdout.flush()
