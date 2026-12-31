import sys;sys.path.insert(0,'/tmp/claude-0/s/626716654269/scratchpad/best')
import numpy as np,pandas as pd,eng as E,cont as C
g=np.load('../indep2/gold_p5.npz');a=np.load(E.SP+'early/all15.npz')
print({k:g[k][-2:] for k in g.files}, a['t'][-1])
ut=g['t'];ut=ut if ut.max()<1e12 else ut//1000
NY=lambda t:(pd.DatetimeIndex(pd.to_datetime(t,unit='s',utc=True)).tz_convert('America/New_York').tz_localize(None)-pd.Timestamp('1970-01-04 17:00')).total_seconds().values.astype(np.int64)
def fold(t,o,h,l,c,s):
    k=NY(t)//s;st=np.flatnonzero(np.r_[True,np.diff(k)!=0]);en=np.r_[st[1:],len(t)]-1
    return t[st],o[st],np.maximum.reduceat(h,st),np.minimum.reduceat(l,st),c[en],t[en]
def sigs(t,o,h,l,c):
    pc=np.r_[c[0],c[:-1]];at=E.wma(np.maximum(h,pc)-np.minimum(l,pc),14);d=np.diff(E.wma(c,14),prepend=np.nan);u=d>1e-7*c;v=d<-1e-7*c;tu=u&~np.r_[False,u[:-1]];td=v&~np.r_[False,v[:-1]]
    return {N:C.sig(*E.events(h,l,E.roll(h,N,1),E.roll(l,N,-1))[:2],h,l,c,at,tu,td,2.,True) for N in(120,360)}
def day():
    return fold(*[g[k] if k!='t' else ut for k in('t','o','h','l','c')],86400)
D=day();dt=NY(D[0])//86400;dc=D[4]
def big(t,c):
    j=np.searchsorted(dt,NY(t)//86400)-1;p=lambda m:np.where(j-m+1>=0,dc[np.maximum(j-m+1,0)],np.nan)
    A=np.stack([c-p(m) for m in(60,120,250)]);return np.where((A>0).all(0),1,np.where((A<0).all(0),-1,0))
if __name__=='__main__':
    for s,f in((14400,'2026-06-20'),(3600,'2026-11-25')):
        B=fold(*[g[k] if k!='t' else ut for k in('t','o','h','l','c')],s);t,o,h,l,c,te=B;T=big(te,c);S=sigs(t,o,h,l,c);ts=pd.to_datetime(t,unit='s')
        k=ts>=f;print(s,'high',ts[k][h[k].argmax()],h[k].max(),'low',ts[k][l[k].argmin()],l[k].min(),'last',ts[-1],c[-1],'bars',k.sum())
        for i,w,d in S[360]:
            if ts[i]>=pd.Timestamp(f):
                e=c[i];sl=(l if d==1 else h)[w];r=abs(e-sl);res=''
                for m in range(i+1,len(c)):
                    q=(h[m]-e if d==1 else e-l[m])/r
                    if (l[m]<=sl if d==1 else h[m]>=sl):res+=' SL@%d'%(m-i);break
                    for R in(1,2,3):
                        if q>=R and '%dR'%R not in res:res+=' %dR'%R
                print(ts[i],i,'BUY ' if d==1 else 'SELL','%.0f sl %.0f big %+d'%(e,sl,T[i]),res)
