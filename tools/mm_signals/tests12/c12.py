import sys,time,pandas as pd,numpy as np
from t1 import *; import ref as RF, cmp as C
def test(k,d,name,live=False,tick=.001,src=None):
    r=type('R',(),{})();r.o,r.h,r.l,r.c=(np.array(x) for x in(d.Ol,d.Hl,d.Ll,d.Cl));r.t=pd.to_datetime(np.array(d.Tl),unit='s',utc=True).as_unit('ns')
    p=np.r_[r.c[0],r.c[:-1]];r.tr=np.maximum(r.h,p)-np.minimum(r.l,p);w=np.arange(1,15);f=lambda x:np.r_[np.full(13,np.nan),[(x[i-13:i+1]*w).sum()/105 for i in range(13,len(x))]]
    r.atr=f(r.tr);r.s=np.r_[np.nan,np.diff(f(r.c))]
    TR.TICK=tick;lg,*_=TR.run(r,k);ST={x[0]:x for x in TR.STATE}
    # arrows: own zigzag of 120 candles
    n=len(r.c);AR=[];dd=0;e=0;cur=None;al=[]
    for i in range(n):
        if i>=119:
            u=r.h[i]>=r.h[i-119:i+1].max();v=r.l[i]<=r.l[i-119:i+1].min();nd=1 if u and not v else -1 if v and not u else dd
            if nd!=dd: dd=nd;e=i;cur=None
            elif dd==1 and r.h[i]>r.h[e] or dd==-1 and r.l[i]<r.l[e]:
                if cur: al.pop()
                e=i;cur=None
            if dd and not cur:
                q=(r.h[e] if dd==1 else r.l[e])-dd*r.atr[e-1]
                if -dd*r.s[i]>tick*1e-4 and -dd*(r.c[i]-q)>0: cur=(-dd,i,e);al.append(cur)
        AR.append(al[-8:])
    env=make(d,{},live=live,tick=tick,vis=(d.TMl[-150],d.TMl[-1]));g=env.g;bad={'arrow':0,'trade':0,'watch':0,'range':0};mx={q:0 for q in('line','label','box')};first=[]
    def each(en,i):
        G=[(s.d,s.b,s.sb) for s in g['sg']][-8:];m=min(len(G),len(AR[i]))
        if G[len(G)-m:]!=AR[i][len(AR[i])-m:] or abs(len(G)-len(AR[i]))>7: bad['arrow']+=1
        if i in ST:
            _,z,S,_,hh,ll=ST[i];m=g['mt'];q=None if isna(m) else (m.d,round(m.en,3),round(m.sl,3),round(m.tp,3),m.st,m.t*10**6)
            ok=(z is None)==(q is None) and (z is None or (z[0]==q[0] and z[4:]==q[4:] and max(abs(z[j]-q[j]) for j in(1,2,3))<.0021+tick*.51))
            if not ok:
                bad['trade']+=1
                if len(first)<2:first.append((i,z,q))
            w=g['wt'];w=None if isna(w) else (w.d,w.b)
            if w!=S: bad['watch']+=1
            if abs(g['rHi']-hh)>1e-3 or abs(g['rLo']-ll)>1e-3: bad['range']+=1
        for q in mx: mx[q]=max(mx[q],en.reg.nlive[q])
    al_=run(env,each=each);au=sum(1 for q in mx for o in env.reg.objs[q] if o.auto)
    print(name,k,'candles',n,'arrows now',len(g['sg']),'trades filled',len([x for x in lg if 'fill' in x]),'| wrong candles',bad,'| max',mx,'auto-deleted',au,'alerts',len(al_),first,flush=True)
J=[('15m',5200,0),('1h',7000,0),('4h',7000,0),('1D',5600,0),('1W',None,0),('1M',None,0),('5m',7000,0),('1m',7000,0)]
G=[('1m',60,'2026-03-02',9000,0),('5m',300,'2024-11-01',9000,0),('15m',900,'2022-03-01',9000,0),('15m',900,'2025-08-01',2200,1),('1h',3600,'2023-01-03',1800,1),('1m',60,'2025-10-01',1800,1),('3m',180,'2025-02-03',9500,0),('30m',1800,'2023-02-01',9000,0),('2h',7200,'2021-06-01',7000,0),('3h',10800,'2021-06-01',7000,0),('5m',300,'2022-09-01',1800,1),('4h',14400,'2022-03-01',1500,1)]
if __name__=='__main__':
    p=int(sys.argv[1]);t0=time.time()
    if p<8:
        k,n,l=J[p];test(k,mk(k,n),'user/long')
    else:
        k,cs,dt,n,l=G[p-8];CS[k]=cs;test(k,C.gold(cs,dt,n),'live' if l else 'gold '+dt,bool(l),.01)
    print('  secs %.0f'%(time.time()-t0))
