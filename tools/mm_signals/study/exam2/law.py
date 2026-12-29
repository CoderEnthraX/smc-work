"""the law on ~63 other futures markets (gold left out), all years, daily closes: which form is strongest? used to choose the form; gold is the test"""
import os
os.environ['EXAM']='1';os.environ['EXAM2']='1'
from futall import *
NAMES=[n for v in GR.values() for n in v.split()]
def calc(n):
    """facts of one market: dict of arrays"""
    try: t,r,raw=fut(n)
    except FileNotFoundError: return None
    r=np.clip(np.nan_to_num(r),-.3,.3);z=np.flatnonzero(r!=0)
    if len(t)<900: return None
    p=np.cumsum(np.log1p(r));a=np.abs(r);sd=rmean(a,14)*1.2533;F={}
    for k in(3,5,10,20,50,100,200,250): H=rmx(p,k);L=-rmx(-p,k);F[f'p{k}']=np.where(H>L,(p-L)/np.where(H>L,H-L,1.)-.5,0.)
    s60=rmean(a,60)*1.2533
    for k in(1,2,3,5,10,20,40,60,120,250): x=np.full(len(p),np.nan);x[k:]=(p[k:]-p[:-k]);F[f'm{k}']=x/np.maximum(s60*np.sqrt(k),1e-9)
    for a_,b in((5,20),(5,60),(14,60),(14,120),(14,250),(20,250),(40,250),(60,250),(3,14)): F[f'u_v{a_}_{b}']=np.log(np.maximum(rmean(a,a_),1e-6)/np.maximum(rmean(a,b),1e-6))
    for k in(20,60,120): w=rmx(p,k)+rmx(-p,k);F[f'u_w{k}']=np.log(np.maximum(w,1e-6)/np.maximum(s60*np.sqrt(k),1e-6))
    F['u_big']=np.abs(F['m1']);y={h:np.clip(fwd(p,sd,h),-4,4) for h in(1,2,3,5,10,20)};F['sd']=sd;return dict(t=t,p=p,F=F,y=y,n=n,r=r)
_P={}
def allm(names=NAMES):
    for n in names:
        if n not in _P: _P[n]=calc(n)
    return [_P[n] for n in names if _P[n] is not None]
def mean_t(T,Y,L=14):
    o=np.argsort(T,kind='stable');return bt(Y[o],T[o],L)
if __name__=='__main__':
    M=[m for m in allm() if m['n']!='GOLD'];print('markets',len(M),'market days',sum(len(m['t']) for m in M));ERAS=(('before 1995','1900','1995-01-01'),('1995-2010','1995-01-01','2011-01-01'),('2011-2024','2011-01-01','2030-01-01'))
    def tab(lb,sel,hs=(1,3,5,10)):
        s='%-40s'%lb
        for h in hs:
            T=[];Y=[]
            for m in M:
                d,k=sel(m);k=k&~np.isnan(m['y'][h])&(m['F']['sd']>0);T.append(m['t'][k]);Y.append((m['y'][h]*d)[k])
            T=np.concatenate(T);Y=np.concatenate(Y);s+=' | %2dd n%6d %+.3f (%+.1f)'%(h,len(Y),*mean_t(T,Y,14 if h<=5 else 28))
            if h==1 or h==5:
                for _,a,b in ERAS: k=(T>=np.datetime64(a))&(T<np.datetime64(b));s+=' %+.3f'%Y[k].mean() if k.any() else ' nan'
        print(s,flush=True)
    def pl(m,ns): return np.mean([m['F'][f'p{k}'] for k in ns],0)
    w=sys.argv[1]
    if w=='sets':
        for ns in((5,10,20,50,100,200),(3,5,10,20,50,100,200),(20,50,100,200),(5,20,100),(50,100,200),(5,10,20),(5,10),(200,),(100,),(50,),(20,),(10,),(5,)):
            def f(m,ns=ns): q=pl(m,ns);a=np.abs(q);return np.sign(np.nan_to_num(q)),a>=np.nanquantile(a,.8)
            tab('strongest 20%% of the place in %s'%str(ns),f,(1,5,10))
    if w=='shape':
        for lo,hi in((0,.1),(.1,.2),(.2,.3),(.3,.36),(.36,.42),(.42,.47),(.47,.501)):
            for lb,c in(('calm',1),('not calm',-1)):
                def f(m,lo=lo,hi=hi,c=c): q=pl(m,NC);a=np.abs(q);v=m['F']['u_v14_250'];return np.sign(np.nan_to_num(q)),(a>=lo)&(a<hi)&((v<0) if c==1 else (v>=0))
                tab(f'place {lo}-{hi} {lb}',f,(1,5))
    if w=='calm':
        for v in('u_v14_250','u_v5_60','u_v14_60','u_v14_120','u_v20_250','u_v40_250','u_v60_250','u_v5_20','u_v3_14','u_w20','u_w60','u_w120','u_big'):
            for q0,q1 in((0,.2),(.2,.4),(.4,.6),(.6,.8),(.8,1.)):
                def f(m,v=v,q0=q0,q1=q1):
                    q=pl(m,NC);a=np.abs(q);x=m['F'][v];k=a>=.36;b=np.nanquantile(x[k],[q0,q1]);return np.sign(np.nan_to_num(q)),k&(x>=b[0])&(x<=b[1])
                tab(f'aligned, {v} fifth {q0:.1f}-{q1:.1f}',f,(1,5))
