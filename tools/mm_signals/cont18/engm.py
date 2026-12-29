# full chain: MAIN engine (v1.7 rules) + CONT with many options, in points (1 = 0.00001). One call = one chart, one option set.
from scan import *
from numba import njit
import numpy as np
@njit(cache=True)
def nice(x):
    for e in range(-3,8):
        for m in(1.,2.,5.):
            v=m*10.0**e
            if x<=v*(1+1e-9):return v
    return 1e9
@njit(cache=True)
def prep(o,h,l,c,t,N,RG=1440):
    """star side / candle after every candle, 24h range, sum TR10, WMA14"""
    n=len(c);sd=np.zeros(n,np.int64);se=np.zeros(n,np.int64);H=np.zeros(n);L=np.zeros(n);T10=np.zeros(n);W=np.zeros(n);tr=np.zeros(n);fresh=np.zeros(n,np.int64)
    d=0;e=0;b=0
    for i in range(n):
        p=c[i-1] if i else c[0];tr[i]=max(h[i],p)-min(l[i],p)
        while t[b]<t[i]-RG+ (t[1]-t[0]):b+=1       # window = 24 h up to the close of this candle
        hh=-1e18;ll=1e18
        for j in range(b,i+1):
            if h[j]>hh:hh=h[j]
            if l[j]<ll:ll=l[j]
        H[i]=hh;L[i]=ll
        if i>=9:
            s=0.
            for j in range(i-9,i+1):s+=tr[j]
            T10[i]=s/10
        if i>=13:
            s=0.
            for j in range(14):s+=tr[i-13+j]*(j+1)
            W[i]=s/105
        if i>=N-1:
            a=i-N+1;mx=-1e18;mn=1e18
            for j in range(a,i+1):
                if h[j]>mx:mx=h[j]
                if l[j]<mn:mn=l[j]
            up=h[i]>=mx;dn=l[i]<=mn;nd=d
            if up and not dn:nd=1
            if dn and not up:nd=-1
            if nd!=d or(d==1 and h[i]>h[e]) or(d==-1 and l[i]<l[e]):d=nd;e=i;fresh[i]=1
        sd[i]=-d;se[i]=e
    return sd,se,H,L,T10,W,fresh
@njit(cache=True)
def run(o,h,l,c,sd,se,H,L,T10,W,fresh,i0,end,ex,opt,cond,al,mx,mp):
    """opt: 0 side(0 star,1 half) 1 filter limit % (BUY pos<=x, SELL pos>=100-x) 2 filter on(0 close,1 next open) 3 min age of the star 4 pause after exit 5 pause after entry 6 pause also after MAIN 7 slot mode 8 new star ends MAIN 9 cancel of a MAIN order starts the pause 10 one CONT per star
    returns trigger candle, side, entry of the CONT running after candle `end` (or -1), number of CONTs"""
    side_m,lim,fon,age,Kx,Ke,both,mode,nse,canc,one=opt
    n=len(c)
    # MAIN slot
    mk=0;md=0;men=0.;msl=0.;mtp=0.;msw=0;msp=0.;easy=False
    num=0.;has=False;used=False
    cr=False;cd=0;cen=0.;csl=0.;ctp=0.;ct=-1;cnt=0
    lastx=-10**9;laste=-10**9;todo=0;tsl=0.;usedstar=-1
    for i in range(i0,end+1):
        s=sd[i]
        if s==0:continue
        if todo!=0:
            cr=True;cd=todo;cen=o[i];csl=tsl;ctp=o[i]+todo*500;ct=i-1;cnt+=1;laste=i;todo=0
        if fresh[i]:has=False;used=False
        sw=l[se[i]] if s==1 else h[se[i]]
        arm=False
        if not has and i>se[i] and s*(c[i]-(h[se[i]] if s==1 else l[se[i]]))>0:
            st=nice(2*T10[i]);q=round(sw/st*1e6)/1e6;num=(np.floor(q)+1)*st if s==1 else (np.ceil(q)-1)*st;has=True;arm=True
        plan=L[i]+(H[i]-L[i])*.625 if s==1 else H[i]-(H[i]-L[i])*.625
        midle=mk==0
        crun0=cr;mk0=mk
        # CONT exit
        if cr:
            bad=l[i] if cd==1 else h[i];good=h[i] if cd==1 else l[i]
            if cd*(bad-csl)<=1e-9 or cd*(good-ctp)>=-1e-9:cr=False;lastx=i
        # MAIN slot
        if mk:
            bad=l[i] if md==1 else h[i];good=h[i] if md==1 else l[i]
            if mk==1:
                if md*(bad-men)<=1e-9 and md*(mtp-men)>0:
                    mk=2
                    if md*(bad-msl)<=1e-9 or md*(good-mtp)>=-1e-9:
                        mk=0
                        if both:lastx=i
                elif easy and md*(good-mtp)>=-1e-9:
                    mk=0
                    if canc:lastx=i
                elif fresh[i] or i-msw>=50:
                    mk=0
                    if canc:lastx=i
                else:mtp=plan if md==s else mtp
            else:
                if md*(bad-msl)<=1e-9 or md*(good-mtp)>=-1e-9:
                    mk=0
                    if both:lastx=i
                elif arm and md==s and s*(sw-msp)<0:
                    mk=0
                    if both:lastx=i
                elif nse and fresh[i] and md==s and s*(sw-msp)<0:
                    mk=0
                    if both:lastx=i
        # new MAIN order
        if mk==0 and has and not used and s*(c[i]-num)>=-1e-9 and i-se[i]<50 and (mode==2 or not crun0 or (mode>=5 and not cr)):
            used=True;mk=1;md=s;men=num;msl=sw-s*30;mtp=plan;msw=se[i];msp=sw;easy=s*(plan-c[i])>0
        # CONT trigger
        if not cr and todo==0:
            free=True
            if mode==0:free=mk==0
            if mode==4 or mode==6:free=mk==0 and mk0==0
            if mode==5:free=mk==0
            if mode==1:free=mk!=2
            if mode==3:free=mk==0 and not(has and not used and i-se[i]<50)
            rg=max(H[i]-L[i],1.)
            px=c[i]
            if fon==1 and i+1<n:px=o[i+1]
            dd=s if side_m==0 else(1 if c[i]<(H[i]+L[i])/2 else -1)
            if fon==2:px=l[i] if dd==1 else h[i]
            pos=(px-L[i])/rg*100
            d=s if side_m==0 else(1 if pos<50 else -1)
            ok=(pos if d==1 else 100-pos)<=lim
            if free and al[i] and ok and i-se[i]>=age and i-lastx>=Kx and i-laste>=Ke and cond[i]*d>=0 and not(one and usedstar==se[i]):
                todo=d;tsl=(l[i] if d==1 else h[i])-d*30;usedstar=se[i]
                if mode==1:mk=0
        ex[i]=(cd*(ct+1) if cr else 0);mx[i]=mk*md;mp[i]=men
    if todo!=0:return end,todo,cnt
    return (ct if cr else -1),(cd if cr else 0),cnt
class Ch:pass
def load(d,seed=None,fix=None,RG=1440):
    v=((d[['open','high','low','close']].values-1.06)*1e5).round(0)+106000.
    if seed is not None:
        g=np.random.default_rng(seed);v=v+np.c_[g.integers(-1,2,len(v)),g.integers(-1,2,len(v)),g.integers(-1,2,len(v)),g.integers(-1,2,len(v))]
        v[1:,0]=np.where(np.abs(v[1:,0]-v[:-1,3])<=1.5,v[:-1,3],v[1:,0])
    if fix:
        for t,r in fix.items():
            i=d.index.get_loc(T('2026-12-29 '+t))
            for j,x in enumerate(r):
                if x is not None:v[i,j]=106000.+x
    v[:,1]=v.max(axis=1);v[:,2]=v.min(axis=1)
    b=Ch();b.o,b.h,b.l,b.c=[np.ascontiguousarray(x) for x in v.T];b.t=(d.index.tz_convert('UTC').as_unit('s').asi8//60).astype(np.int64);b.idx=d.index
    b.p=prep(b.o,b.h,b.l,b.c,b.t,360,RG);return b
FIX={'1m':{'13:33':(627,627,619,620),'13:34':(621,628,619,620),'13:35':(620,623,616,621),'13:36':(620,641,620,641),'13:26':(None,None,618,None)},
     '5m':{'18:25':(648,652,619,633),'18:30':(634,None,None,None)},'3m':{'21:00':(760,785,754,765),'21:03':(765,None,None,None)}}
KN=[('1m','13:33','13:36'),('5m','18:25','18:30'),('3m','21:00','21:03'),('5m','22:05','22:05')]
