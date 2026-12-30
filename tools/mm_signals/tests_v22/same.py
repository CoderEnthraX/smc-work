# Strict with the main system OFF = v2.1: every drawing, cell, alert (hover: the new rule text cut out)
from off import *
import re
V1=V2.replace('v2.2','v2.1')
cl=lambda x:re.sub(r'\\n(\\\\n)*Strong rule: (Strict|passes [A-Za-z, ]+)','',re.sub(r' \(Strong rule: \w+\)| \(rule: \w+\)','',re.sub(r'EnthraX v[0-9.]+','EnthraX',x)))
def go(sec,a,n):
    d,_=win(sec,a,n);rq=Req(cand(86400));es=[make2(d,dict(xSys=False,xEw=True,xTr=True,xSt=True,xTl=True,xTb=True,xTa=True),rq,src=s,vis=(d.TMl[-150],d.TMl[-1])) for s in(V1,V2)];al=[run(e) for e in es]
    q=[[re.sub(r'(\\+n)+$','',z) for z in map(cl,snap(e)[0])] for e in es];df=[(x,y) for x,y in zip(*q) if x!=y]
    print(sec,a,'alerts same',al[0]==al[1],len(al[0]),'drawings',len(q[0]),len(q[1]),'different',len(df),[next((x[max(0,k-60):k+80],y[max(0,k-60):k+80]) for k in range(len(x)) if x[k:k+1]!=y[k:k+1]) for x,y in df[:3]],flush=True)
go(*[(900,'2025-01-20',5000),(3600,'2024-01-02',5000),(300,'2024-03-01',5000)][int(sys.argv[1])])
