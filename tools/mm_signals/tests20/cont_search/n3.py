from srch3 import *
import a3b
NB={1:3200,3:2600,5:2600,15:2600,30:2600,60:1000,120:780,180:520,240:390};BK={1:2600,3:2000,5:2000,15:2000,30:1700,60:600,120:400,180:300,240:200}
def load2(n,seed):
    y=agg(a3b.patched(seed),n);return prep(y.iloc[-NB[n]:],n)
from a7 import ST as ST0
N1=[(30,'30 13:00','R',1,300),(60,'30 12:40','C',1,258),(120,'30 13:00','-',0,0),(180,'30 13:00','-',0,0),(240,'30 13:00','-',0,0),(120,'x','M',1,1000),(180,'x','M',1,1000),(240,'x','M',1,1000)]
ST=ST0+N1;TF=(1,3,5,15,30,60,120,180,240)
OPT=[('v1.9',dict(part=-99,rep=1))]+[('K%d KC%d RA%d age%d ks%s'%(k,kc,ra,ag,ks),dict(K=k,KC=kc,RA=ra,age=ag,Ksrc=ks)) for k in(6,7,8,9,10,11,12,14) for kc in(6,7,8,9,10,12) for ra in(0,1) for ag in(0,1) for ks in('CR','CRW')]
def j(a):
    n,seed=a;r=load2(n,seed);N=len(r.c);i0=N-BK[n]+seed*(7 if n<60 else 2);o=[]
    for _,q in OPT:
        run2(r,i0,**q);v=[]
        for m,t,k,d,e in ST:
            if m!=n:continue
            if k=='M':
                x=r.T[-1] if r.T else None;v.append(bool(x) and x['k']=='R' and abs(x['en']-106000-e)<=1);continue
            s=r.S.get(tm(r,t));v.append((s is None) if k=='-' else bool(s) and (s[0] in 'AW' if k=='A' else s[0]==k) and s[1]==d and abs(s[2]-106000-e)<=(6 if k=='C' else 1))
        o.append(v)
    return n,np.array(o,float)
def table(nm=None,seeds=12):
    A={}
    with ProcessPoolExecutor(4) as p:
        for n,v in p.map(j,[(n,s) for n in TF for s in range(1,seeds+1)]):A[n]=A.get(n,0)+v/seeds
    M=np.hstack([A[n] for n in TF]);print([ (s[0],s[1],s[2]) for n in TF for s in ST if s[0]==n])
    q=M.sum(1);o=[0]+[k for k in range(len(OPT)) if OPT[k][0]=='K7 KC7 RA0 age0']+list(np.argsort(-q)[:14])
    for k in o:print('%-28s %.1f/%d '%(OPT[k][0],q[k],M.shape[1]),(M[k]*100).round().astype(int))
if __name__=='__main__':
    import time;t=time.time();table(seeds=8);print(round(time.time()-t))
