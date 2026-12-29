import sys,io,contextlib,mmrun
from plant16 import *
def both(k,cs,dt,n):                              # candles with stop and target of the running trade inside
    pass
W={x[0]:x for x in A+B2}
def cand(k,D,sym,tick,pp,want,m=12):
    r=rr(D);S=ref15.states(r,k,tick,pp);out=[]
    for i in range(1600,len(S)-1):
        s=S[i];pos=(r.c[i]-s['ll'])/(s['hh']-s['ll'])*100;dz=-1 if pos>=87.5 else 1 if pos<=12.5 else 0
        if want=='ended' and dz and s['maj'][0]==-dz and s['watch']==0 and s['maj'][2]:out.append(i+1)
        if want=='armx' and s['arm'] and s['maj'][2] and (r.h[i+1]>s['hh']+20*tick or r.l[i+1]<s['ll']-20*tick):out.append(i+1)
    return out[::max(1,len(out)//m)][:m],len(out)
def many(nm,want):
    _,a,b=W[nm];hit=n=0;t0=time.time()
    for k,cs,dt,sym in [('15m',900,'2022-01-03','eur'),('5m',300,'2024-06-01','gold'),('1h',3600,'2021-06-01','gold'),('1m',60,'2025-06-02','gold')]:
        CS[k]=cs;D=C.gold(cs,dt,20000);D=LL.fx(D) if sym=='eur' else D;tick=.00001 if sym=='eur' else .01;L,tot=cand(k,D,sym,tick,10 if sym=='eur' else 1,want);rnd=np.random.default_rng(3)
        good=0
        for pl in(0,1):
            mmrun.EXTRA[:]=[(a,b)] if pl else []
            for e in L[:8]:
                er,kd=LL.one(k,D,int(e),1500,sym,tick,np.random.default_rng(int(e)),None)
                if pl:hit+=bool(er)
                else:
                    good+=bool(er);n+=1
                    if er:print('   file itself wrong at',k,e,er[:2])
        print('  ',nm,k,'special moments',tot,'tested',len(L[:8]),'file wrong',good,'planted caught so far',hit,flush=True)
        if time.time()-t0>40:break
    print('PLANTED',nm,'CAUGHT' if hit else 'NOT CAUGHT',hit,'of',n,flush=True)
def longer(nm,sets):
    _,a,b=W[nm];hit=0
    for k,cs,dt,n in sets:
        CS[k]=cs;d=C.gold(cs,dt,n);RG=ref15.ranges(rr(d),k,'America/New_York');f=io.StringIO();res=[]
        for pl in(0,1):
            mmrun.EXTRA[:]=[(a,b)] if pl else []
            with contextlib.redirect_stdout(f):bad,_,_=test(k,d,'  ',tick=.01,quiet=True,RG=RG)
            res.append(sum(bad.values()))
        hit+=res[1]>0;print('  ',nm,k,dt,n,'file wrong',res[0],'planted wrong',res[1],flush=True)
    print('PLANTED',nm,'CAUGHT' if hit else 'NOT CAUGHT',flush=True)
j=int(sys.argv[1])
if j==0:many('row 3 forgets the arrow','ended')
if j==1:many('plan TP of the open candle','armx')
if j==2:longer('SL after TP',[('15m',900,'2021-01-04',15000),('1h',3600,'2021-01-04',15000),('15m',900,'2024-01-04',15000),('3m',180,'2025-06-02',12000)])
if j==3:longer('major 361',[('3m',180,'2024-01-04',15000),('15m',900,'2021-01-04',15000),('1m',60,'2025-10-06',15000),('5m',300,'2023-01-04',15000)])
