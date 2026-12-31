import sys,numpy as np,pandas as pd,steng as T,eng as E
from steng import *
z=np.load(SP+'early/all15.npz')
_lo=lambda t:((pd.DatetimeIndex(pd.to_datetime(t,unit='s',utc=True)).tz_convert('America/New_York').tz_localize(None)-pd.Timestamp('1970-01-04 17:00')).total_seconds().values.astype(np.int64))//86400
_d=_lo(z['t']);_e=np.r_[np.flatnonzero(np.diff(_d)),len(_d)-1];DAY=_d[_e];DC=z['c'][_e].astype(float)
def big(t,c,DAY=DAY,DC=DC):
    j=np.searchsorted(DAY,_lo(t))-1;ok=j>=251;p=lambda m:np.where(ok,DC[np.maximum(j-m+1,0)],np.nan)
    return np.where((c>p(60))&(c>p(120))&(c>p(250)),1,np.where((c<p(60))&(c<p(120))&(c<p(250)),-1,0))*ok
def piece(sec,P,DAYS=None):
    """everything per chart candle for one piece of data"""
    t,O,H,L,S,st,en,o,h,l,c=P;n=len(c);C=np.empty(len(t));  # minute closes not stored: rebuild from next opens is wrong, so take candle closes
    D={'n':n,'t':t[st],'P':P};D['S']=structure(o,h,l,c)
    pc=np.r_[c[0],c[:-1]];D['at']=E.wma(np.maximum(h,pc)-np.minimum(l,pc),14)
    # higher timeframes from the chart candles
    for q,hs in enumerate(HT[sec]):
        g=group(hs,t[st]);s=np.r_[0,np.flatnonzero(np.diff(g))+1];e=np.r_[s[1:],n]
        R=structure(o[s],np.maximum.reduceat(h,s),np.minimum.reduceat(l,s),c[e-1]);k=np.repeat(np.arange(len(s)),e-s)-1   # last closed one
        lastbar=np.r_[g[1:]!=g[:-1],True]                      # at the close of the last chart candle the higher candle is closed too
        k=np.where(lastbar,k+1,k);D['H%d'%q]=[np.where(k>=0,x[np.maximum(k,0)],0) for x in R]
    D['big']=big(t[en-1],c) if DAYS is None else big(t[en-1],c,*DAYS)
    tu,td=turn(c);D['c_wma']=(tu,td);D['c_touch']=(np.ones(n,bool),)*2
    D['c_prev']=(c>np.r_[np.inf,h[:-1]],c<np.r_[-np.inf,l[:-1]])
    rg=np.maximum(h-l,1e-9);D['c_rej']=((c-l)/rg>=.7,(h-c)/rg>=.7)
    nu,nd=E.nxt(tu),E.nxt(td)
    for N in(20,50,120):
        B_,F1,F2=E.events(h,l,E.roll(h,N,1),E.roll(l,N,-1))
        for x in(1.,2.):
            A=E.arrows(B_,F1,F2,h,l,c,D['at'],x,tu,td,nu,nd);u=np.zeros(n,bool);v=np.zeros(n,bool);u[A[A[:,2]>0,0]]=True;v[A[A[:,2]<0,0]]=True;D['c_mm%d_%d'%(N,x)]=(u,v)
    return D
def stops(D,A,SL,kind):
    _,_,_,_,_,_,_,o,h,l,c=D['P'];i,d=A[:,0],A[:,1];at=D['at'][i]
    if kind=='leg':return SL-d*.1*at
    if kind=='pull':q=A[:,2];return np.where(d==1,l[q],h[q])
    n=int(kind[1:]);lw=pd.Series(l).rolling(n).min().values[i];hg=pd.Series(h).rolling(n).max().values[i];return np.where(d==1,lw,hg)
def run(D,conf,pct,stop,sec):
    t,O,H,L,S,st,en,o,h,l,c=D['P'];TR,EV,CP,FP,HI,LO,ST=D['S'];cu,cd=D['c_'+conf]
    A,SL=pulls(TR,EV,CP,FP,HI,LO,h,l,c,pct,cu,cd);ok=(A[:,0]>300)&((c[A[:,0]]-SL)*A[:,1]>0);A=A[ok];SL=SL[ok]
    R=outcome(A[:,0],A[:,1],stops(D,A,SL,stop),O,H,L,S,en,60000 if sec<900 else 10**9);i,d=A[:,0],A[:,1];x=np.where(d==1,HI[i],LO[i])
    f=pd.DataFrame(dict(i=i,t=D['t'][i],d=d,w1=R[:,0],w2=R[:,1],w3=R[:,2],cost=R[:,3],risk=R[:,4]/D['at'][i],kind=A[:,3],nb=A[:,5],h0=D['H0'][0][i]*d,h1=D['H1'][0][i]*d,big=D['big'][i]*d))
    for q in(0,1):
        X=D['H%d'%q];hx=np.where(X[0][i]==1,X[4][i],X[5][i]);hs=np.where(X[0][i]==1,X[3][i],X[2][i]);f['z%d'%q]=(hx-c[i])/(hx-hs)     # how deep in the higher leg (0 extreme .. 1 start), only when same side
    f['dep']=np.where(d==1,(x-l[A[:,2]])/(x-SL),(h[A[:,2]]-x)/(SL-x));f['age']=i-A[:,4];return f[f.risk>0]
def random_(D,sec,stop,rng,step=7):
    """control: random candles, direction = chart structure trend"""
    t,O,H,L,S,st,en,o,h,l,c=D['P'];TR=D['S'][0];i=np.arange(301+rng.integers(step),D['n']-1,step);i=i[TR[i]!=0];d=TR[i].astype(np.int64);A=np.c_[i,d,i,i,i,i]
    R=outcome(i,d,stops(D,A,None,stop),O,H,L,S,en,60000 if sec<900 else 10**9)
    f=pd.DataFrame(dict(i=i,t=D['t'][i],d=d,w1=R[:,0],w2=R[:,1],w3=R[:,2],cost=R[:,3],risk=R[:,4]/D['at'][i],h0=D['H0'][0][i]*d,h1=D['H1'][0][i]*d,big=D['big'][i]*d));return f[f.risk>0]
def line(f,months=None):
    r=[]
    for k in(1,2,3):
        w=f['w%d'%k];m=w.notna();r+=[100*w[m].mean(),(w[m]*(k+1)-1-f.cost[m]).mean()]
    y=f.t.astype('int64').values;hf=np.median(y) if len(f) else 0
    a=lambda g:(g.w2*3-1-g.cost)[g.w2.notna()].mean()
    s='n%6d'%len(f)+(' %5.1f/mo'%(len(f)/months) if months else '')
    return s+' %4.1f/%4.1f/%4.1f R %+.3f %+.3f %+.3f halves %+.2f %+.2f stop %.1f'%(r[0],r[2],r[4],r[1],r[3],r[5],a(f[y<hf]),a(f[y>=hf]),f.risk.mean())
def months(Ds):return sum(len(np.unique((D['t']//2629800))) for D in Ds)
if __name__=='__main__':
    sec=int(sys.argv[1]);Ds=[piece(sec,P) for P in E.series(sec)];mo=months(Ds);print('=====',sec//60,'min, months',mo);G=lambda *a:pd.concat([run(D,*a) for D in Ds])
    rng=np.random.default_rng(1)
    for st in('w50','pull','leg'):
        if st=='w50':
            f=pd.concat([random_(D,sec,st,rng) for D in Ds]);print('RANDOM trend side   all  ',line(f));print('RANDOM + H0 same         ',line(f[f.h0==1]));print('RANDOM + H0 + big        ',line(f[(f.h0==1)&(f.big==1)]));print('RANDOM H0 against        ',line(f[f.h0==-1]))
        for cf in('touch','wma','prev','rej','mm20_1','mm50_1','mm120_1','mm120_2'):
            f=G(cf,.5,st,sec);print('%-5s %-8s all          '%(st,cf),line(f,mo));print('%-14s H0 same      '%'',line(f[f.h0==1],mo));print('%-14s H0 against   '%'',line(f[f.h0==-1],mo));print('%-14s H0+big       '%'',line(f[(f.h0==1)&(f.big==1)],mo))
