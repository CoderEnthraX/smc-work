import sys;from bx import *;from sets import S,RUNS;from multiprocessing import Pool;from collections import Counter
def md(E,P,d,ovr):
    for e,p in zip(E,P):e.hsf=HS(p,d,ovr)
C.modes=md
def on(j):
    """signals ON: everything of v2.0 still there and the same; object limits"""
    nm,(cs,n0,n,mo)=j;live=mo=='live';d=B.Data(cs,n0,n,pre_days=400);o={**S[nm],'sgAl':'Signals + price in the pullback zone'}
    a,b=env(OLD,'OLD',d,o,live),env(NEW,'NEW',d,o,live);bad=0;mx=Counter();own=0
    for i in range(n):
        a.step(i,n);b.step(i,n)
        if live and i%25==0 or i==n-1:
            mine={id(x) for k in('sgLi','sgLt','sgLb') for x in b.g[k]}|{id(b.g['sgT'])};own+=len(mine)
            for k in('line','label','box','table'):
                f=lambda e:Counter(str(B.norm(x.d)) for x in e.reg.live[k] if not x.dead and id(x) not in mine);bad+=f(a)!=f(b);mx[k]=max(mx[k],b.reg.nlive[k])
        if live:bad+=[x for x in b.alerts if '/3 signal' not in x[0] and '/3 zone' not in x[0]]!=a.alerts
        bad+=a.plots!=b.plots
    return 'ON',nm,cs,mo,'BAD %d'%bad if bad else 'same',dict(mx),'mine',own,'auto-deleted',sum(x.auto for k in('line','label','box') for x in b.reg.objs[k])
def go(j):return on(j[1:]) if j[0]=='on' else ('OK' if (r:=C.run(j[1]))[4]=={} else 'BAD',)+r
if __name__=='__main__':
    J=[]
    for z,(k,v) in enumerate(S.items()):
        for r in ({z%9,(z+4)%9} if 'mdSel' not in v else {3,1}):
            c,a,n,m=RUNS[r];J.append(('off',(k,{**v,'sgOn':False},(c,a,min(n,3000 if m=='end' else 800),m),OLD,NEW,0)))
    J+=[('on','hist',(900,60000,1500,'live')),('on','disp3',(300,200000,1500,'live')),('on','default',(60,1500000,1500,'live')),('on','eq',(3600,8000,1200,'live')),('on','kz',(900,20000,5000,'end'))]
    b=0
    with Pool(4) as p:
        for r in p.imap_unordered(go,J):
            q=r[0]=='BAD' or 'BAD' in str(r[4]);b+=q
            if q or r[0]=='ON':print(str(r)[:900],flush=True)
    print('runs',len(J),'bad',b)
