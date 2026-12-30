import sys,inspect,time;sys.path.insert(0,'../c20')
import eng;eng.F='/root/.claude/uploads/eb6486b2-7cf2-5248-a237-c428eec1f5b4/106c9df0-HeatCharting_CF_EURUSD_1m_1.csv'
import srch3
s=inspect.getsource(srch3.run2).replace('same=0):','same=0,near=None,npip=None,fresh=None,gate=None):',1)
s=s.replace("and i>=free and i-e>=age and s and","and i>=free and i-e>=age and s and (near is None or abs((lo-l[e]) if s==1 else (h[e]-hi))<=near*r.at[i]) and (npip is None or abs((lo-l[e]) if s==1 else (h[e]-hi))<=npip*10) and (fresh is None or i-e<=fresh) and (gate is None or gate(r,i,s)) and")
assert 'npip*10' in s
exec(s,srch3.__dict__)
from srch3 import *
import a3b
_r2=srch3.run2
def run2(r,i0,**q):
    if not hasattr(r,'at'):r.at=pd.Series(r.tr).rolling(14).mean().values
    return _r2(r,i0,**q)
NB={1:3600,3:3000,5:3000,15:3000,30:2700,60:1100,120:780,180:520,240:390};BK={1:3000,3:2400,5:2400,15:2300,30:1800,60:700,120:400,180:140,240:28}
BK[180]=150;BK[240]=30
def load2(n,seed):return prep(agg(a3b.patched(seed),n).iloc[-NB[n]:],n)
# C = exact running CONT (entry), L = last finished/started trade, '-' nothing
ST=[(1,'29 13:34','C',1,621),(1,'29 18:43','C',1,621),(1,'30 01:15','C',1,219),(1,'30 12:57','C',1,219),(1,'30 14:07','C',1,75),(1,'30 18:40','C',1,-31),
(3,'29 21:03','C',-1,765),(3,'29 22:36','C',-1,765),(3,'30 14:06','LR',1,250),
(5,'29 18:35','C',1,634),(5,'29 22:15','C',1,436),(5,'29 23:45','A',1,350),(5,'30 12:55','R',1,250),(5,'30 14:05','LR',1,250),
(15,'29 15:30','A',1,800),(15,'29 19:45','R',1,800),(15,'29 22:00','-',0,0),(15,'30 01:15','C',1,219),(15,'30 14:00','LC',1,219),
(30,'30 13:00','R',1,300),(30,'30 14:00','LR',1,300),(30,'30 19:00','C',1,29),
(60,'29 21:00','-',0,0),(60,'30 07:30','C',1,258),(60,'30 13:30','LC',1,258),(60,'30 19:30','C',1,95),
(120,'30 13:30','LR',1,1000),(120,'30 19:30','C',1,95),(180,'30 12:30','LR',1,1000),(180,'30 18:30','-',0,0),(240,'30 11:30','LR',1,1000),(240,'30 19:30','C',1,95)]
TF=(1,3,5,15,30,60,120,180,240)
def ev(r,n):
    v=[]
    for m,t,k,d,e in ST:
        if m!=n:continue
        i=tm(r,t);s=r.S.get(i)
        if k[0]=='L':
            x=[x for x in r.T if x['t']<=i];x=x[-1] if x else None;v.append(bool(x) and x['k']==k[1] and x['d']==d and abs(x['en']-106000-e)<=(6 if k[1]=='C' else 1));continue
        v.append((s is None) if k=='-' else bool(s) and (s[0] in 'AW' if k=='A' else s[0]==k) and s[1]==d and abs(s[2]-106000-e)<=(6 if k=='C' else 1))
    return v
OPT=[]
def j(a):
    n,seed=a;r=load2(n,seed);i0=max(362,len(r.c)-BK[n]+(seed*7 if n<60 else seed));return n,np.array([ev(run2(r,i0,**q),n) for _,q in OPT],float)
def table(seeds=6,top=20,must=()):
    A={}
    with ProcessPoolExecutor(4) as p:
        for n,v in p.map(j,[(n,s) for n in TF for s in range(1,seeds+1)]):A[n]=A.get(n,0)+v/seeds
    M=np.hstack([A[n] for n in TF]);q=M.sum(1);print([(s[0],s[1],s[2]) for s in ST])
    for k in list(must)+list(np.argsort(-q,kind='stable')[:top]):print('%-34s %.1f/%d'%(OPT[k][0],q[k],M.shape[1]),' '.join(''.join('%x'%int(round(x*10)) if x<1 else 'X' for x in A[n][k]) for n in TF))
    return M
OPT+=[('v1.10',dict(K=7,KC=7,RA=0)),('OFF',dict(part=-99))]+[('K%d KC%d RA%d AB%d %s'%(k,kc,ra,ab,'%s=%s'%z),{**dict(K=k,KC=kc,RA=ra,AB=ab),z[0]:z[1]}) for k in(4,5,6,7,8,9,10,11,12) for kc in(3,4,5,6,7) for ra in(0,1) for ab in(0,1) for z in(('age',0),('near',.1),('near',.2),('near',.3),('near',.5),('near',1.),('npip',.3),('npip',.6),('npip',1.),('npip',2.),('fresh',0),('fresh',1),('fresh',3),('fresh',8))]
if __name__=='__main__':t=time.time();table(must=(0,1));print(len(OPT),round(time.time()-t))
