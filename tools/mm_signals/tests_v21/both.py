# v2.1 with both ticks = v2.0 with trend signals (charts from 15m): marks, lines, alerts, after history and live
from off import *
import off
rep=lambda x:x
def go(sec,a,n):
    d,_=win(sec,a,n);rq=Req(cand(86400));es=[make2(d,dict(xTr=True,xTl=True,xTa=True,xMr=True,xMc=True,xAc=True,xOp=True,**({'xSt':True} if s==V2 else {})),rq,src=s,vis=(d.TMl[-150],d.TMl[-1])) for s in(V1,V2)]
    al=[run(e) for e in es];f=lambda e:[x for k in('line','label','box') for x in [repr(sorted((p,q) for p,q in o.d.items() if p!='tooltip')) for o in e.reg.objs[k] if not o.dead]]
    print(sec,a,'alerts same',[x for x in al[0]]==[x for x in al[1]],len(al[0]),'drawings same',f(es[0])==f(es[1]),len(f(es[0])),flush=True)
if __name__=="__main__":
  for x in((900,'2025-01-20',5000),(3600,'2024-01-02',5000),(14400,'2022-02-01',4000)):go(*x)
