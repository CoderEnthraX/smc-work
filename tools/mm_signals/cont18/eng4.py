# run2 + day end for CONT trades (DE) + pause kind (PM); joint check of all EURUSD pictures incl. 4h
from eng3 import *
@njit(cache=True)
def run3(o,h,l,c,sd,se,H,L,T10,fresh,i0,end,opt,al,ex,mx,ax,nx,ar,nd,DE,PM):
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
        if nd[i]:
            if DE in (1,2) and cr:
                cr=False
                if DE==1:lastx=i-1
            if DE in (2,3):lastx=-10**9
        if cr:
            bad=l[i] if cd==1 else h[i];good=h[i] if cd==1 else l[i]
            if cd*(bad-csl)<=1e-9 or cd*(good-ctp)>=-1e-9:
                cr=False
                if PM==0 or cd*(bad-csl)<=1e-9:lastx=i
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

def newday(b,zone='America/New_York',hour=17):
    k=(b.idx.tz_convert(zone).tz_localize(None)-pd.Timedelta(hours=hour)).normalize().values;x=np.zeros(len(k),np.int64);x[1:]=k[1:]!=k[:-1];return x
def job5(a):
    n,seeds,SPS,Q=a;nn={1:1,3:1,5:4,15:4,60:1,240:1}[n];R=np.zeros((len(SPS),len(Q),nn));d=D240 if n==240 else CH[n]()
    for sd_ in seeds:
        if n==240:b=load240(sd_);p=b.p;N=len(b.c);sd,se,fr=major(b.h,b.l);i0=119;I=lambda x:b.idx.get_loc(T('2026-12-'+x))
        else:
            b=engm.load(d,sd_,FX.get(n),RGL[n]);p=b.p;N=len(b.c);sd,se,fr=p[0],p[1],p[6];I=lambda s:b.idx.get_loc(T('2026-12-29 '+s));g0=np.random.default_rng(3000+(sd_ or 0));ref={1:'18:25',3:'22:09',5:'22:20',15:'22:15',60:'21:30'}[n];i0=max(400,I(ref)-int(g0.integers(0,600//n+1))-5000)
        ex=np.zeros(N);mx=np.zeros(N);ax=np.zeros(N);nx=np.zeros(N);ar=arrows(b.o,b.h,b.l,b.c,p[5],120,1);nd=newday(b)
        for w,sp in enumerate(SPS):
            al=allow(b,sp)
            for m,(q,DE,PM) in enumerate(Q):
                run3(b.o,b.h,b.l,b.c,sd,se,p[2],p[3],p[4],fr,i0,N-1,q,al,ex,mx,ax,nx,ar,nd,DE,PM)
                if n==1:v=[ex[I('17:20')]==I('13:33')+1]
                elif n==3:v=[ex[I('22:06')]==-(I('21:00')+1)]
                elif n==5:
                    a_=ex[I('18:35')]==I('18:25')+1;b_=ex[I('22:20')]==I('22:05')+1;j=I('22:25');c_=(ex[j:I('23:45')+1]==0).all() and abs(ax[I('23:45')]-106350)<1;v=[a_ and b_ and c_,a_,b_,c_]
                elif n==15:
                    x,y,z=I('15:30'),I('19:30'),I('21:45');a_=ex[x]==0 and mx[x]<2 and (abs(ax[x]-106800)<1 or mx[x]==1);b_=ex[y]==0 and mx[y]==2;c_=ex[z]==0 and mx[z]==0 and ax[z]==0;v=[a_ and b_ and c_,a_,b_,c_]
                elif n==60:z=I('20:30');v=[ex[z]==0 and mx[z]==0 and ax[z]==0]
                else:y=I('17 19:30');z=I('29 11:30');v=[mx[y]==2 and mx[z]==2 and ex[z]==0]
                R[w,m]+=v
    return n,R
TF6=(1,3,5,15,60,240)
def go5(SPS,Q,seeds=24,tfs=TF6,plain=False):
    Q=[(tuple(float(x) for x in q),int(a),int(b)) for q,a,b in Q];J=[(n,[None],SPS,Q) for n in tfs] if plain else [(n,list(range(1+i,seeds+1,4)),SPS,Q) for n in tfs for i in range(4)];A={}
    with ProcessPoolExecutor(4) as p:
        for n,R in p.map(job5,J):A[n]=A[n]+R if n in A else R
    k=1 if plain else seeds;A={n:R/k for n,R in A.items()};return A,sum(np.log(A[n][:,:,0]+.01) for n in tfs)
