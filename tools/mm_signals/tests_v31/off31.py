# v3.1 with the 4 new add-ons OFF = v3.0 (everything after every candle); signs ON = v3.0 + only new labels
import off as F
from run2 import *
from off import win,J,SYM
V30=V2.replace('v3.1','v3.0');N=lambda s:s.replace('v3.1','v3.0')
def snap(e,sign=False):
    R=[]
    for k in('line','label','box','table'):
        for o in e.reg.objs[k]:
            if o.dead:continue
            if sign and k=='label' and any(w in str(o.d.get('text')) for w in('STRONG','VOLUME','BOTH')):continue
            R.append(N(repr(sorted((a,b) for a,b in o.d.items() if a not in('cells','rows'))) if k!='table' else repr([(q,sorted(v.items(),key=str)) for q,v in sorted(o.d['cells'].items())])))
    return R
def two(o1,o2,d,rq,sym,live=False,now=None,ev=1,sign=False):
    es=[]
    for s,o in((V30,o1),(V2,o2)):
        ty,bb,q,tz,tk,pp,tc=SYM[sym];e=make2(d,o,rq,src=s,live=live,now=now,tick=tk,vis=(d.TMl[-150],d.TMl[-1]));y=e.g['syminfo'];y.type=ty;y.basecurrency=bb;y.currency=q;y.timezone=tz;y.ticker=tc;es.append(e)
    n=len(d.Tl);bad=al=0;W=None
    for i in range(n):
        for e in es:e.step(i,n)
        A,B_=es;al+=len(A.alerts);z=A.alerts!=B_.alerts
        if (live and i%ev==0) or i==n-1:
            p,q=snap(A),snap(B_,sign);z=z or p!=q
            if z and W is None:W=[(x[:200],y[:200]) for x,y in zip(p,q) if x!=y][:1]
        bad+=bool(z)
    return bad,al,W
if __name__=='__main__':
    k=int(sys.argv[1]);sec,a,n,sym=J[k];n=min(n,2200);d,_=win(sec,a,n);rs=np.random.default_rng(k)
    if sym=='eur':
        f=lambda x:[round(.45+v*2.5e-4,5) for v in x];d=Data(sec,d.Tl,f(d.Ol),f(d.Hl),f(d.Ll),f(d.Cl))
    vol=lambda q:np.exp(rs.normal(6,.5,q));d=Data(sec,d.Tl,d.Ol,d.Hl,d.Ll,d.Cl,vol(len(d.Tl)));cut=lambda q:Data(sec,*[x[-q:] for x in(d.Tl,d.Ol,d.Hl,d.Ll,d.Cl,d.Vl)])
    rq=Req(cand(86400));X=dict(xTr=True,xSt=True,xTl=True,xTb=True,xMr=True,xMc=True,xOp=True,xAc=True,xEw=True,sCnt=True,xTa=True,nLi=True,nSc=True,nAl=True,nMt=True);P0=dict(nFo=False,nAg=False);P1=dict(nFo=True,nAg=True);S=dict(pSt=True,pBa=True,pVs=True);R=[];e=sec*400
    R.append(('off',two(P0,{},d,rq,sym)));R.append(('v3.0 start',two({},P1,d,rq,sym)));R.append(('extras',two(dict(X,**P1),dict(X,**P1),d,rq,sym)))
    R.append(('best+trend',two(dict(P0,nBo='Best',xAf=True),dict(nBo='Best',xAf=True),d,rq,sym)));R.append(('signs add only',two(dict(X,**P1),dict(X,**P1,**S),d,rq,sym,sign=True)))
    if sec<86400:
        q=cut(700);R.append(('live',two(P0,{},q,rq,sym,True,ev=4)));R.append(('open',two(dict(X,**P1),dict(X,**P1),q,rq,sym,now=q.TMl[-1]+e)));R.append(('open signs',two(P0,S,q,rq,sym,now=q.TMl[-1]+e,sign=True)))
    print(sec,sym,R,flush=True)
