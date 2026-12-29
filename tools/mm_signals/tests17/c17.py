import sys,time,json,pandas as pd,numpy as np
from t1 import *; import cmp as C, ref17 as ref15
import mmrun as MM
R1=RR['1D'];D1=MM.Days(pd.DatetimeIndex(R1.t).as_unit('s').asi8,R1.h,R1.l)
CS.update({'3m':180,'30m':1800,'2h':7200,'3h':10800,'3M':7889400})
SYM=dict(gold=('cfd','XAU','USD','America/New_York',.001,1),btc=('crypto','BTC','USD','Etc/UTC',.01,1),eur=('forex','EUR','USD','America/New_York',.00001,10))
def mkenv(d,ov,sym,**kw):
    ty,b,q,tz,tk,pp=SYM[sym];env=make(d,ov,**kw);y=env.g['syminfo'];y.type=ty;y.basecurrency=b;y.currency=q;y.timezone=tz;y.ticker={'gold':'XAUUSD','btc':'BTCUSD','eur':'EURUSD'}[sym];return env
def rr(d):
    r=type('R',(),{})();r.o,r.h,r.l,r.c=(np.array(x) for x in(d.Ol,d.Hl,d.Ll,d.Cl));r.t=pd.to_datetime(np.array(d.Tl),unit='s',utc=True).as_unit('ns')
    p=np.r_[r.c[0],r.c[:-1]];r.tr=np.maximum(r.h,p)-np.minimum(r.l,p);return r
def test(k,d,name,live=False,tick=None,sym='gold',ov=None,rk=None,quiet=False,RG=None):
    ty,b,q,tz,tk,pp=SYM[sym];tick=tick or tk;ov=ov or {};rk=rk or {};r=rr(d)
    if RG is None:RG=ref15.ranges(r,k,tz)
    ST=ref15.states(r,k,tick,pp,tz=tz,RG=RG,**rk);MM.DAYS=None if k not in('1W','1M','3M') else D1
    env=mkenv(d,ov,sym,live=live,tick=tick,vis=(d.TMl[-min(150,len(d.TMl))],d.TMl[-1]));g=env.g;bad={q:0 for q in('arrow','own arrow','trade','last','armed','watch','range')};mx={q:0 for q in('line','label','box')};first=[];cnt={'filled':set(),'orders':set(),'armed':set(),'ended':0,'TP':set(),'SL':set()}
    n=len(d.Tl);lastk=n-1 if k in('1W','1M','3M') else n
    def note(nm,i,w,q):
        bad[nm]+=1
        if len(first)<4:first.append((i,nm,w,q))
    def each(en,i):
        S=ST[i]
        if i>=lastk:return
        zN,zJ=g['zN'],g['zJ']
        for z,w in((zN,S['mi']),(zJ,S['maj'])):
            if (z.d,z.b if z.d else 0,bool(z.ok))!=(w[0],w[1] if w[0] else 0,bool(w[2])):note('arrow',i,w,(z.d,z.b,z.ok));break
        x_=[(x.b,x.sb,x.d) for x in g['xg']]
        if x_!=S['xr']:note('own arrow',i,S['xr'],x_)
        if S['xr']:cnt['own']=max(cnt.get('own',0),len(S['xr']))
        for nm,w,m in(('trade',S['z'],g['mt']),('last',S['last'],g['ml'])):
            q=None if isna(m) else (m.d,m.en,m.sl,m.tp,m.st,m.t,m.co)
            ok=(w is None)==(q is None) and (w is None or (w[0]==q[0] and w[4]==q[4] and w[6]==bool(q[6]) and d.TMl[w[5]]==q[5] and max(abs(w[j]-q[j]) for j in(1,2,3))<tick*.6+1e-9))
            if not ok:note(nm,i,w,q)
        rdy=not isna(g['suT']) and not g['suX'];a=(-zJ.d,g['suN'],g['suT']) if rdy and not g['dnJ'] and isna(g['mt']) and (g['iExp']==0 or i+1-zJ.b<g['iExp']) else None;w=S['arm']
        if (w is None)!=(a is None) or (w and (w[0]!=a[0] or abs(w[1]-a[1])>tick*.6 or d.TMl[w[2]]!=a[2])):note('armed',i,w,a)
        if (-zJ.d if rdy else 0)!=S['watch']:note('watch',i,S['watch'],rdy)
        if abs(g['rHi']-S['hh'])>tick*.5 or abs(g['rLo']-S['ll'])>tick*.5:note('range',i,(S['hh'],S['ll']),(g['rHi'],g['rLo']))
        z=S['z'];l=S['last']
        if z:cnt['orders' if z[4]==0 else 'filled'].add((z[5] if z[4]==0 else z[5]))
        if z and z[6]:cnt.setdefault('ct',set()).add(z[5])
        if l:cnt['TP' if l[4]==2 else 'SL'].add(l[5])
        if S['arm']:cnt['armed'].add(S['arm'][2])
        for q in mx:mx[q]=max(mx[q],en.reg.nlive[q])
    al=run(env,each=each);au=sum(1 for q in mx for o in env.reg.objs[q] if o.auto)
    if not quiet or any(bad.values()):print(name,k,sym,'candles',n,json.dumps(ov) if ov else '','| armed',len(cnt['armed']),'orders',len(cnt['orders']),'filled',len(cnt['filled']|cnt['TP']|cnt['SL']),'TP',len(cnt['TP']),'SL',len(cnt['SL']),'CONT',len(cnt.get('ct',())),'own arrows',cnt.get('own',0),'| wrong',{a:b for a,b in bad.items() if b} or 0,'| max',mx,'auto-del',au,'alerts',len(al),first,flush=True)
    return bad,env,al
def btc(k,n=None):
    sys.path.insert(0,'../btc');w=os.getcwd();os.chdir('../btc');from sim import load;a=load(k);os.chdir(w)
    if n:a=a[-n:]
    CS[k]=CS.get(k);return Data(CS[k],a[:,0].astype(np.int64),a[:,1],a[:,2],a[:,3],a[:,4])
J=[('15m',5200),('1h',7000),('4h',7000),('1D',5600),('1W',None),('1M',None),('5m',7000),('1m',7000)]
G=[('1m',60,'2026-03-02',9000,0),('5m',300,'2024-11-01',9000,0),('15m',900,'2022-03-01',9000,0),('15m',900,'2025-08-01',2200,1),('1h',3600,'2023-01-03',1800,1),('1m',60,'2025-10-01',1800,1),('3m',180,'2025-02-03',9500,0),('30m',1800,'2023-02-01',9000,0),('2h',7200,'2021-06-01',7000,0),('3h',10800,'2021-06-01',7000,0),('5m',300,'2022-09-01',1800,1),('4h',14400,'2022-03-01',1500,1)]
B_=['15m','30m','1h','2h','3h','4h']
if __name__=='__main__':
    t0=time.time()
    for p in (int(x) for x in sys.argv[1].split(',')):
        if p<8:k,n=J[p];test(k,mk(k,n),'user/long')
        elif p<20:
            k,cs,dt,n,l=G[p-8];CS[k]=cs;test(k,C.gold(cs,dt,n),'live' if l else 'gold '+dt,bool(l),.01)
        else:k=B_[p-20];test(k,btc(k),'coinbase',sym='btc')
    print('  secs %.0f'%(time.time()-t0))
