# v1.8 and v1.9 candle by candle on the same data: what must be the same, and why each main trade differs
import sys
from own19 import *
from collections import Counter
NEW=mmrun_src=MM.SRC;OLD=NEW.replace('v1.9','v1.8')
def env(src,d,sym,ov,live,vis):
    import inspect
    ty,b,q,tz,tk,pp,tc=SYM[sym];e=make(d,ov,src=src,live=live,tick=tk if sym!='gold' else .001,vis=vis);y=e.g['syminfo'];y.type=ty;y.basecurrency=b;y.currency=q;y.timezone=tz;y.ticker=tc;return e
F=lambda x:None if isna(x) else x
def st(e):
    g=e.g;z=lambda q:tuple(F(getattr(q,k)) for k in('d','p','b','ok','bo','fe','t'));s=lambda a:tuple(tuple(F(v) for v in x.__dict__.values()) if hasattr(x,'__dict__') else x for x in a)
    return z(g['zN']),z(g['zJ']),[(x.b,x.sb,x.d,x.bo,x.sp,x.e,x.n) for x in g['sg']],[(x.b,x.sb,x.d) for x in g['xg']],[(x.b,x.sb,x.d) for x in g['mg']],list(g['mj']),F(g['rHi']),F(g['rLo']),g['nAll'],g['nBad'],F(g['stC'])
def tr(e):
    f=lambda m:None if isna(m) else(m.d,m.en,m.sl,m.tp,m.st,m.t,m.co);return f(e.g['mt']),f(e.g['ml'])
def draw(e,own):
    g=e.g;sk={id(g[q].ln) for q in('rEn','rSl','rTp')}|{id(g[q].lb) for q in('rEn','rSl','rTp')} if own else set();o=[]
    for k in('line','label','box'):
        for x in e.reg.objs[k]:
            if not x.dead and id(x) not in sk:
                v=str(sorted((a,str(b)) for a,b in x.d.items()));o.append((k,v))
    return sorted(o)
def cells(e,own):
    c=e.reg.objs['table'][0].d['cells'];return {q:(v['text'],v.get('tooltip')) for q,v in c.items() if not(own and q[1] in(1,2)) and q!=(0,0)}
def go(k,d,sym,live,same):
    ovA={'iCon':False};ovB={'iKeT':False,'iZon':False} if same else {};n=len(d.Tl);vis=(d.TMl[-150],d.TMl[-1]);A=env(OLD,d,sym,ovA,live,vis);B=env(NEW,d,sym,ovB,live,vis);ct=Counter();why=Counter();eq=True;ex=[]
    for i in range(n):
        A.step(i,n);B.step(i,n)
        if st(A)!=st(B):ct['swing / arrow / range']+=1
        x,y=tr(A),tr(B)
        su=lambda e:(F(e.g['suT']),F(e.g['suN']),e.g['suU']);full=(x,su(A),A.g['swA'])==(y,su(B),B.g['swA'])
        if x!=y:ct['trade differs (candles)']+=1
        if not full and eq:
            g,h=A.g,B.g;m=h['mt']
            w='zone rule' if g['swA'] and not h['swA'] and not h['swZ'] else 'same entry: trade stays' if not isna(m) and m.st==1 and abs(m.en-g['suN'])<1e-9 and h['suT']==d.TMl[i] else 'UNEXPLAINED'
            why[w]+=1
        eq=full
        if i==n-1 or live and i>n-400:
            if draw(A,not same)!=draw(B,not same):
                ct['drawings']+=1
                if not ex:a,b=draw(A,not same),draw(B,not same);ex=[z for z in a if z not in b][:2]+[z for z in b if z not in a][:2]
            p,q=cells(A,not same),cells(B,not same)
            if p!=q:
                ct['table']+=1
                if not ex:ex=[(z,p.get(z),q.get(z)) for z in set(p)|set(q) if p.get(z)!=q.get(z)][:3]
            if same and A.alerts!=B.alerts:ct['alerts']+=1
    T=lambda e:None
    print(k,sym,'candles',n,'live' if live else '','switches OFF' if same else 'defaults','|',dict(ct) or 'ALL THE SAME','|',dict(why),str(ex)[:500] if ex else '',flush=True)
def data(j):
    L=[('5m','eur'),('15m','eur'),('1m','eur'),('1h','eur'),('4h','eur')];
    if j<5:k,s=L[j];return k,eur(k,5000),s
    if j<11:k=B_[j-5];return k,btc(k,5000),'btc'
    if j<13:
        k='1m' if j==11 else '3m';a=np.load('../v19/1m.npy');x=pd.DataFrame(a[:,1:5],columns=list('ohlc'),index=pd.to_datetime(a[:,0],unit='s',utc=True))
        if j==12:x=x.resample('3min').agg(dict(o='first',h='max',l='min',c='last')).dropna()
        x=x.iloc[-6000:];return k,Data(CS[k],x.index.as_unit('s').asi8,x.o.values,x.h.values,x.l.values,x.c.values),'btc'
    k,cs,dt=[('1m',60,'2026-03-02'),('5m',300,'2024-11-01'),('15m',900,'2025-08-01'),('30m',1800,'2024-02-01'),('1h',3600,'2024-01-03'),('2h',7200,'2023-06-01'),('4h',14400,'2022-06-01')][j-13];CS[k]=cs;return k,C.gold(cs,dt,5000),'gold'
if __name__=='__main__':
    j=int(sys.argv[1]);k,d,s=data(j)
    for same in(True,False):go(k,d,s,False,same)
    cut=Data(CS[k],d.Tl[-1100:],d.Ol[-1100:],d.Hl[-1100:],d.Ll[-1100:],d.Cl[-1100:]) if j%3==0 else None
    if cut:
        for same in(True,False):go(k,cut,s,True,same)
