# compare signal rule variants on the 25 signals: flip / state of the WMA14, with and without "close beyond BO"
from all import *; from eng import wma; from base import S23
j=at('2026-12-23T20:45'); l[j]=max(l[j],3567.94)
want=[(s,str(np.datetime64(pd.Timestamp('2026-01-01')))) for s in ()]
sig=[(s,i) for s,i in S23]+[(-1,i24),(1,i25)]
pc=np.r_[c[0],c[:-1]]; tr=np.maximum(h,pc)-np.minimum(l,pc); a=wma(tr,14); m=wma(c,14); st=np.where(np.diff(m,prepend=m[0])>0,1,-1)
def go(n,mode,bo,atb=1,maj=None):
    H=pd.Series(h).rolling(n).max().values;L=pd.Series(l).rolling(n).min().values; dr=0;e=0;sg=None;P=[];A=[]
    for i in range(n,len(c)):
        u=h[i]==H[i];w=l[i]==L[i];nd=1 if u and not w else -1 if w and not u else dr
        if nd!=dr:
            if dr:P.append((-dr,e,sg))
            dr=nd;e=i;sg=None
        elif dr==1 and h[i]>h[e] or dr==-1 and l[i]<l[e]:
            if sg is not None:A[-1][3]=i
            e=i;sg=None
        elif dr and sg is None:
            s=-dr; q=(st[i]==s) if mode=='state' else (st[i]==s and st[i-1]!=s)
            if q and bo:
                B=l[e]+a[e-atb] if s>0 else h[e]-a[e-atb]; q=s*(c[i]-B)>0
            if q: sg=i;A.append([s,i,e,-1])
    P.append((-dr,e,sg)); return P,A
for n in (100,110):
    for mode in ('flip','state'):
        for bo in (False,True):
            P,A=go(n,mode,bo); v=[(s,g) for s,e,g in P if g and t[g]>=np.datetime64('2026-11-16T08:00')]
            allk=[(s,g) for s,e,g in P if g]
            print(n,mode,'BO' if bo else '--','| 25 signals:',sum(x in v for x in sig),'extra',len([x for x in v if x not in sig]),'| kept arrows Feb-Dec',len(allk),'shown',len(A))
P1,A1=go(100,'flip',False);
for mode,bo in (('flip',True),('state',False),('state',True)):
    P2,A2=go(100,mode,bo); s1={(s,g) for s,e,g in P1 if g}; s2={(s,g) for s,e,g in P2 if g}
    print(mode,bo,'different kept arrows:',len(s1-s2),len(s2-s1),[str(t[g])[5:16] for s,g in sorted(s1^s2,key=lambda x:x[1])][-12:])
