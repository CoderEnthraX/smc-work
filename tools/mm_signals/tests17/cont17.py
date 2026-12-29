from c17 import *
import last17 as LL
p=int(sys.argv[1]);k,cs,dt,n=[('5m',300,'2024-11-01',6000),('1h',3600,'2023-01-03',5000),('1m',60,'2026-03-02',5000),('15m',900,'2022-03-01',6000)][p]
CS[k]=cs;d=C.gold(cs,dt,n);e=LL.fx(d)
S_=[(dict(iCon=True),dict(cont=(7,.3,50))),(dict(iCon=True,iCoA=3,iCoD=1.0,iCoT=2000.0),dict(cont=(3,1.0,2000))),(dict(iCan=False,iExp=0),dict(cancel=0,expiry=0)),(dict(iExp=5,iMin=30,iMaj=60),dict(expiry=5,A=30,N=60)),(dict(iExp=20),dict(expiry=20)),(dict(iExp=0,iSl=60),dict(expiry=0,stop=60)),(dict(iSl=300),dict(stop=300))]
for ov,rk in S_:
    test(k,d,'gold settings',tick=.01,ov=ov,rk={q:v for q,v in rk.items() if q!='cont'})     # gold: CONT ON must change nothing
    test(k,e,'forex settings',sym='eur',ov=ov,rk=rk)
