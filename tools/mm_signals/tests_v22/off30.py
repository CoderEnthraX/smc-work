# all OFF = v1.10: every drawing, table cell and alert after every candle; closed history, every candle live, open last candle
from run2 import *
from c20 import SYM
V1=V2.replace('v2.2','v1.12')
def snap(e):
    R=[]
    for k in('line','label','box','table'):
        for o in e.reg.objs[k]:
            if not o.dead:R.append((k,repr(sorted((a,b) for a,b in o.d.items() if a not in('cells','rows'))) if k!='table' else repr([(q,sorted(v.items(),key=str)) for q,v in sorted(o.d['cells'].items())])))
    return [x[1].replace('v2.2','v1.12') for x in R],[x[0] for x in R]
def pair(d,sym,ov=None,live=False,now=None,every=1):
    es=[]
    for src in(V1,V2):
        ty,b,q,tz,tk,pp,tc=SYM[sym];e=make2(d,dict(ov or {},iCoX=30.),src=src,live=live,now=now,tick=tk,vis=(d.TMl[-150],d.TMl[-1]));y=e.g['syminfo'];y.type=ty;y.basecurrency=b;y.currency=q;y.timezone=tz;y.ticker=tc;es.append(e)
    n=len(d.Tl);bad=0;al=0;first=None
    for i in range(n):
        for e in es:e.step(i,n)
        a,b=es;al+=len(a.alerts)
        z=a.alerts!=b.alerts
        if (live and i%every==0) or i==n-1:
            z=z or snap(a)[0]!=snap(b)[0]
            if z and first is None:
                first=[(x[:300],y[:300]) for x,y in zip(snap(a)[0],snap(b)[0]) if x!=y][:1]
        bad+=bool(z)
    return bad,al,first
J=[(60,'2024-05-06',4000,'gold'),(300,'2025-03-03',4000,'gold'),(900,'2023-02-01',4000,'gold'),(3600,'2023-01-02',4000,'gold'),(14400,'2022-01-03',4000,'gold'),(300,'2024-06-03',4000,'eur'),(900,'2024-06-03',4000,'eur'),(3600,'2022-06-03',4000,'eur'),(86400,'2021-02-01',1400,'gold')]
if __name__=='__main__':
    for j in map(int,sys.argv[1].split(',')):
        sec,a,n,sym=J[j];d,_=win(sec,a,n)
        if sym=='eur':
            f=lambda x:[round(.45+v*2.5e-4,5) for v in x];d=Data(sec,d.Tl,f(d.Ol),f(d.Hl),f(d.Ll),f(d.Cl))
        o=dict(iCmp=True) if j%3==1 else dict(sBad=True,sCnt=True) if j%3==2 else {}
        r1=pair(d,sym,o);d2=Data(sec,*[x[-1300:] for x in(d.Tl,d.Ol,d.Hl,d.Ll,d.Cl)]);r2=pair(d2,sym,o,live=True,every=3) if sec<86400 else (0,0,0)
        op=0
        for m in range(6):
            q=2000-m*101 if sec<86400 else 1300-m*41;d3=Data(sec,*[x[:q] for x in(d.Tl,d.Ol,d.Hl,d.Ll,d.Cl)]);op+=pair(d3,sym,o,now=d3.TMl[-1]+sec*400)[0]
        print(sec,sym,o,'history differences',r1,'| live',r2,'| open candle',op,flush=True)
