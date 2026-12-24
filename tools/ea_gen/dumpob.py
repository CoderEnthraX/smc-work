# the OB + FVG strategy's own Pine run (../ob/prun.py): order calls per bar + trades, and the candles for the C++ build
import sys,pickle; W,N=map(int,sys.argv[1:3]); sys.argv=['x']; sys.path[:0]=['../ob']
import numpy as np, prun, suite
C=list(suite.CFG)+[('5m alternate rule',300,50000,dict(msInt=True,msInn=True,altMode=True)),('5m pullback rules',300,60000,dict(msInt=True,msInn=True,pbSwp2=True)),('5m pullback 1 2',300,90000,dict(msInt=True,pbBodyOn=True,pbBodyRef=True)),
 ('5m alt + swp2 + pivot 3',300,150000,dict(msInt=True,msInn=True,altMode=True,pbSwp2=True,inPivK=3)),('1m % equity',60,1500000,dict(msInt=True,rkMode='% of equity',rkPct=1.0,rkMax=4)),('5m kz shift',300,200000,dict(msNone=True,kzTL=True,kzTN=True,kzShift=1)),('5m kz shift -3',300,210000,dict(msNone=True,kzTA=True,kzShift=-3)),
 ('15m strong, sweep 4h off, BE TP2 max 5',900,60000,dict(msInt=True,msInn=True,msStr=True,rkMax=5,tpP1=25.0,tpP2=25.0,tpP3=25.0,tpBe='After TP2',rkAmt=400.0)),('1m none max 20',60,1700000,dict(msNone=True,rkMax=20,tpFin='TP3',tpP1=33.0,tpP2=33.0,tpBe='After TP1',rkAmt=200.0)),('5m sweep 15m old',300,300000,dict(msInt=True,msInn=True,msOld=True,msSwTf='15 minutes',obStp='FVG far edge',obEnt='FVG near edge',obBuf=1.0))]
ev=[]
B=prun.Broker
_me=prun.make_env
def me(*a):
    g=_me(*a); import math; g['math'].round_to_mintick=lambda x: None if x is None else round(math.floor(x/0.01+0.5)*0.01,8)
    return g
prun.make_env=me
def en(s,id,d,qty=None,limit=None,alert_message=None,comment=None): s.entries[id]=[d,qty,limit,'']; s.events.append(('E',id,d,qty,limit))
def ex(s,id,fe,stop=None,limit=None,alert_message=None): s.exits[id]=[fe,stop,limit,'']; s.events.append(('X',id,fe,stop,limit))
def ca(s,id): s.entries.pop(id,None); s.exits.pop(id,None); s.events.append(('C',id))
B.entry,B.exit,B.cancel=en,ex,ca
for j,(nm,cs,n0,cfg) in enumerate(C):
    if j%N!=W: continue
    n=12000; r=prun.run(cs,n0,n,cfg); b='dato/o%02d'%j
    A=[[x*1000 for x in r['T']],[(x+cs)*1000 for x in r['T']],r['O'],r['H'],r['L'],r['C'],[0]*n]
    with open(b+'.bin','wb') as w:
        np.array([n,cs,0,0],np.int64).tofile(w)
        for a in A: np.array(a,np.float64).tofile(w)
        np.zeros(n,np.int32).tofile(w)
    open(b+'.set','w').write('\n'.join('%s %s'%(k,v) for k,v in cfg.items())+'\n')
    pickle.dump(dict(nm=nm,cs=cs,n=n,calls=[x['ev'] for x in r['log']],trades=[(t.eid,t.d,t.q,t.px,t.bar,t.xid,t.xpx,t.xbar,t.pnl) for t in r['g']['broker'].closed],opn=[(t.eid,t.d,t.q,t.px,t.bar) for t in r['g']['broker'].open]),open(b+'.pkl','wb'))
    print(nm,len(r['closed']),flush=True)
print('END')
