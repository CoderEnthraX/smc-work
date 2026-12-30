# rejection candle at a new swing extreme (early warning) with / against the big daily trend. usage: f.py ALL|NEW minutes
import sys,warnings;warnings.filterwarnings("ignore");src=open('e.py').read();a0=src.index('@nb.njit\ndef zig');MODE,mins=sys.argv[1],int(sys.argv[2])
import numpy as np,numba as nb,pandas as pd
if MODE=='ALL':z=np.load('all15.npz');k=1.
else:z=np.load('/home/user/smc-work/tools/data/gold_m1_utc.npz');k=.01
t=z['t'].astype(np.int64);O,H,L,C=[z[x]*k for x in 'ohlc'];S=z['sp']*(1. if MODE=='ALL' else .01);sec=mins*60
ny=(pd.DatetimeIndex(pd.to_datetime(t,unit='s',utc=True)).tz_convert('America/New_York').tz_localize(None)-pd.Timestamp('1970-01-04 17:00')).total_seconds().values.astype(np.int64)
g=ny//sec if sec>3600 else t//sec;st=np.r_[0,np.nonzero(np.diff(g))[0]+1];en=np.r_[st[1:],len(t)]
o=O[st];h=np.maximum.reduceat(H,st);l=np.minimum.reduceat(L,st);c=C[en-1];n=len(c)
if MODE=='NEW' and C[0]>1e4:raise SystemExit('scale')
pc=np.r_[c[0],c[:-1]];tr=np.maximum(h,pc)-np.minimum(l,pc);w=np.arange(1,15)/105.
wm=lambda x:np.r_[np.full(13,np.nan),np.convolve(x,w[::-1],'valid')]
wt=wm(tr);av=wm(c);up=np.r_[False,np.diff(av)>1e-7];dn=np.r_[False,np.diff(av)<-1e-7];tu=up&~np.r_[False,up[:-1]];td=dn&~np.r_[False,dn[:-1]]
dd=ny//86400;ds=np.r_[0,np.nonzero(np.diff(dd))[0]+1];dc=C[np.r_[ds[1:],len(t)]-1];ix=np.searchsorted(ds,st,'right')-1
f=lambda m:np.where(ix>=m,dc[np.maximum(ix-m,0)],np.nan)
T=np.where((c>f(60))&(c>f(120))&(c>f(250)),1,np.where((c<f(60))&(c<f(120))&(c<f(250)),-1,0));good=ix>=250
code=src[a0:src.index("for nm,N in(('MINOR'")];exec(code)
mid=1451606400 if MODE=='ALL' else 1704067200
def res(nm,m,B,D,X):
    B,D,X=B[m],D[m],X[m];yr=t[st[B]];y=(t[-1]-t[st[np.argmax(good)]])/31557600;out=[]
    for k in(1,2,3):
        q=np.array([walk(H,L,O,S,en[b],s,x,k,60000 if MODE=='NEW' else 4000) if en[b]<len(t) else (np.nan,np.nan) for b,s,x in zip(B,D,X)]).reshape(-1,2);v=~np.isnan(q[:,0]);W=q[v,0]>0;a=yr[v]<mid
        out.append('%dR %.1f%% (%.0f/%.0f) %+.2fR'%(k,W.mean()*100,W[a].mean()*100,W[~a].mean()*100,(q[v,0]-q[v,1]).mean()))
    print('  %-34s n %5d %5.1f/y | '%(nm,len(B),len(B)/y)+' | '.join(out),flush=True)
print('==',MODE,mins,'min, halves split',pd.Timestamp(mid,unit='s').date())
for nm,N in(('MINOR',120),('MAJOR',360)):
    A,E=zig(h,l,c,wt,tu,td,N);b=np.array([x[0] for x in E]);s=np.array([x[1] for x in E]);rg=np.maximum(h[b]-l[b],1e-9);cl=np.where(s==1,c[b]-l[b],h[b]-c[b])/rg;sz=rg/wt[b-1];X=np.where(s==1,l[b],h[b]);ok=good[b];r=ok&(cl>=.7)&(sz>1.5)
    print(nm);res('rejection, all',r,b,s,X);res('rejection WITH trend',r&(T[b]==s),b,s,X);res('  buys',r&(T[b]==s)&(s>0),b,s,X);res('  sells',r&(T[b]==s)&(s<0),b,s,X);res('rejection, trend mixed',r&(T[b]==0),b,s,X);res('rejection AGAINST trend',r&(T[b]==-s),b,s,X)
    ab=np.array([x[0] for x in A]);ad=np.array([x[2] for x in A]);ax=np.array([l[x[1]] if x[2]==1 else h[x[1]] for x in A]);ga=good[ab];res('ARROW all',ga,ab,ad,ax);res('ARROW WITH trend',ga&(T[ab]==ad),ab,ad,ax);res('ARROW AGAINST trend',ga&(T[ab]==-ad),ab,ad,ax);res('ARROW trend mixed',ga&(T[ab]==0),ab,ad,ax)
    for s_ in(1,-1):res('ARROW WITH trend '+('buys' if s_>0 else 'sells'),ga&(T[ab]==ad)&(ad==s_),ab,ad,ax)
    Y=pd.DatetimeIndex(pd.to_datetime(t[st[ab]],unit='s')).year.values;r2=[]
    for yy in range(Y.min(),2027):
        m=ga&(T[ab]==ad)&(Y==yy)
        if m.sum()>4:
            q=np.array([walk(H,L,O,S,en[b],s,x,2,60000 if MODE=='NEW' else 4000) for b,s,x in zip(ab[m],ad[m],ax[m]) if en[b]<len(t)]);v=~np.isnan(q[:,0]);r2.append('%d:%d/%.0f%%/%+.2f'%(yy,m.sum(),100*(q[v,0]>0).mean(),(q[v,0]-q[v,1]).mean()))
    print('   with trend, year:n/2R win/R2 ',' '.join(r2))
