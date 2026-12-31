# trend-following arrow: newest N-candle extreme = trend side; pullback of >= x ATR from it; WMA14 turns back with the trend -> entry next open, stop beyond the pullback (P) or 50-candle low/high (W)
import sys,numpy as np,pandas as pd,numba as nb,eng as E
z=np.load(E.SP+'early/all15.npz');lo=lambda t:((pd.DatetimeIndex(pd.to_datetime(t,unit='s',utc=True)).tz_convert('America/New_York').tz_localize(None)-pd.Timestamp('1970-01-04 17:00')).total_seconds().values.astype(np.int64))//86400
dd=lo(z['t']);e_=np.r_[np.flatnonzero(np.diff(dd)),len(dd)-1];day=dd[e_];dc=z['c'][e_]
@nb.njit(cache=True)
def sig(B,D,h,l,c,at,tu,td,x,wide):
    n=len(c);A=np.empty((n,3),np.int64);k=0
    for j in range(len(B)):
        b=B[j];d=D[j];e=B[j+1] if j+1<len(B) else n
        if b<1 or np.isnan(at[b-1]):continue
        q=-1
        for i in range(b+1,e):
            if q<0 or (l[i]<=l[q] if d==1 else h[i]>=h[q]):q=i
            dep=(h[b]-l[q]) if d==1 else (h[q]-l[b])
            if dep>=x*at[b-1] and (tu[i] if d==1 else td[i]):
                w=q
                if wide:
                    for m in range(max(0,i-49),i+1):
                        if (l[m]<=l[w] if d==1 else h[m]>=h[w]):w=m
                A[k,0]=i;A[k,1]=w;A[k,2]=d;k+=1;break
    return A[:k].copy()
def big(t,c):
    j=np.searchsorted(day,lo(t)) -1;ok=j>=251;p=lambda m:np.where(ok,dc[np.maximum(j-m+1,0)],np.nan)
    return ok,np.where((c>p(60))&(c>p(120))&(c>p(250)),1,np.where((c<p(60))&(c<p(120))&(c<p(250)),-1,0))
m=lambda q:(q[2]/max(q[0],1)+q[5]/max(q[3],1)+q[8]/max(q[6],1))/3
if __name__=='__main__':
  for sec in map(int,sys.argv[1].split(',')):
    res={};S_=E.series(sec)
    for t,O,H,L,S,st,en,o,h,l,c in S_:
        n=len(c);pc=np.r_[c[0],c[:-1]];tr=np.maximum(h,pc)-np.minimum(l,pc);at=E.wma(tr,14);d=np.diff(E.wma(c,14),prepend=np.nan);u=d>1e-7*c;v=d<-1e-7*c;tu=u&~np.r_[False,u[:-1]];td=v&~np.r_[False,v[:-1]]
        ok,T=big(t[en-1],c);y=pd.DatetimeIndex(pd.to_datetime(t[st],unit='s')).year.values-2004
        for N in(120,360):
            B,D,F=E.events(h,l,E.roll(h,N,1),E.roll(l,N,-1))
            for x in(1.,2.,3.,4.,6.):
                for w in(False,True):
                    A=sig(B,D,h,l,c,at,tu,td,x,w)
                    for g,mk in(('all',ok[A[:,0]]),('with',ok[A[:,0]]&(T[A[:,0]]==A[:,2])),('against',ok[A[:,0]]&(T[A[:,0]]==-A[:,2])),('w buy',ok[A[:,0]]&(T[A[:,0]]==1)&(A[:,2]==1)),('w sell',ok[A[:,0]]&(T[A[:,0]]==-1)&(A[:,2]==-1))):
                        R=res.setdefault((N,x,w,g),np.zeros((23,14)));E.score(A[mk],O,H,L,S,en,h,l,np.nan_to_num(at),y.astype(np.int64),23,60000 if sec<900 else 10**9,R)
    print('=====',sec//60,'min');Y=[y for y in range(23) if res[(120,1.,False,'all')][y,9]>0]
    for (N,x,w,g),R in res.items():
        if g not in('all','with') and not(x in(2.,3.)):continue
        q=R[Y].sum(0);hf=len(Y)//2
        print('N%d dip%g %s %-7s n%6d %5.1f/mo %4.1f/%4.1f/%4.1f R %+.3f %+.3f %+.3f halves %+.2f %+.2f stop %.1fATR'%(N,x,'W' if w else 'P',g,q[9],q[9]/len(Y)/12,*[100*q[3*k+1]/max(q[3*k],1) for k in range(3)],*[q[3*k+2]/max(q[3*k],1) for k in range(3)],m(R[Y[:hf]].sum(0)),m(R[Y[hf:]].sum(0)),q[12]/max(q[9],1)))
