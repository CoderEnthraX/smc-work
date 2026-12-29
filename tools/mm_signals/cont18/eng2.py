# MAIN + CONT engine with: PS / WS options (armed setup and waiting order survive a new swing), AB = an armed setup blocks a CONT, hours mask. Prices in points. Joint check of ALL EURUSD observations of 29 Dec.
import sys;S='/tmp/claude-0/s/626716654269/scratchpad';sys.path[:0]=[S+'/c4']
from sgrid import allow
from luck3 import D1,D3l,D5l,FIX
import engm,numpy as np,pandas as pd,time
from data import T,agg
from numba import njit
from concurrent.futures import ProcessPoolExecutor
nice=engm.nice
# 5m candles after 22:25, measured from the picture 9a646bb8 (error about 1 - 2 points)
E5c=[('22:30',371,381,357,365),('22:35',366,392,364,384),('22:40',384,386,371,376),('22:45',377,392,368,379),('22:50',378,382,355,380),('22:55',380,394,378,388),('23:00',385,403,380,396),('23:05',396,403,373,376),('23:10',377,378,334,338),('23:15',337,338,321,338),('23:20',338,338,311,333),('23:25',334,343,327,339),('23:30',339,345,317,325),('23:35',323,324,260,284),('23:40',285,316,284,301),('23:45',299,317,295,312)]
D5n=pd.concat([D5l,pd.DataFrame([[1.06+x*1e-5 for x in r[1:]] for r in E5c],index=pd.DatetimeIndex([T('2026-12-29 '+r[0]) for r in E5c]),columns=D5l.columns)]).round(5)
D5full=pd.concat([agg(5)['2026-10-01':'2026-12-29 19:15'],D5n['2026-12-29 19:20':]]);D5full=D5full[~D5full.index.duplicated(keep='last')].sort_index()
def big(n):
    k=dict(origin=T('2026-10-01 03:30')) if n>=60 else {};return D5full.resample(f'{n}min',**k).agg(dict(open='first',high='max',low='min',close='last')).dropna()
@njit(cache=True)
def arrows(o,h,l,c,W,N,rat):
    n=len(c);ar=np.zeros(n);d=0;e=0;ok=False;B=0.
    for i in range(n):
        if i<N-1:continue
        mx=-1e18;mn=1e18
        for j in range(i-N+1,i+1):
            if h[j]>mx:mx=h[j]
            if l[j]<mn:mn=l[j]
        up=h[i]>=mx;dn=l[i]<=mn;nd=d
        if up and not dn:nd=1
        if dn and not up:nd=-1
        if nd!=d or(d==1 and h[i]>h[e]) or(d==-1 and l[i]<l[e]):
            b=h[i]-W[i-1] if nd==1 else l[i]+W[i-1]
            B=b if nd!=d or not rat else (max(B,b) if nd==1 else min(B,b))
            d=nd;e=i;ok=False
        if d!=0 and not ok:
            m=0.
            for j in range(i-14,i):m+=c[j]
            sl=c[i]-m/14
            if -d*(c[i]-B)>0 and -d*sl>1e-3:ok=True;ar[i]=-d
    return ar
@njit(cache=True)
def run2(o,h,l,c,sd,se,H,L,T10,fresh,i0,end,opt,al,ex,mx,ax,nx,ar):
    """opt: 0 PS 1 WS 2 AB 3 mode (0 WAIT and RUN block a CONT, 1 only RUN, 2 nothing) 4 limit 5 filter on (0 close 1 next open) 6 star age 7 K 8 pause also after MAIN 9 RA (1 = an ARM while a trade runs is kept) 10 CC (1 = while a CONT runs the MAIN goes on on its own: order may come at any time)
    ex: signed trigger candle + 1 of the CONT that runs after the candle, mx MAIN (1 wait 2 run, signed), ax armed number (signed), nx its star"""
    PS,WS,AB,mode,lim,fon,age,K,both,RA,CC,OPP,DA=opt
    mk=0;md=0;men=0.;msl=0.;mtp=0.;msw=0;msp=0.;easy=False
    done=False;su=False;ud=0;un=0.;ub=0;up=0.;used=False;pd_=0
    cr=False;cd=0;csl=0.;ctp=0.;ct=-1;lastx=-10**9;todo=0;tsl=0.
    for i in range(i0,end+1):
        s=sd[i]
        if s==0:continue
        if todo!=0:cr=True;cd=todo;csl=tsl;ctp=o[i]+todo*500;ct=i-1;todo=0
        opp=fresh[i]==1 and s!=pd_;pd_=s
        if fresh[i]:
            done=False
            if PS==0 or(PS==1 and opp):su=False
        sw=l[se[i]] if s==1 else h[se[i]];arm=False
        if not done and i>se[i] and s*(c[i]-(h[se[i]] if s==1 else l[se[i]]))>0:
            done=True;arm=True
            if RA or mk!=2:
                st=nice(2*T10[i]);q=round(sw/st*1e6)/1e6;un=(np.floor(q)+1)*st if s==1 else (np.ceil(q)-1)*st;su=True;ud=s;ub=se[i];up=sw;used=False
        crun0=cr
        if OPP and ar[i]!=0:
            if su and ar[i]==-ud:used=True
            if mk==1 and ar[i]==-md:mk=0
        if cr:
            bad=l[i] if cd==1 else h[i];good=h[i] if cd==1 else l[i]
            if cd*(bad-csl)<=1e-9 or cd*(good-ctp)>=-1e-9:cr=False;lastx=i
        if mk:
            bad=l[i] if md==1 else h[i];good=h[i] if md==1 else l[i]
            if mk==1:
                if md*(bad-men)<=1e-9 and md*(mtp-men)>0:
                    mk=2
                    if md*(bad-msl)<=1e-9 or md*(good-mtp)>=-1e-9:
                        mk=0
                        if both:lastx=i
                elif easy and md*(good-mtp)>=-1e-9:mk=0
                elif i-msw>=50 or(WS==0 and fresh[i]) or(WS==1 and opp) or(WS==2 and arm) or(WS==3 and arm and s==md):mk=0
                else:mtp=L[i]+(H[i]-L[i])*.625 if md==1 else H[i]-(H[i]-L[i])*.625
            else:
                if md*(bad-msl)<=1e-9 or md*(good-mtp)>=-1e-9:
                    mk=0
                    if both:lastx=i
                elif arm and md==s and s*(sw-msp)<0:
                    mk=0
                    if both:lastx=i
        if mk==0 and su and not used and ud*(c[i]-un)>=-1e-9 and i-ub<50 and (CC or not cr):
            used=True;mk=1;md=ud;men=un;msl=up-ud*30;mtp=L[i]+(H[i]-L[i])*.625 if md==1 else H[i]-(H[i]-L[i])*.625;msw=ub;msp=up;easy=md*(mtp-c[i])>0
        armed=su and not used and mk==0 and i+1-ub<50
        if not cr and todo==0:
            free=True
            if mode==0:free=mk==0
            if mode==1:free=mk!=2
            if AB and armed:free=False
            px=c[i]
            if fon==1 and i+1<len(c):px=o[i+1]
            pos=(px-L[i])/max(H[i]-L[i],1.)*100
            if free and al[i] and (pos if s==1 else 100-pos)<=lim and i-se[i]>=age and i-lastx>=K:
                todo=s;tsl=(l[i] if s==1 else h[i])-s*30
                if mode==1:mk=0
                if DA:su=False
        ex[i]=cd*(ct+1) if cr else 0;mx[i]=mk*md;ax[i]=ud*un if armed else 0;nx[i]=ub if armed else -1
    return todo
RGL={1:1440,3:1440,5:1440,15:10080,30:10080,60:20160}
CH={1:lambda:D1,3:lambda:D3l,5:lambda:D5n,15:lambda:big(15),60:lambda:big(60)}
FX={1:FIX['1m'],3:FIX['3m'],5:FIX['5m']}
def job(a):
    n,seeds,SPS,Q=a;d=CH[n]();nm={1:['1m CONT 13:33'],3:['3m CONT 21:00'],5:['5m CONT 18:25','5m CONT 22:05','5m 23:50 ARM 1.0635, no new CONT','5m all'],15:['15m 15:43 arm 1.0680','15m 19:55 run','15m 22:13 none','15m all'],60:['1h 22:19 none']}[n]
    R=np.zeros((len(SPS),len(Q),len(nm)))
    for sd_ in seeds:
        b=engm.load(d,sd_,FX.get(n),RGL[n]);p=b.p;N=len(b.c);I=lambda s:b.idx.get_loc(T('2026-12-29 '+s));g0=np.random.default_rng(3000+sd_)
        ref={1:'18:25',3:'22:09',5:'22:20',15:'22:15',60:'21:30'}[n];i0=max(400,I(ref)-int(g0.integers(0,600//n+1))-5000)
        ex=np.zeros(N);mx=np.zeros(N);ax=np.zeros(N);nx=np.zeros(N);ar=arrows(b.o,b.h,b.l,b.c,p[5],120,1)
        for w,sp in enumerate(SPS):
            al=allow(b,sp)
            for m,q in enumerate(Q):
                run2(b.o,b.h,b.l,b.c,p[0],p[1],p[2],p[3],p[4],p[6],i0,N-1,q,al,ex,mx,ax,nx,ar)
                if n==1:v=[ex[I('17:20')]==I('13:33')+1]
                elif n==3:v=[ex[I('22:06')]==-(I('21:00')+1)]
                elif n==5:
                    a_=ex[I('18:35')]==I('18:25')+1;b_=ex[I('22:20')]==I('22:05')+1;j=I('22:25');c_=(ex[j:I('23:45')+1]==0).all() and abs(ax[I('23:45')]-106350)<1;v=[a_,b_,c_,a_ and b_ and c_]
                elif n==15:
                    x,y,z=I('15:15'),I('19:30'),I('21:45');a_=ex[x]==0 and mx[x]<2 and (abs(ax[x]-106800)<1 or mx[x]==1);b_=ex[y]==0 and mx[y]==2;c_=ex[z]==0 and mx[z]==0 and ax[z]==0;v=[a_,b_,c_,a_ and b_ and c_]
                else:
                    z=I('20:30');v=[ex[z]==0 and mx[z]==0 and ax[z]==0]
                R[w,m]+=v
    return n,R,nm
def go(SPS,Q,seeds=40,tfs=(1,3,5,15,60)):
    Q=[tuple(float(x) for x in q) for q in Q];J=[(n,list(range(1+i,seeds+1,4)),SPS,Q) for n in tfs for i in range(4)];A={}
    with ProcessPoolExecutor(4) as p:
        for n,R,nm in p.map(job,J):A[n]=(A[n][0]+R if n in A else R,nm)
    return {n:(R/seeds,nm) for n,(R,nm) in A.items()}
JOINT={1:0,3:0,5:3,15:3,60:0}
def total(A):return sum(np.log(A[n][0][:,:,JOINT[n]]+.01) for n in A)
def NYw(*w):
    """New York (winter) hour windows -> UTC minutes"""
    o=[]
    for a,z in w:
        a=(a+5)%24;z=(z+5)%24
        o+=[(int(a*60),int(z*60))] if a<z else [(int(a*60),1440)]+([(0,int(z*60))] if z else [])
    return o
