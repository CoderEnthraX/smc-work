# everything ON, every candle is the last one: no error, object limits
from run2 import *
import sig31 as G
j=int(sys.argv[1]);k,ov=[(0,{}),(5,dict(sBad=True,iKeep=150)),(4,dict(sBad=True,sCnt=True,iKeep=100)),(2,dict(pMa=True))][j];sec,a,n=G.J[k];d=G.V(sec,a,1800);rq=Req(cand(86400));mx={q:0 for q in('line','label','box')}
def each(e,i):
    for q in mx:mx[q]=max(mx[q],e.reg.nlive[q])
e=make2(d,dict(ALL,nFo=True,nAg=True,nLi=True,nSc=True,nAl=True,nMt=True,pSt=True,pBa=True,pVs=True,pAl=True,pVx=.3,pSc=100.,pSx=.1,pBn=100,**ov),rq,live=True,vis=(d.TMl[-150],d.TMl[-1]));al=run(e,each=each);print(sec,ov,'max',mx,'auto-del',sum(o.auto for q in mx for o in e.reg.objs[q]),'alerts',len(al),flush=True)
