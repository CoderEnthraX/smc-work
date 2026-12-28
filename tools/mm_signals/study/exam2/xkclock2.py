"""week by week: does the file 'XK' (known years) match my own prices with UTC+2 + European summer time?"""
from lib import *
z=np.load('ej/XK.npz');u=z['t'];c=z['c'];m=u.astype('datetime64[s]').astype('datetime64[M]')
for nm,a,b in(('OLD','2011-05','2018-06'),('NEW','2021-01','2025-07')):
    B=tf(nm,900);k=(m>=np.datetime64(a))&(m<=np.datetime64(b));t=u[k]-7200;t2=t-lon_off(t);cc=c[k];w=(u[k]//86400+3)//7;bad=[]
    for x in np.unique(w):
        q=np.flatnonzero(w==x)
        if len(q)<100: continue
        best=[]
        for s in(-3600,0,3600):
            y=t2[q]+s;j=np.minimum(np.searchsorted(B['t'],y),len(B['t'])-1);g=B['t'][j]==y
            if g.sum()>60: best.append((float(np.median(np.abs(np.diff(B['c'][j][g])-np.diff(cc[q][g])))),s))
        best.sort()
        if best and best[0][1]!=0: bad.append((str(np.datetime64(int(x)*7-3,'D')),best[0][1],round(best[0][0],2),round(best[1][0],2)))
    print(nm,'weeks',len(np.unique(w)),'weeks with another clock',len(bad),bad)
