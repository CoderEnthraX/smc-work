import sys;sys.path.insert(0,'../c20')
import srch3
from srch3 import *
import new,warnings;warnings.filterwarnings('ignore')
NB={1:3600,3:3200,5:3200,15:3000,30:2800,60:1300,120:780,180:520,240:390}
def ld(n):
    y=new.agg(n);return prep(y.iloc[-NB[n]:],n)
if __name__=='__main__':
    for n in NB:
        r=ld(n)
        for nm,q in(('v1.10 ',dict(K=7,KC=7,RA=0)),('10/5  ',dict(K=10,KC=5,RA=0)),('10/5RA',dict(K=10,KC=5,RA=1))):
            run2(r,400 if n<180 else 370,**q);print(n,nm,' | '.join('%s%+d %s %d/%d>%s'%(x['k'],x['d'],r.t[x['t']].strftime('%d %H:%M'),x['en']-106000,x['sl']-106000,(r.t[x['x']].strftime('%d %H:%M')+x['r'] if 'x' in x else 'open')) for x in r.T if r.t[x['t']]>=pd.Timestamp('2026-12-29 10:00',tz='Asia/Kolkata') or x is r.T[-1] or r.t[x.get('x',-1)]>=pd.Timestamp('2026-12-29 10:00',tz='Asia/Kolkata')))
