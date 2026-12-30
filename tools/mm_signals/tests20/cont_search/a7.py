from srch3 import *
# (tf, time, kind, side, entry) ; '-' = nothing running or waiting ; A/W = armed or waiting
ST=[(1,'29 15:45','C',1,621),(1,'29 18:43','C',1,621),(1,'30 12:57','C',1,219),
(3,'29 22:11','C',-1,765),(3,'29 22:36','C',-1,765),
(5,'29 18:35','C',1,634),(5,'29 22:15','C',1,436),(5,'29 23:45','A',1,350),(5,'30 12:55','R',1,250),
(15,'29 15:30','A',1,800),(15,'29 19:45','R',1,800),(15,'29 22:00','-',0,0),(15,'30 13:00','C',1,219),(60,'29 21:00','-',0,0)]
OPT=[('v1.9',dict(part=-99,rep=1))]+[('ON K%d'%k+(' after CONT only' if ks=='C' else ''),dict(K=k,KC=k,RA=ra,cap=cp,Ksrc=ks)) for ks in('CR','C') for k in(4,5,6,7,8,9,10,12) for ra in(0,) for cp in(None,56)]
OPT=[(a+(' RA%d cap%s'%(b['RA'],b['cap']) if 'RA' in b else ''),b) for a,b in OPT]
def j(a):
    n,seed=a;r=load(n,seed);N=len(r.c);i0=N-{1:2600,3:2000,5:2000,15:2000,60:600}[n]+seed*7;o=[]
    for _,q in OPT:
        run2(r,i0,**q);v=[]
        for m,t,k,d,e in ST:
            if m!=n:continue
            s=r.S.get(tm(r,t));v.append((s is None) if k=='-' else bool(s) and (s[0] in 'AW' if k=='A' else s[0]==k) and s[1]==d and abs(s[2]-106000-e)<=(30 if k=='C' else 1))
        o.append(v)
    return n,np.array(o,float)
if __name__=='__main__':
    A={}
    with ProcessPoolExecutor(4) as p:
        for n,v in p.map(j,[(n,s) for n in(1,3,5,15,60) for s in range(1,31)]):A[n]=A.get(n,0)+v/30
    M=np.hstack([A[n] for n in(1,3,5,15,60)])
    for (nm,_),m in zip(OPT,M):print('%-24s %.1f/14 '%(nm,m.sum()),(m*100).round().astype(int))
