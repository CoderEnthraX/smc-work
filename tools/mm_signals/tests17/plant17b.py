# planted mistakes that need special moments: the test looks for such candles first
import sys,io,contextlib,mmrun
from plant17 import *
W={x[0]:x for x in A+B2};SETS=[('15m',900,'2022-01-03','eur'),('5m',300,'2024-06-01','gold'),('1h',3600,'2021-06-01','gold'),('1m',60,'2025-06-02','gold')]
def data(k,cs,dt,sym,n=12000):
    CS[k]=cs;D=C.gold(cs,dt,n);D=LL.fx(D) if sym=='eur' else D;return D,.00001 if sym=='eur' else .01,10 if sym=='eur' else 1
def many(nm,want):                                # moments inside an open candle
    _,a,b=W[nm];hit=n=wr=0
    for k,cs,dt,sym in SETS:
        D,tick,pp=data(k,cs,dt,sym);r=rr(D);RG=ref15.ranges(r,k,'America/New_York');S=ref15.states(r,k,tick,pp,RG=RG);S2=ref15.states(r,k,tick,pp,RG=RG,expiry=0) if want=='old' else None;out=[]
        for i in range(1600,len(S)-1):
            s=S[i];pos=(r.c[i]-s['ll'])/(s['hh']-s['ll'])*100;dz=-1 if pos>=87.5 else 1 if pos<=12.5 else 0
            if want=='ended' and dz and s['maj'][0]==-dz and s['watch']==0 and s['maj'][2]:out.append(i+1)
            if want=='armx' and s['arm'] and s['maj'][2] and (r.h[i+1]>s['hh']+20*tick or r.l[i+1]<s['ll']-20*tick):out.append(i+1)
            if want=='old' and s['z'] is None and s['arm'] is None and S2[i]['arm']:out.append(i+1)
        tot=len(out);out=out[::max(1,tot//6)][:6]
        for pl in(0,1):
            mmrun.EXTRA[:]=[(a,b)] if pl else []
            for e in out:
                er,kd=LL.one(k,D,int(e),1500,sym,tick,np.random.default_rng(int(e)),None)
                if pl:hit+=bool(er)
                else:
                    n+=1;wr+=bool(er)
                    if er:print('   file itself wrong at',k,e,er[:2])
        print('  ',nm,k,'such moments',tot,flush=True)
    print('PLANTED %-34s'%nm,'CAUGHT' if hit else 'NOT CAUGHT',hit,'of',n,'| the file itself wrong',wr,flush=True)
def age(nm):                                      # an order made on the last allowed candle
    _,a,b=W[nm];hit=n=wr=0
    for k,cs,dt,sym in SETS:
        D,tick,pp=data(k,cs,dt,sym);r=rr(D);RG=ref15.ranges(r,k,'America/New_York')
        for X in(50,40,30,20,15):
            S=ref15.states(r,k,tick,pp,RG=RG,expiry=X);ev=[i for i in range(1500,len(S)-30) if S[i]['z'] and S[i]['z'][4]==0 and S[i]['z'][5]==i and i-S[i]['maj'][1]==X-1]
            for i in ev[:1]:
                q=slice(i-1400,i+30);d=Data(cs,D.Tl[q],D.Ol[q],D.Hl[q],D.Ll[q],D.Cl[q]);res=[]
                for pl in(0,1):
                    mmrun.EXTRA[:]=[(a,b)] if pl else []
                    with contextlib.redirect_stdout(io.StringIO()):bad,_,_=test(k,d,' ',tick=tick,sym=sym,ov=dict(iExp=X),rk=dict(expiry=X),quiet=True)
                    res.append(sum(bad.values())>0)
                n+=1;wr+=res[0];hit+=res[1]
    print('PLANTED %-34s'%nm,'CAUGHT' if hit else 'NOT CAUGHT',hit,'of',n,'| the file itself wrong',wr,flush=True)
j=sys.argv[1]
if j=='0':many('row 3 by the last arrow','ended')
if j=='1':many('plan TP of the open candle','armx')
if j=='2':many('old armed setup still shown','old')
if j=='3':age('old star 1 candle early')
if j=='4':many('row 3 forgets the arrow','ended')
