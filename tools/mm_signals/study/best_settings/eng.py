"""5 settings x timeframe: arrows of v1.12 (separate fast engine), outcome 1R/2R/3R before the swing stop, cost = spread + 0.07"""
import sys,numpy as np,numba as nb,pandas as pd,time
sys.path.insert(0,'/tmp/claude-0/s/626716654269/scratchpad/acc');SP='/tmp/claude-0/s/626716654269/scratchpad/'
NS=[15,20,30,40,60,80,120,180,240,360,540,720,1080];AV=[3,5,8,10,14,20,28,40,60];AT=[7,14,28];BO=[0,.5,1,1.5,2,3,4]
def series(sec):
    """list of (minute path, candles) - one per piece of data"""
    if sec<900:
        import lib;P=[lib.data('OLD'),lib.data('NEW')]
    else:
        z=np.load(SP+'early/all15.npz');P=[{k:z[k] for k in('t','o','h','l','c','sp')}]
    out=[]
    for p in P:
        t=p['t'].astype(np.int64)
        if sec<=3600:g=t//sec
        else:
            loc=pd.DatetimeIndex(pd.to_datetime(t,unit='s',utc=True)).tz_convert('America/New_York').tz_localize(None)
            if sec==2592000:x=loc+pd.Timedelta(hours=7);g=(x.year*12+x.month).values
            else:g=((loc-pd.Timestamp('1970-01-04 17:00')).total_seconds().values.astype(np.int64))//sec
        s=np.r_[0,np.flatnonzero(np.diff(g))+1];e=np.r_[s[1:],len(t)]
        out.append((t,p['o'].astype(float),p['h'].astype(float),p['l'].astype(float),p['sp'].astype(float),s,e,p['o'][s].astype(float),np.maximum.reduceat(p['h'],s).astype(float),np.minimum.reduceat(p['l'],s).astype(float),p['c'][e-1].astype(float)))
    return out
def wma(x,k):
    w=np.arange(1.,k+1);r=np.full(len(x),np.nan)
    if len(x)>=k:r[k-1:]=np.convolve(x,(w/w.sum())[::-1],'valid')
    return r
@nb.njit(cache=True)
def roll(x,n,sg):
    """is x[i] the extreme (sg 1 high, -1 low) of the last n bars, ties count"""
    m=len(x);q=np.empty(m,np.int64);a=0;b=0;r=np.zeros(m,nb.boolean)
    for i in range(m):
        while b>a and sg*x[q[b-1]]<=sg*x[i]:b-=1
        q[b]=i;b+=1
        if q[a]<=i-n:a+=1
        r[i]=i>=n-1 and x[q[a]]==x[i]
    return r
@nb.njit(cache=True)
def events(h,l,H,L):
    """zigzag: bar, direction, new side?"""
    n=len(h);B=np.empty(n,np.int64);D=np.empty(n,np.int8);F=np.empty(n,nb.boolean);k=0;d=0;p=0.
    for i in range(n):
        nd=1 if H[i] and not L[i] else -1 if L[i] and not H[i] else d
        if nd==0:continue
        if nd!=d or (d==1 and h[i]>p) or (d==-1 and l[i]<p):
            B[k]=i;D[k]=nd;F[k]=nd!=d;k+=1;d=nd;p=h[i] if d==1 else l[i]
    return B[:k].copy(),D[:k].copy(),F[:k].copy()
@nb.njit(cache=True)
def arrows(B,D,F,h,l,c,at,x,tu,td,nu,nd_):
    """nu[i] / nd_[i] = next turn up / down at or after bar i"""
    n=len(c);A=np.empty((len(B),3),np.int64);k=0;bo=np.nan
    for j in range(len(B)):
        b=B[j];d=D[j];e=B[j+1] if j+1<len(B) else n
        if b<1 or np.isnan(at[b-1]):continue
        q=(h[b] if d==1 else l[b])-d*x*at[b-1]
        bo=q if F[j] or np.isnan(bo) else (max(bo,q) if d==1 else min(bo,q))
        i=nd_[b] if d==1 else nu[b]
        while i<e:
            if (c[i]<bo if d==1 else c[i]>bo):
                A[k,0]=i;A[k,1]=b;A[k,2]=-d if j+1>=len(B) or F[j+1] else -d*2;k+=1;break   # 2 = removed later
            i=(nd_ if d==1 else nu)[i+1] if i+1<n else n
    return A[:k].copy()
@nb.njit(cache=True)
def nxt(t):
    n=len(t);r=np.empty(n+1,np.int64);r[n]=n
    for i in range(n-1,-1,-1):r[i]=i if t[i] else r[i+1]
    return r
@nb.njit(cache=True)
def score(A,O,H,L,S,en,h,l,atn,yr,ny,mx,R):
    """R[year, 0..] : n1,w1,net1, n2,w2,net2, n3,w3,net3, count, removed, wait, stop/ATR, cost in R"""
    for q in range(len(A)):
        i=A[q,0];b=A[q,1];s=1 if A[q,2]>0 else -1;p=en[i];y=yr[i]
        if p>=len(O):continue
        ent=O[p];stp=l[b] if s==1 else h[b];r=s*(ent-stp)
        if r<=0:continue
        cost=(S[p]+.07)/r;R[y,9]+=1;R[y,10]+=abs(A[q,2])==2;R[y,11]+=i-b;R[y,12]+=r/atn[b-1] if atn[b-1]>0 else 0;R[y,13]+=cost;k=1
        for j in range(p,min(len(O),p+mx)):
            if (L[j]<=stp if s==1 else H[j]>=stp):
                for z in range(k,4):m=(z-1)*3;R[y,m]+=1;R[y,m+2]+=-1-cost
                break
            while k<4 and (H[j]>=ent+k*r if s==1 else L[j]<=ent-k*r):m=(k-1)*3;R[y,m]+=1;R[y,m+1]+=1;R[y,m+2]+=k-cost;k+=1
            if k==4:break
Y0=2004
def grid(sec,NS=NS,AV=AV,AT=AT,BO=BO):
    G=np.zeros((len(NS),len(AV),len(AT),len(BO),23,14))
    for t,O,H,L,S,st,en,o,h,l,c in series(sec):
        n=len(c)
        pc=np.r_[c[0],c[:-1]];tr=np.maximum(h,pc)-np.minimum(l,pc);yr=(pd.DatetimeIndex(pd.to_datetime(t[st],unit='s')).year.values-Y0).astype(np.int64);at=[wma(tr,k) for k in AT];atn=np.nan_to_num(wma(tr,14))
        T=[]
        for k in AV:
            d=np.diff(wma(c,k),prepend=np.nan);u=d>1e-7*c;v=d<-1e-7*c;tu=u&~np.r_[False,u[:-1]];td=v&~np.r_[False,v[:-1]];T.append((tu,td,nxt(tu),nxt(td)))
        for a,N in enumerate(NS):
            if N>=n:continue
            B,D,F=events(h,l,roll(h,N,1),roll(l,N,-1))
            for b,(tu,td,nu,nd) in enumerate(T):
                for e in range(len(AT)):
                    for f,x in enumerate(BO):score(arrows(B,D,F,h,l,c,at[e],float(x),tu,td,nu,nd),O,H,L,S,en,h,l,atn,yr,23,60000 if sec<900 else 10**9,G[a,b,e,f])
    return G
if __name__=='__main__':
    for sec in map(int,sys.argv[1].split(',')):
        t0=time.time();G=grid(sec);np.save('g%d.npy'%sec,G);q=G[6,4,1,2].sum(0);print(sec,'default 120: n %d | %s | removed %.0f%% wait %.1f stop %.1f ATR cost %.2fR | %.0f s'%(q[9],' '.join('%dR %.1f%% %+.3f'%(k+1,100*q[3*k+1]/q[3*k],q[3*k+2]/q[3*k]) for k in range(3)),100*q[10]/q[9],q[11]/q[9],q[12]/q[9],q[13]/q[9],time.time()-t0),flush=True)
