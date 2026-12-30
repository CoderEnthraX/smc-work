import sys
from ar import *
from show import agg
F=[(1,'29 15:45',-1,63,0),(1,'29 18:25',-1,65,0),(1,'29 18:25',1,2,1),(1,'29 18:43',-1,83,0),(5,'29 18:38',1,59,0),(5,'29 18:38',-1,14,1),(3,'29 22:11',-1,96,0),(3,'29 22:37',-1,105,0),(5,'29 22:24',-1,590,0),(5,'29 22:24',-1,59,1),(15,'29 15:45',1,8,0),(15,'29 22:13',-1,1218,0),(15,'29 22:13',-1,183,1),(60,'29 22:19',-1,912,0),(60,'29 22:19',-1,301,1),(240,'29 15:45',-1,543,0),(240,'29 15:45',-1,221,1),(180,'30 19:25',-1,735,0),(180,'30 19:25',-1,305,1),(30,'30 19:20',-1,1869,0),(30,'30 19:20',-1,646,1)]
class R:pass
C={}
def get(n):
    if n not in C:
        y=agg(n);
        if n==1:y=y.iloc[-9000:]
        r=R();r.t=y.index;r.o,r.h,r.l,r.c=[y[q].values.round(5) for q in('open','high','low','close')];pc=np.r_[r.c[0],r.c[:-1]];r.tr=np.maximum(r.h,pc)-np.minimum(r.l,pc);C[n]=r
    return C[n]
if __name__=='__main__':
    for rule,back in(('old',0),('met',1),('met',3),('turn',0)):
        print('==',rule,back)
        for n in sorted({x[0] for x in F}):
            r=get(n);o=arrows(r,rule=rule,back=back)
            for _,tm,s,b,maj in [x for x in F if x[0]==n]:
                now=pd.Timestamp('2026-12-'+tm,tz='Asia/Kolkata');li=r.t.searchsorted(now,'right')-1
                if n in(180,30) :li+=int((now-r.t[-1])//pd.Timedelta(minutes=n)) if now-r.t[-1]>=pd.Timedelta(minutes=n) else 0
                i=li-1-b;L=[(x[1]-i) for x in o[1 if maj==0 else 0] if x[0]==s and x[1]<=li-1 and abs(x[1]-i)<=12]
                print('  %3dm %s %s %5d bars -> %s offsets %s'%(n,tm,'SELL' if s<0 else 'BUY',b,r.t[i].strftime('%d %b %H:%M') if i<len(r.t) and i>=0 else None,L))
        r=get(180);print('   3h minor',[(r.t[i].strftime('%d%b %H:%M'),int(s),q) for s,i,e,d,q in arrows(r,rule=rule,back=back)[0] if r.t[i]>pd.Timestamp('2026-10-25',tz='UTC')])
