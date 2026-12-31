# all add-ons OFF = v2.2 (extras OFF and extras ON); BO Best / Earlier = the number typed by hand; add-on 7 = setting 11 of v2.2
from off import *
OFF=dict(nFo=False);k=int(sys.argv[1]);sec,a,n,sym=J[k];n=min(n,2600);d,_=win(sec,a,n)
if sym=='eur':
    f=lambda x:[round(.45+v*2.5e-4,5) for v in x];d=Data(sec,d.Tl,f(d.Ol),f(d.Hl),f(d.Ll),f(d.Cl))
rq=Req(cand(86400));X=dict(xTr=True,xSt=True,xTl=True,xTb=True,xMr=True,xMc=True,xOp=True,xAc=True,xEw=True,sCnt=True,xTa=True)
b=3.0 if sec<=1800 else 2.0 if sec<86400 else 1.0
def two(o1,o2,d,live,now=None,ev=1):
    es=[]
    for s,o in((V1,o1),(V2,o2)):
        ty,bb,q,tz,tk,pp,tc=SYM[sym];e=make2(d,o,rq,src=s,live=live,now=now,tick=tk,vis=(d.TMl[-150],d.TMl[-1]));y=e.g['syminfo'];y.type=ty;y.basecurrency=bb;y.currency=q;y.timezone=tz;y.ticker=tc;es.append(e)
    n=len(d.Tl);bad=al=0;F=None
    for i in range(n):
        for e in es:e.step(i,n)
        A,B_=es;al+=len(A.alerts);z=A.alerts!=B_.alerts
        if (live and i%ev==0) or i==n-1:
            p,q=snap(A)[0],snap(B_)[0];z=z or p!=q
            if z and F is None:F=[(x[:200],y[:200]) for x,y in zip(p,q) if x!=y][:1]
        bad+=z
    return bad,al,F
sh=lambda q:Data(sec,*[x[-q:] for x in(d.Tl,d.Ol,d.Hl,d.Ll,d.Cl)])
R=[]
for nm,o1,o2 in(('plain',{},OFF),('extras',X,dict(X,**OFF)),('best',dict(iBo=b),dict(OFF,nBo='Best')),('earlier',dict(iBo=min(b,2.)),dict(OFF,nBo='Earlier')),('addon7',dict(xAf=True),dict(OFF,xAf=True))):
    R.append((nm,two(o1,o2,d,False)))
    if nm in('plain','extras') and sec<86400:d2=sh(700);R.append((nm+' live',two(o1,o2,d2,True,ev=4)));R.append((nm+' open',two(o1,o2,d2,False,now=d2.TMl[-1]+sec*400)))
print(sec,sym,R,flush=True)
