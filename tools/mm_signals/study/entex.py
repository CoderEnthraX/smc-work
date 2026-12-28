"""entries (market, limit, break of the range) and exits (targets, half at 1R + break-even, trailing, time) for the setup, gold, 15m signals, every minute"""
from d1 import *
@njit(cache=True)
def fill(H,L,O,k0,d,px,kind,maxm,stop,x0,nofar):
    """minute index and price of the fill. kind 0 market, 1 limit at px, 2 stop order at px. limit / stop die after maxm minutes, when the stop is reached first or (nofar) when price went 1R the right way first"""
    n=len(k0);kf=np.full(n,-1);pf=np.full(n,np.nan);m=len(O)
    for j in range(n):
        k=k0[j]
        if kind==0: kf[j]=k;pf[j]=O[k];continue
        r=(x0[j]-stop[j])*d[j]
        for i in range(k,min(m,k+maxm)):
            if kind==1:
                if d[j]==1 and L[i]<=px[j]: kf[j]=i;pf[j]=min(px[j],O[i]);break
                if d[j]==-1 and H[i]>=px[j]: kf[j]=i;pf[j]=max(px[j],O[i]);break
                if nofar and ((d[j]==1 and H[i]>=x0[j]+r) or (d[j]==-1 and L[i]<=x0[j]-r)): break
            else:
                if (d[j]==1 and L[i]<=stop[j]) or (d[j]==-1 and H[i]>=stop[j]): break
                if d[j]==1 and H[i]>=px[j]: kf[j]=i;pf[j]=max(px[j],O[i]);break
                if d[j]==-1 and L[i]<=px[j]: kf[j]=i;pf[j]=min(px[j],O[i]);break
    return kf,pf
@njit(cache=True)
def sim(H,L,O,C,kf,pf,d,stop,T,p1,f1,be,maxm,tr,bar,limitentry):
    """R of every trade (before costs): target T R, share f1 closed at p1 R, then stop to the entry if be; time exit after maxm minutes; tr = trailing level per bar (nan none), bar = bar index of a minute. returns R, minutes held, hit1 (reached p1 or T first)"""
    n=len(kf);R=np.full(n,np.nan);M=np.zeros(n);m=len(O);g1=np.zeros(n)
    for j in range(n):
        k=kf[j]
        if k<0: continue
        x=pf[j];s=stop[j];rk=(x-s)*d[j]
        if not rk>0: continue
        got=0.;left=1.;lb=bar[k];done=False
        for i in range(k,min(m,k+maxm)):
            if tr is not None and bar[i]!=lb:
                q=tr[bar[i]-1]
                if d[j]==1:
                    if q>s: s=q
                else:
                    if q<s: s=q
                lb=bar[i]
            if d[j]==1:
                if L[i]<=s: e=min(s,O[i]) if i>k else s;got+=left*(e-x)/rk;done=True;M[j]=i-k;break
                if left==1. and f1>0 and H[i]>=x+p1*rk: 
                    got+=f1*p1;left=1.-f1;g1[j]=1
                    if be and s<x: s=x
                if H[i]>=x+T*rk: got+=left*T;done=True;g1[j]=1;M[j]=i-k;break
            else:
                if H[i]>=s: e=max(s,O[i]) if i>k else s;got+=left*(x-e)/rk;done=True;M[j]=i-k;break
                if left==1. and f1>0 and L[i]<=x-p1*rk:
                    got+=f1*p1;left=1.-f1;g1[j]=1
                    if be and s>x: s=x
                if L[i]<=x-T*rk: got+=left*T;done=True;g1[j]=1;M[j]=i-k;break
        if not done:
            i=min(m,k+maxm)-1;got+=left*(C[i]-x)*d[j]/rk;M[j]=i-k
        R[j]=got
    return R,M,g1
def study(sig,entry=('mkt',),stop=('low',100,0.),T=1.,p1=0.,f1=0.,be=False,maxm=1440*40,trail=0,sl0=True):
    """list per period: (net R per trade, week, win, filled share)"""
    out=[]
    for nm in('OLD','NEW'):
        c=CL(nm,900);b,s=sig(c);e=edges(np.asarray(b,bool),np.asarray(s,bool),32);M=c.M;k0a=c.B['i1'];i=np.flatnonzero((e!=0));i=i[k0a[i]<len(M['t'])];k0=k0a[i];d=e[i].astype(np.int64);x0=M['o'][k0];st=stops(c,i,d,x0,stop);ok=(x0-st)*d>0;i,k0,d,x0,st=[q[ok] for q in(i,k0,d,x0,st)]
        at=c.at[i]
        if entry[0]=='mkt': kf,pf=fill(M['h'],M['l'],M['o'],k0,d,x0,0,1,st,x0,False)
        elif entry[0]=='lim': kf,pf=fill(M['h'],M['l'],M['o'],k0,d,x0-d*entry[1]*at,1,entry[2]*15,st,x0,True)
        elif entry[0]=='limr': kf,pf=fill(M['h'],M['l'],M['o'],k0,d,x0-d*entry[1]*(x0-st)*d,1,entry[2]*15,st,x0,True)
        elif entry[0]=='brk': px=np.where(d>0,rmax_(c,entry[1])[i],rmin_(c,entry[1])[i])+d*.05;kf,pf=fill(M['h'],M['l'],M['o'],k0,d,px,2,entry[2]*15,st,x0,False)
        bar=np.repeat(np.arange(len(c.B['t'])),c.B['i1']-c.B['i0'])
        tl=None
        if trail:
            up=rmin_(c,trail);dn=rmax_(c,trail);R=np.full(len(i),np.nan);W=np.zeros(len(i));g=np.zeros(len(i))
            for sd,q in((1,up),(-1,dn)):
                w=d==sd;a_=sim(M['h'],M['l'],M['o'],M['c'],kf[w],pf[w],d[w],st[w],T,p1,f1,be,maxm,q,bar,False);R[w],W[w],g[w]=a_
        else: R,W,g=sim(M['h'],M['l'],M['o'],M['c'],kf,pf,d,st,T,p1,f1,be,maxm,None,bar,False)
        cost=(M['sp'][np.maximum(kf,0)]+.07)/((pf-st)*d);y=c.y[i]
        for a,b_ in(((2011,2012),(2013,2014)) if nm=='OLD' else((2021,2021),(2022,2022),(2023,2023),(2024,2026))):
            w=(y>=a)&(y<=b_);v=w&~np.isnan(R);out.append(((R-cost)[v],(M['t'][k0]//604800)[v],W[v],w.sum(),R[v]))
    return out
def pr(nm,P):
    x=np.concatenate([p[0] for p in P]);w=np.concatenate([p[1] for p in P]);o=np.argsort(w,kind='stable');q=x[o];v=w[o];b=np.add.reduceat(q,np.flatnonzero(np.r_[True,v[1:]!=v[:-1]]));n=sum(p[3] for p in P);h=np.concatenate([p[2] for p in P])/60;r0=np.concatenate([p[4] for p in P])
    print('%-54s signals %4d filled %4.0f%% win %4.1f%% per trade %+.3f per signal %+.3f t%+.1f total %+6.1fR hours %3.0f ['%(nm,n,100*len(x)/n,100*(x>0).mean(),x.mean(),x.sum()/n,b.sum()/np.sqrt((b**2).sum()),x.sum(),np.median(h))+' '.join('%+.2f'%p[0].mean() if len(p[0]) else 'nan' for p in P)+']',flush=True)
if __name__=='__main__':
    p=int(sys.argv[1]);J=[]
    for lo in(.6,1.):
        g=S_(lo)
        for T in(1.,2.,3.):
            J.append((f'{lo} market T{T:g}',dict(sig=g,T=T)))
            for k in(.25,.5,1.,1.5,2.):
                for m in(8,32): J.append((f'{lo} limit {k} ATR better {m} candles T{T:g}',dict(sig=g,T=T,entry=('lim',k,m))))
            for m in(16,64):
                for h in(20,50,100): J.append((f'{lo} break of {h} high within {m} T{T:g}',dict(sig=g,T=T,entry=('brk',h,m))))
        for T,p1,f1,be in((2.,1.,.5,True),(3.,1.,.5,True),(3.,1.,.5,False),(5.,1.,.5,True),(3.,.5,.5,True),(2.,.5,.5,True),(3.,1.,.33,True),(10.,1.,.5,True)): J.append((f'{lo} {int(f1*100)}% at {p1:g}R, stop to entry {be}, rest T{T:g}',dict(sig=g,T=T,p1=p1,f1=f1,be=be)))
        for tr in(50,100,200):
            for T in(3.,20.): J.append((f'{lo} trailing {tr}-candle low T{T:g}',dict(sig=g,T=T,trail=tr)));J.append((f'{lo} 50% at 1R + trailing {tr} T{T:g}',dict(sig=g,T=T,trail=tr,p1=1.,f1=.5)))
        for h in(6,12,24,48,72,120,240): J.append((f'{lo} time exit after {h} h, no target',dict(sig=g,T=99.,maxm=h*60)));J.append((f'{lo} time exit after {h} h, T1',dict(sig=g,T=1.,maxm=h*60)));J.append((f'{lo} time exit after {h} h, T2',dict(sig=g,T=2.,maxm=h*60)))
    for n,k in J[p::4]: pr(n,study(**k))
