import sys;import numpy as np,pandas as pd;import eng as E
z=np.load(E.SP+'early/all15.npz');lo=lambda t:((pd.DatetimeIndex(pd.to_datetime(t,unit='s',utc=True)).tz_convert('America/New_York').tz_localize(None)-pd.Timestamp('1970-01-04 17:00')).total_seconds().values.astype(np.int64))//86400
dd=lo(z['t']);e=np.r_[np.flatnonzero(np.diff(dd)),len(dd)-1];day=dd[e];dc=z['c'][e]
def go(sec,N,k,x):
    out={}
    for t,O,H,L,S,st,en,o,h,l,c in E.series(sec):
        n=len(c);pc=np.r_[c[0],c[:-1]];tr=np.maximum(h,pc)-np.minimum(l,pc);at=E.wma(tr,14);d=np.diff(E.wma(c,k),prepend=np.nan);u=d>1e-7*c;v=d<-1e-7*c;tu=u&~np.r_[False,u[:-1]];td=v&~np.r_[False,v[:-1]]
        B,D,F=E.events(h,l,E.roll(h,N,1),E.roll(l,N,-1));A=E.arrows(B,D,F,h,l,c,at,float(x),tu,td,E.nxt(tu),E.nxt(td));A=A[(en[A[:,0]]<len(O))]
        i=A[:,0];s=np.sign(A[:,2]);j=np.searchsorted(day,lo(t[en[i]-1]))-1     # last FINISHED day
        ok=j>=251;cc=c[i];p=lambda m:np.where(ok,dc[np.maximum(j-m+1,0)],np.nan);T=np.where((cc>p(60))&(cc>p(120))&(cc>p(250)),1,np.where((cc<p(60))&(cc<p(120))&(cc<p(250)),-1,0))
        y=pd.DatetimeIndex(pd.to_datetime(t[st[i]],unit='s')).year.values-2004;yr=np.zeros(n,np.int64);yr[i]=y
        for nm,mk in(('all',ok),('with',ok&(T==s)),('mixed',ok&(T==0)),('against',ok&(T==-s)),('with buy',ok&(T==s)&(s>0)),('with sell',ok&(T==s)&(s<0))):
            R=out.setdefault(nm,np.zeros((23,14)));E.score(A[mk],O,H,L,S,en,h,l,np.nan_to_num(at),yr,23,60000 if sec<900 else 10**9,R)
    return out
m=lambda q:(q[2]/max(q[0],1)+q[5]/max(q[3],1)+q[8]/max(q[6],1))/3
rg=np.random.default_rng(1)
for sec in map(int,sys.argv[1].split(',')):
    print('=====',sec//60,'min',flush=True)
    for N,x in((120,1),(120,2),(120,3),(360,2)):
        o=go(sec,N,14,x);Y=[y for y in range(23) if o['all'][y,9]>0]
        for nm in o:
            if x==1 and nm in('with buy','with sell','mixed') or N==360 and nm!='with':continue
            R=o[nm][Y];q=R.sum(0);h=len(Y)//2;b=[m(R[rg.integers(0,len(Y),len(Y))].sum(0)) for _ in range(500)]
            print('  N%d BO%d %-9s n%6d %5.1f/mo %4.1f/%4.1f/%4.1f R %+.3f %+.3f %+.3f halves %+.2f %+.2f avg 95%% %+.2f..%+.2f removed %.0f%%'%(N,x,nm,q[9],q[9]/len(Y)/12,*[100*q[3*k+1]/max(q[3*k],1) for k in range(3)],*[q[3*k+2]/max(q[3*k],1) for k in range(3)],m(R[:h].sum(0)),m(R[h:].sum(0)),*np.percentile(b,[2.5,97.5]),100*q[10]/max(q[9],1)))
