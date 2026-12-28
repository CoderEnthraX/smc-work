# which look-back windows give exactly the 23 arrows from 16 Nov to 22 Dec (and nothing else)?
from base import *; from eng import wma
tt=pd.to_datetime(d.time).dt.tz_convert('UTC'); T=(tt-pd.Timestamp('1970-01-01',tz='UTC'))//pd.Timedelta('1s'); T=T.values
W0,W1=ix['2026-11-16T08:00'],len(c)-1
def zz(H,L,wn=14,ohlc=c):
    m=wma(ohlc,wn); st=np.where(np.diff(m,prepend=m[0])>0,1,-1); fl=np.r_[False,st[1:]!=st[:-1]]
    dr=0;e=0;sig=None;P=[];A=[]
    for i in range(600,len(c)):
        u=h[i]>=H[i];w=l[i]<=L[i];nd=1 if u and not w else -1 if w and not u else dr
        if nd!=dr:
            if dr:P.append((-dr,e,sig))
            dr=nd;e=i;sig=None
        elif dr==1 and h[i]>h[e] or dr==-1 and l[i]<l[e]:
            if sig is not None:A[-1][3]=i
            e=i;sig=None
        elif dr and sig is None and fl[i] and st[i]==-dr: sig=i;A.append([-dr,i,e,-1])
    P.append((-dr,e,sig)); return P,A
def tw(sec,incl=True):   # rolling window by time: bars with T >= T[i]-sec (incl) 
    j=np.searchsorted(T,T-sec,side='left' if incl else 'right')
    from collections import deque
    H=np.empty(len(c));L=np.empty(len(c));dq=deque();dp=deque()
    for i in range(len(c)):
        while dq and h[dq[-1]]<=h[i]:dq.pop()
        dq.append(i)
        while dp and l[dp[-1]]>=l[i]:dp.pop()
        dp.append(i)
        while dq[0]<j[i]:dq.popleft()
        while dp[0]<j[i]:dp.popleft()
        H[i]=h[dq[0]];L[i]=l[dp[0]]
    return H,L
if __name__=='__main__':
    want=[(s,i) for s,i in S23]
    print('bars windows:',[n for n in range(60,301) if [(s,g) for s,e,g in zz(pd.Series(h).rolling(n).max().values,pd.Series(l).rolling(n).min().values)[0] if g and g>=W0]==want])
    ok=[]
    for hh in np.arange(12,97,0.5):
        P,A=zz(*tw(hh*3600)); v=[(s,g) for s,e,g in P if g and g>=W0]
        if v==want: ok.append(hh)
        elif hh in (24,26,28,30,36,48): 
            miss=[d.t[g][5:] for s,g in want if (s,g) not in v]; ext=[d.t[g][5:] for s,g in v if (s,g) not in want]
            print(hh,'h: missing',miss,'extra',ext)
    print('time windows in hours:',ok)
    print('MAJOR by time (days): stars',[(d.t[i][5:]) for i in (ix['2026-11-25T20:45'],ix['2026-12-10T02:30'],ix['2026-12-22T18:30'])])
    a=[]
    for dd in np.arange(2,31,0.25):
        P,A=zz(*tw(dd*86400)); v=[d.t[e][5:] for s,e,g in P if e>=W0]
        if v==['11-25T20:45','12-10T02:30','12-22T18:30']: a.append(dd)
        if dd in (3,4,5,6,7,10,14): print(dd,'days',v)
    print('days ok:',a)
