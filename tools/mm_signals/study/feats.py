"""about 200 measurements at the close of every candle, only from closed data. signed ones: positive = bullish. names starting with u_ = unsigned (no direction)"""
from lib import *
import sys
@njit(cache=True)
def _streak(c,o):
    r=np.zeros(len(c));s=0
    for i in range(len(c)):
        g=1 if c[i]>o[i] else (-1 if c[i]<o[i] else 0)
        s=s+g if g*s>0 else g
        r[i]=s
    return r
@njit(cache=True)
def _zigdir(h,l,hi,lo):
    """direction of the zigzag of window extremes: 1 = last extreme was a low (up leg running), bars since it"""
    n=len(h);r=np.zeros(n);b=np.zeros(n);d=0;e=0;p=0.
    for i in range(n):
        u=h[i]>=hi[i];w=l[i]<=lo[i];nd=1 if u and not w else(-1 if w and not u else d)
        if nd!=d or (d==1 and h[i]>p) or (d==-1 and l[i]<p): d=nd;e=i;p=h[i] if nd==1 else l[i]
        r[i]=d;b[i]=i-e
    return r,b
@njit(cache=True)
def _brk(h,l,c,n):
    """SMC-like trend: last close beyond a confirmed swing (n candles each side)"""
    m=len(c);r=np.zeros(m);sh=np.nan;sl=np.nan;d=0;age=np.zeros(m);e=0
    for i in range(m):
        j=i-n
        if j>=n:
            a=True;b=True
            for q in range(j-n,j+n+1):
                if q!=j:
                    if h[q]>=h[j]: a=False
                    if l[q]<=l[j]: b=False
            if a: sh=h[j]
            if b: sl=l[j]
        if c[i]>sh: d=1;sh=np.nan;e=i
        elif c[i]<sl: d=-1;sl=np.nan;e=i
        r[i]=d;age[i]=i-e
    return r,age
@njit(cache=True)
def _vwap(tp,v,key,sd):
    n=len(tp);r=np.empty(n);s=np.empty(n);a=0.;b=0.;q=0.;k=-1
    for i in range(n):
        if key[i]!=k: a=0.;b=0.;q=0.;k=key[i]
        a+=tp[i]*v[i];b+=v[i];q+=tp[i]*tp[i]*v[i];r[i]=a/b;s[i]=np.sqrt(max(q/b-r[i]*r[i],0.))
    return r,s
@njit(cache=True)
def _run(h,l,key):
    """high / low so far in the period of the key (including this candle)"""
    n=len(h);a=np.empty(n);b=np.empty(n);k=-1;x=0.;y=0.
    for i in range(n):
        if key[i]!=k: k=key[i];x=h[i];y=l[i]
        x=max(x,h[i]);y=min(y,l[i]);a[i]=x;b[i]=y
    return a,b
def rsum(x,n):
    c=np.cumsum(np.r_[0.,np.nan_to_num(x)]);r=np.full(len(x),np.nan);r[n-1:]=c[n:]-c[:-n];return r
def lag(x,k): return np.r_[np.full(k,np.nan),x[:-k]]
def rsi(c,n):
    d=np.diff(c,prepend=c[0]);u=rma(np.maximum(d,0),n);w=rma(np.maximum(-d,0),n);return 100*u/np.maximum(u+w,1e-12)

def daily(B):
    """per trading day: open high low close, and for every bar the index of its day"""
    s=np.flatnonzero(np.r_[True,B['day'][1:]!=B['day'][:-1]]);e=np.r_[s[1:],len(B['t'])];ix=np.repeat(np.arange(len(s)),e-s)
    return dict(o=B['o'][s],h=np.maximum.reduceat(B['h'],s),l=np.minimum.reduceat(B['l'],s),c=B['c'][e-1],v=np.add.reduceat(B['v'],s),day=B['day'][s],s=s,e=e),ix

def build(name,sec):
    B=tf(name,sec);M=data(name);o,h,l,c,v=[B[k] for k in'ohlcv'];n=len(c);F={}
    tr=trange(h,l,c);at=rma(tr,14);at=np.where(np.isnan(at),np.nanmean(tr[:14]),at);a100=sma(tr,100);pc=lag(c,1)
    lr=np.log(c/np.where(np.isnan(pc),c,pc));perday=int(round(82800/sec)) # candles per day
    # momentum
    for k in(1,2,3,5,8,13,21,34,55,89,144,233,377,610,987):F[f'mom{k}']=(c-lag(c,k))/(at*np.sqrt(k))
    sd=np.sqrt(sma(lr**2,200))
    for k in(9,20,50,100,200,400,800):
        e=ema(c,k);F[f'ema{k}']=(c-e)/at;F[f'emas{k}']=(e-lag(e,max(1,k//5)))/at
    for f,s in((9,21),(20,50),(50,200),(100,400)):F[f'emx{f}_{s}']=(ema(c,f)-ema(c,s))/at
    for k in(10,20,50,100,200,500,1000):
        H=rmax(h,k);L=rmin(l,k);F[f'rng{k}']=(c-L)/np.maximum(H-L,1e-9)-.5;F[f'u_w{k}']=(H-L)/(at*np.sqrt(k))
    for k in(2,5,14,30,100):F[f'rsi{k}']=rsi(c,k)-50
    m=ema(c,12)-ema(c,26);F['macd']=m/at;F['macdh']=(m-ema(m,9))/at
    tp=(h+l+c)/3;mf=tp*v;dn=np.diff(tp,prepend=tp[0]);F['mfi14']=100*rsum(np.where(dn>0,mf,0),14)/np.maximum(rsum(np.where(dn!=0,mf,0),14),1e-9)-50
    clv=np.where(h>l,(2*c-h-l)/np.maximum(h-l,1e-9),0);F['clv']=clv;F['clv3']=sma(clv,3);F['cmf20']=rsum(clv*v,20)/rsum(v,20)
    F['body']=(c-o)/at;F['bodyr']=np.where(h>l,(c-o)/np.maximum(h-l,1e-9),0);F['wick']=((np.minimum(o,c)-l)-(h-np.maximum(o,c)))/at
    F['wick3']=sma(F['wick'],3);F['streak']=_streak(c,o);F['gap']=(o-pc)/at
    # delta from the minutes inside: volume of up minutes - down minutes
    mu=np.where(M['c']>M['o'],M['v'],np.where(M['c']<M['o'],-M['v'],0.));q=np.where(M['h']>M['l'],(2*M['c']-M['h']-M['l'])/np.maximum(M['h']-M['l'],1e-9),0)*M['v']
    if sec>60:
        dl=np.add.reduceat(mu,B['i0']);dq=np.add.reduceat(q,B['i0'])
        for k in(1,3,10,30,100):F[f'dlt{k}']=rsum(dl,k)/rsum(v,k);F[f'dlq{k}']=rsum(dq,k)/rsum(v,k)
        cv=np.cumsum(dl);F['cvddiv20']=(cv-lag(cv,20))/rsum(v,20)-np.clip(F['mom21'],-2,2)*.05
        # share of the range made in up minutes, biggest minute
        r1=np.log(M['c']/M['o']);F['skew']=np.add.reduceat(r1**3,B['i0'])/np.maximum(np.add.reduceat(r1**2,B['i0'])**1.5,1e-18)
        rv=np.add.reduceat(r1**2,B['i0']);F['u_rv']=np.log(np.maximum(rv,1e-12)/np.maximum(sma(rv,100),1e-12))
        half=(B['i0']+B['i1'])//2;F['late']=(c-M['o'][np.minimum(half,len(M['o'])-1)])/at
    # volatility / regime (no direction)
    F['u_atrp']=np.log(at/c);F['u_atr_r']=np.log(sma(tr,14)/a100);F['u_atr5_50']=np.log(sma(tr,5)/sma(tr,50));F['u_range']=(h-l)/at
    F['u_volr']=np.log(np.maximum(v,1)/np.maximum(sma(v,50),1));F['u_vol5']=np.log(sma(v,5)/sma(v,100));F['u_spr']=B['sp']/at
    for k in(10,30,100,300):F[f'u_er{k}']=np.abs(c-lag(c,k))/np.maximum(rsum(np.abs(np.diff(c,prepend=c[0])),k),1e-9);F[f'er{k}']=(c-lag(c,k))/np.maximum(rsum(np.abs(np.diff(c,prepend=c[0])),k),1e-9)
    up=np.diff(h,prepend=h[0]);dw=-np.diff(l,prepend=l[0]);pd_=rma(np.where((up>dw)&(up>0),up,0.),14)/at;md=rma(np.where((dw>up)&(dw>0),dw,0.),14)/at
    F['dmi']=(pd_-md)/np.maximum(pd_+md,1e-9);F['u_adx']=rma(np.nan_to_num(np.abs(F['dmi'])),14)
    # seasonal volume / range: compared with the same clock slot of the last 20 days
    slot=(B['ny']%86400)//sec;rel=np.full(n,np.nan);rr_=np.full(n,np.nan)
    for sl in np.unique(slot):
        w=np.flatnonzero(slot==sl);x=lag(sma(v[w],20),1);rel[w]=v[w]/x;y=lag(sma(tr[w],20),1);rr_[w]=tr[w]/y
    F['u_relv']=np.log(np.maximum(rel,1e-6));F['u_relr']=np.log(np.maximum(rr_,1e-6))
    # day / week / month levels
    D,ix=daily(B);dtr=trange(D['h'],D['l'],D['c']);da=lag(sma(dtr,14),1);da=np.where(np.isnan(da),np.nanmean(dtr[:14]),da);A=da[ix]
    dh,dl_=_run(h,l,B['day']);F['dopen']=(c-D['o'][ix])/A;F['dpos']=(c-dl_)/np.maximum(dh-dl_,1e-9)-.5;F['u_drng']=(dh-dl_)/A
    ph=lag(D['h'],1)[ix];pl=lag(D['l'],1)[ix];pcl=lag(D['c'],1)[ix];F['pdpos']=(c-pl)/np.maximum(ph-pl,1e-9)-.5;F['pdc']=(c-pcl)/A
    F['swpl']=(dl_<pl)*1.-(dh>ph)*1.
    wk=(B['day']-4)//7;W,wx=daily(dict(B,day=wk));wh,wl=_run(h,l,wk);F['wopen']=(c-W['o'][wx])/A;F['wpos']=(c-wl)/np.maximum(wh-wl,1e-9)-.5
    F['pwpos']=(c-lag(W['l'],1)[wx])/np.maximum((lag(W['h'],1)-lag(W['l'],1))[wx],1e-9)-.5
    for k in(1,2,3,5,10,20,40,60,120,250):
        x=lag(D['c'],1);F[f'd{k}']=((x-lag(x,k))/(da*np.sqrt(k)))[ix]
    for k in(10,20,50,100,200):
        x=lag(ema(D['c'],k),1);F[f'dema{k}']=(c-x[ix])/A
        H=lag(rmax(D['h'],k),1);L=lag(rmin(D['l'],k),1);F[f'drng{k}']=(c-L[ix])/np.maximum((H-L)[ix],1e-9)-.5
    F['u_dvol']=np.log(da/lag(D['c'],1))[ix];F['u_dvr']=np.log(lag(sma(dtr,5),1)/lag(sma(dtr,60),1))[ix];F['dclv']=lag((2*D['c']-D['h']-D['l'])/np.maximum(D['h']-D['l'],1e-9),1)[ix]
    F['dbody']=lag((D['c']-D['o'])/np.maximum(da,1e-9),1)[ix];F['u_nr']=lag((D['h']-D['l'])/np.maximum(da,1e-9),1)[ix]
    mo=((B['t'].astype('datetime64[s]').astype('datetime64[M]')).astype(int));F['mopen']=(c-daily(dict(B,day=mo))[0]['o'][daily(dict(B,day=mo))[1]])/A
    # VWAPs, profile-free fair value
    for nm,key in(('dvw',B['day']),('wvw',wk)):
        r,s=_vwap(tp,np.maximum(v,1),key.astype(np.int64),0);F[nm]=(c-r)/at;F[nm+'z']=(c-r)/np.maximum(s,at*.2)
    # sessions: position against the Asian range (18:00-02:00 NY) and London range of the day
    hr=(B['ny']%86400)/3600.;as_=(hr>=18)|(hr<2);ah=np.where(as_,h,-1e18);al=np.where(as_,l,1e18);AH,_=_run(ah,al,B['day']);_,AL=_run(ah,al,B['day'])
    okA=AH>0;F['asia']=np.where(okA,(c-(AH+AL)/2)/np.maximum(A,1e-9),np.nan);F['asiab']=np.where(okA,(c>AH)*1.-(c<AL)*1.,0)
    # structure
    for k in(20,50,100,200,500,1000,2000):
        r,b=_zigdir(h,l,rmax(h,k),rmin(l,k));F[f'zz{k}']=-r;F[f'u_za{k}']=np.log1p(b)
    for k in(2,5,10,20):F[f'st{k}'],b=_brk(h,l,c,k);F[f'u_sa{k}']=np.log1p(b)
    # higher timeframe averages (last closed candle)
    for sc in(3600,14400):
        if sc>sec:
            Q=tf(name,sc);j=np.searchsorted(Q['i1'],B['i1'],'right')-1
            for k in(20,50,200):
                e=ema(Q['c'],k);x=np.where(j>=0,e[np.maximum(j,0)],np.nan);F[f'h{sc//3600}e{k}']=(c-x)/A
            r=rsi(Q['c'],14);F[f'h{sc//3600}rsi']=np.where(j>=0,r[np.maximum(j,0)],np.nan)-50
    # round numbers: distance to the nearest 10 / 50 below-above centre
    for k in(10,50):F[f'rnd{k}']=((c%k)/k-.5);F[f'u_rnd{k}']=np.abs((c%k)/k-.5)
    F['u_hour']=hr;F['u_dow']=((B['day']+3)%7).astype(float);F['u_dom']=(B['t'].astype('datetime64[s]').astype('datetime64[D]')-B['t'].astype('datetime64[s]').astype('datetime64[M]').astype('datetime64[D]')).astype(int)+1.
    F['u_month']=(mo%12)+1.
    names=list(F);X=np.stack([np.asarray(F[k],'f4') for k in names],1);X[~np.isfinite(X)]=np.nan
    return names,X,at,A
def feats(name,sec):
    p=f'{S}/F_{name.replace(":","_")}_{sec}.npz'
    if os.path.exists(p): z=np.load(p,allow_pickle=True);return list(z['names']),z['X'],z['at'],z['A']
    names,X,at,A=build(name,sec);np.savez(p,names=np.array(names),X=X,at=at,A=A);return names,X,at,A
if __name__=='__main__':
    import time
    for a in sys.argv[1:]:
        nm,s=a.rsplit(':',1);t=time.time();N,X,at,A=feats(nm,int(s));print(nm,s,X.shape,'nan share max',np.round(np.isnan(X).mean(0).max(),3),N[int(np.isnan(X).mean(0).argmax())],round(time.time()-t,1),'s',flush=True)
