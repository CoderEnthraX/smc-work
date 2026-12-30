from new import *
from rn1 import nice
import math,itertools
W=[(1,'30 18:39','30 18:39',1),(1,'30 14:01','30 14:03',1),(1,'30 01:14','30 01:14',1),(1,'29 13:33','29 13:33',1),(3,'29 20:51','29 21:00',-1),(5,'29 18:20','29 18:25',1),(5,'29 21:50','29 22:05',1),(15,'29 22:30','30 01:00',1),(30,'30 16:00','30 18:30',1),(60,'30 01:30','30 06:30',1),(60,'30 18:30','30 18:30',1),(120,'30 07:30','30 17:30',1),(240,'30 15:30','30 15:30',1)]
D={n:agg(n) for n in{w[0] for w in W}}
def base(q,kind,L):
    pc=q.close.shift();tr=pd.concat([q.high-q.low,(q.high-pc).abs(),(q.low-pc).abs()],axis=1).max(axis=1)
    if kind=='sma':return tr.rolling(L).mean()
    if kind=='rma':return tr.ewm(alpha=1/L,adjust=False).mean()
    if kind=='ema':return tr.ewm(span=L,adjust=False).mean()
    w=np.arange(1,L+1);return tr.rolling(L).apply(lambda x:(x*w).sum()/w.sum(),raw=True)
def test(ab,tol,mult,noise=0,show=0):
    ok=[]
    for (n,a,b,s) in W:
        q=D[n];A=ab[n];i0,i1=[q.index.get_indexer([pd.Timestamp('2026-12-'+t,tz='Asia/Kolkata')])[0] for t in(a,b)];g=[]
        for i in range(i0,i1+1):
            st=nice(mult*A.iloc[i]*(1+noise));r=q.iloc[i];c=r.close;k=math.floor(s*c/st+1e-6)*st*s;w=r.low if s==1 else r.high
            if s*(w-k)<=tol*1e-4+1e-9 and s*(q.close.iloc[i-1]-k)>1e-9:g.append(i)
        ok.append(bool(g) and g[0]==i1)
    return ok
if __name__=='__main__':
    R=[]
    for kind in('sma','rma','ema','wma'):
        for L in(5,7,10,14,20,50):
            for off in(0,1):
                ab={n:base(D[n],kind,L).shift(off) for n in D}
                for mult in(1,1.5,2,2.5,3):
                    for tol in(2.1,2.3,2.5,3.):R.append((np.mean([sum(test(ab,tol,mult,z)) for z in(-.03,0,.03)]),kind,L,off,mult,tol,''.join('X' if x else '-' for x in test(ab,tol,mult))))
    R.sort(key=lambda x:-x[0]);print([w[:3:2] for w in W])
    for r in R[:22]:print('%.2f/%d'%(r[0],len(W)),*r[1:])
    print([r for r in R if r[1:5]==('sma',10,0,2)])
