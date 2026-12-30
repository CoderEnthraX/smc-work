# everything ON, every candle is the last one (closed): no error, object limits, table; many arrows + removed ones
from run2 import *
from off import SYM
j=int(sys.argv[1]);sec,a,n,ov=[(900,'2025-01-20',2600,{}),(60,'2024-04-08',2600,dict(sBad=True,iKeep=150)),(14400,'2024-01-02',2600,dict(sBad=True,sCnt=True,iKeep=100)),(86400,'2021-02-01',1300,{})][j]
d,_=win(sec,a,n);c=cand(900);t0=pd.Timestamp(a,tz='UTC').timestamp();rq=Req(cand(86400),[x[(c[0]>t0-86400*40)&(c[0]<t0+86400*30)] for x in c] if sec<900 else None)
mx={q:0 for q in('line','label','box')}
def each(e,i):
    for q in mx:mx[q]=max(mx[q],e.reg.nlive[q])
e=make2(d,dict(ALL,**ov),rq,live=True,vis=(d.TMl[-150],d.TMl[-1]));al=run(e,each=each);print(sec,ov,'max',mx,'auto-del',sum(o.auto for q in mx for o in e.reg.objs[q]),'alerts',len(al),[v['text'] for q,v in sorted(e.reg.objs['table'][0].d['cells'].items(),key=lambda x:x[0][::-1])],flush=True)
