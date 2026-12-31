"""main structure of the SMC file (f_hs rules, default settings) in numba + the pullback signal study"""
import sys,numpy as np,numba as nb,pandas as pd
SP='/tmp/claude-0/s/626716654269/scratchpad/';sys.path[:0]=[SP+'best']
import eng as E
nan=np.nan
@nb.njit(cache=True)
def ext(H,L,b0,up,n):
    p=nan;b=-1
    for j in range(max(0,min(b0+1,n)),n+1):
        v=H[j] if up else L[j]
        if p!=p or (v>=p if up else v<=p):p=v;b=j
    return p,b
@nb.njit(cache=True)
def structure(o,h,l,c):
    n=len(c);TR=np.zeros(n,np.int8);EV=np.zeros(n,np.int8);CP=np.full(n,nan);FP=np.full(n,nan);HI=np.full(n,nan);LO=np.full(n,nan);ST=np.zeros(n,np.int8)
    # trackers: 0 high 1 low : pot,bar,count,ref
    pot=np.full(2,nan);pb_=np.full(2,-1);cnt=np.zeros(2,np.int64);ref=np.full(2,nan);conf=np.zeros((2,n),nb.boolean)
    mn=np.zeros((2,n),nb.boolean)   # minor swing at bar (0 high,1 low)
    # levels 0 ceiling 1 floor
    p=np.full(2,nan);b=np.full(2,-1);born=np.full(2,-1);swp=np.full(2,nan);swB=np.full(2,-1);swT=np.zeros(2,nb.boolean);rf=np.full(2,nan);ip=np.full(2,nan);ih=np.zeros(2,nb.boolean)
    tr=0;aH=nan;aL=nan;hi=nan;lo=nan
    def dummy():pass
    for i in range(n):
        aH=h[i] if aH!=aH else max(aH,h[i]);aL=l[i] if aL!=aL else min(aL,l[i])
        if i>=2:
            if l[i-1]<l[i-2] and l[i-1]<l[i]:mn[1,i-1]=True
            if h[i-1]>h[i-2] and h[i-1]>h[i]:mn[0,i-1]=True
        q=np.full(2,nan);qb=np.full(2,-1)
        for k in range(2):
            pbk=c[i]<o[i] if k==0 else c[i]>o[i];r=l[i] if k==0 else h[i];x=h[i] if k==0 else l[i]
            if pot[k]!=pot[k] or (x>=pot[k] if k==0 else x<=pot[k]):pot[k]=x;pb_[k]=i;cnt[k]=1 if pbk else 0;ref[k]=r if pbk else nan
            elif pbk:
                if cnt[k]==0:cnt[k]=1;ref[k]=r
                elif (c[i]<ref[k] if k==0 else c[i]>ref[k]):
                    if cnt[k]==2:q[k]=pot[k];qb[k]=pb_[k];conf[k,pb_[k]]=True;pot[k]=x;pb_[k]=i;cnt[k]=1;ref[k]=r
                    else:cnt[k]=2;ref[k]=r
        # setter
        todo=[(-1,0.,-1)];todo.pop()
        for k in range(2):
            if q[k]==q[k]:
                ok=((q[k]>=aH if k==0 else q[k]<=aL) and swp[k]!=swp[k] and (p[k]!=p[k] or q[k]!=p[k])) if tr==0 else p[k]!=p[k]
                if ok:
                    p[k],b[k],born[k],ip[k],ih[k]=setl(h,l,mn,k,q[k],qb[k],i);swp[k]=nan;swB[k]=-1;swT[k]=False;rf[k]=nan
        if p[0]==p[0] and ip[0]==ip[0] and l[i]<ip[0]:ih[0]=True
        if p[1]==p[1] and ip[1]==ip[1] and h[i]>ip[1]:ih[1]=True
        ev=0;st=0
        for k in range(2):
            d=1-2*k;m=1-k
            if p[k]==p[k] and i>born[k]:
                x=h[i] if k==0 else l[i];y=l[i] if k==0 else h[i]
                if (c[i]-p[k])*d>0:
                    ev=2*d if tr==-d else d
                    j=b[k];s=1 if c[j]>o[j] else -1 if c[j]<o[j] else 0
                    rp,rb=ext(h,l,j-1 if s*d<0 else j,k==1,i)
                    if rp==rp:
                        p[m],b[m],born[m],ip[m],hh=setl(h,l,mn,m,rp,rb,i);ih[m]=hh;swp[m]=nan;swB[m]=-1;swT[m]=False;rf[m]=nan
                        if tr!=-d and ih[k]:st=d
                    tr=d;p[k]=nan;swp[k]=nan
                else:
                    if (x-p[k])*d>0:
                        if swp[k]!=swp[k] or (x-swp[k])*d>0:swp[k]=x;swB[k]=i;swT[k]=False
                    if swp[k]==swp[k] and rf[k]!=rf[k]:rf[k],_=ext(h,l,b[k],k==1,i-1)
                    if tr==d and swp[k]==swp[k] and rf[k]==rf[k] and (y-rf[k])*d<0:
                        if swB[k]==i:swT[k]=True
                        if not swT[k] or conf[k,swB[k]]:
                            p[k],b[k],born[k],ip[k],ih[k]=setl(h,l,mn,k,swp[k],b[k],i);swp[k]=nan;swB[k]=-1;swT[k]=False;rf[k]=nan
        if ev!=0 or hi!=hi:hi=h[i];lo=l[i]
        else:hi=max(hi,h[i]);lo=min(lo,l[i])
        TR[i]=tr;EV[i]=ev;CP[i]=p[0];FP[i]=p[1];HI[i]=hi;LO[i]=lo;ST[i]=st
    return TR,EV,CP,FP,HI,LO,ST
@nb.njit(cache=True)
def setl(h,l,mn,k,p,b,i):
    ip=nan;ih=False;m=1-k;j=b-1
    while j>=0 and not mn[m,j]:j-=1
    if j>=0:
        ip=l[j] if k==0 else h[j];xp,_=ext(h,l,b,k==1,i-1)
        ih=(xp==xp and (xp<ip if k==0 else xp>ip)) or (l[i]<ip if k==0 else h[i]>ip)
    return p,b,i,ip,ih
@nb.njit(cache=True)
def pulls(TR,EV,CP,FP,HI,LO,h,l,c,pct,cu,cd):
    """signal rows: bar, dir, bar of the pullback low, kind of the leg (1 BOS 2 CHOCH), bar of the extreme, number of the BOS since the CHOCH; cu / cd = confirmation up / down"""
    n=len(c);A=np.empty((n,6),np.int64);SL=np.empty(n);k=0;kind=0;xb=-1;x=nan;pu=False;done=False;q=-1;nb_=0
    for i in range(n):
        t=TR[i]
        if t==0:continue
        if EV[i]!=0:kind=abs(EV[i]);xb=i;x=HI[i] if t==1 else LO[i];pu=False;done=False;q=-1;nb_=0 if kind==2 else nb_+1;continue
        e=HI[i] if t==1 else LO[i]
        if e!=x:x=e;xb=i;pu=False;done=False;q=-1;continue
        S=FP[i] if t==1 else CP[i]
        if S!=S or (x-S)*t<=0:continue
        if q<0 or (l[i]<=l[q] if t==1 else h[i]>=h[q]):q=i
        if (l[i]<=x-pct*(x-S) if t==1 else h[i]>=x+pct*(S-x)):pu=True
        if pu and not done and (cu[i] if t==1 else cd[i]):
            A[k,0]=i;A[k,1]=t;A[k,2]=q;A[k,3]=kind;A[k,4]=xb;A[k,5]=nb_;SL[k]=S;k+=1;done=True
    return A[:k].copy(),SL[:k].copy()
@nb.njit(cache=True)
def outcome(I,D,ST,O,H,L,S,en,mx):
    """per signal: reached 1R 2R 3R (1 / 0 / -1 open), cost in R, risk"""
    R=np.full((len(I),5),nan)
    for q in range(len(I)):
        p=en[I[q]];s=D[q]
        if p>=len(O):continue
        ent=O[p];r=s*(ent-ST[q])
        if r<=0:continue
        R[q,3]=(S[p]+.07)/r;R[q,4]=r;k=0
        for j in range(p,min(len(O),p+mx)):
            if (L[j]<=ST[q] if s==1 else H[j]>=ST[q]):
                for z in range(k,3):R[q,z]=0
                break
            while k<3 and (H[j]>=ent+(k+1)*r if s==1 else L[j]<=ent-(k+1)*r):R[q,k]=1;k+=1
            if k==3:break
    return R
def turn(c,k=14):
    d=np.diff(E.wma(c,k),prepend=np.nan);u=d>1e-7*c;v=d<-1e-7*c;return u&~np.r_[False,u[:-1]],v&~np.r_[False,v[:-1]]
def group(sec,t):
    if sec<=3600:return t//sec
    loc=pd.DatetimeIndex(pd.to_datetime(t,unit='s',utc=True)).tz_convert('America/New_York').tz_localize(None)
    return ((loc-pd.Timestamp('1970-01-04 17:00')).total_seconds().values.astype(np.int64))//sec
HT={60:(900,14400),180:(1800,14400),300:(3600,14400),900:(14400,86400),1800:(14400,86400),3600:(86400,604800),7200:(86400,604800),10800:(86400,604800),14400:(604800,604800)}
def bars(p,sec):
    t,O,H,L,S=p[:5];C=p[-1];g=group(sec,t);s=np.r_[0,np.flatnonzero(np.diff(g))+1];e=np.r_[s[1:],len(t)]
    return s,e,O[s],np.maximum.reduceat(H,s),np.minimum.reduceat(L,s),C[e-1]
