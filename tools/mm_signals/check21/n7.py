import srch3,inspect,numpy as np
s=inspect.getsource(srch3.run2).replace('same=0):','same=0,tr_=None,frm=0):',1)
s=s.replace("and i>=free and i-e>=age and s and","and i>=free and i-e>=age and s and (tr_ is None or r.F[tr_][s][i]) and")
a_="x['r']='SL' if a else 'TP'"
assert a_ in s
s=s.replace(a_,a_+"\n                    if frm and x['k']=='C':free=max(free,x['t']-1+KC,i+(frm>1))").replace("if x['k'] in Ksrc:","if x['k'] in Ksrc and not(frm and x['k']=='C'):")
assert "tr_ is None or" in s
ns=srch3.__dict__;exec(s,ns)
import n4,n3
from n3 import *
import pandas as pd
def feats(r):
    o,h,l,c=r.o,r.h,r.l,r.c;S=pd.Series;pc=S(c).shift().values;m=S(c).shift().rolling(14).mean().values;F={}
    for d in(1,-1):
        A=d*(c-m)<0;adv=d*(c-o)<0;sw=(l<S(l).shift().values) if d==1 else (h>S(h).shift().values);dn=d*(c-pc)<0
        def pl(N):
            a=S(h).rolling(N).max().values;b=S(l).rolling(N).min().values;x=(c-b)/np.maximum(a-b,1);return x if d==1 else 1-x
        deeper=d*(c-m)<=d*S(c-m).shift().values
        G=dict(avg=A,adv=adv,sweep=sw,down=dn,advORstar=adv,p10=pl(10)<=.25,p14=pl(14)<=.25,p20=pl(20)<=.25,p50=pl(50)<=.15,p120=pl(120)<=.12,p5=pl(5)<=.3,lowc=pl(10)<=.12)
        for a in G:F.setdefault(a,{})[d]=G[a]
        for a in('adv','sweep','p10','p14','p20','p50','p120','p5'):F.setdefault('avg+'+a,{})[d]=A&G[a]
        for a in('p10','p20','p50','p120'):F.setdefault('avg+adv+'+a,{})[d]=A&adv&G[a];F.setdefault('avg+sweep+'+a,{})[d]=A&sw&G[a]
        F.setdefault('avg+outer8',{})[d]=A&(((c-r.L) if d==1 else (r.H-c))<=.125*(r.H-r.L));F.setdefault('avg+q25',{})[d]=A&(((c-r.L) if d==1 else (r.H-c))<=.25*(r.H-r.L))
        F.setdefault('avgturned',{})[d]=A&(d*S(c-m).shift().values<0)
    e=0
    for N in(10,20,30,50):
        lo=(l<=S(l).rolling(N).min().values+1.5);hi=(h>=S(h).rolling(N).max().values-1.5)
        for m in(1,2,3,8):
            F['x%d_%d'%(N,m)]={1:S(lo.astype(float)).rolling(m).max().values>0,-1:S(hi.astype(float)).rolling(m).max().values>0}
            F['x%d_%d+avg'%(N,m)]={d:F['x%d_%d'%(N,m)][d]&F['avg'][d] for d in(1,-1)}
    return F
_r=ns['run2']
def run2(r,i0,**q):
    if not hasattr(r,'F'):r.F=feats(r)
    return _r(r,i0,**q)
n3.run2=run2
import a3b
r=load2(5,1);names=list(feats(r))
names=[q for q in names if q[0]=='x' or q in('avg','avg+adv','down','avg+p5','avg+sweep')]
n3.OPT[:]=[('v1.9',dict(part=-99,rep=1)),('K7 KC7 RA0 age0',dict(K=7,KC=7,RA=0))]+[('K%d KC%d frm%d AB%d %s'%(k,kc,fr,ab,a),dict(K=k,KC=kc,RA=0,AB=ab,frm=fr,tr_=a)) for k in(0,1,3,6,7,10,14) for kc,fr in((0,0),(2,0),(5,0),(6,0),(7,0),(5,1),(7,1),(8,1),(10,1),(7,2)) for ab in(1,0) for a in names]
if __name__=='__main__':
    import time;t=time.time();table(seeds=4);print(len(n3.OPT),round(time.time()-t))
