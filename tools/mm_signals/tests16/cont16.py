from c16 import *
for k,cs,dt,n in [('5m',300,'2024-11-01',6000),('1h',3600,'2023-01-03',5000),('1m',60,'2026-03-02',5000)]:
    CS[k]=cs;d=C.gold(cs,dt,n)
    for ov,rk in [(dict(iCon=True),dict(cont=(7,.3,50))),(dict(iCon=True,iCoA=3,iCoD=1.0,iCoT=2000),dict(cont=(3,1.0,2000))),(dict(iCan=False,iExp=0),dict(cancel=0,expiry=0)),(dict(iExp=5,iMin=30,iMaj=60),dict(expiry=5,A=30,N=60))]:
        test(k,d,'settings',tick=.01,ov=ov,rk=rk)
