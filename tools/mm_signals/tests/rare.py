import sys, io, contextlib, mmrun
import cmp as C, last as LA, plant as PT
from mmrun import *; from ref import ref
p=int(sys.argv[1]); PX=dict(PT.PL)
if p==0:                                   # window off by one: many more candles
    for ex in ([],PX['Minor window one candle longer']):
        mmrun.EXTRA[:]=ex
        for cs,dt,n in ((900,'2021-01-04',26000),(60,'2025-02-03',26000)): C.check(C.gold(cs,dt,n),{},False,name='planted' if ex else 'original')
else:
    D=C.gold(900,'2023-06-01',26000) if p==1 else C.gold(900,'2025-01-06',26000)
    H=np.array(D.Hl);L=np.array(D.Ll);T=np.array(D.Tl); rnd=np.random.default_rng(p); ends=[]
    # candles that make a new week high / low
    for i in range(5300,len(T)):
        j=min(int(np.searchsorted(T,T[i]-7*86400,'left')),i-199)
        if H[i]>H[j:i].max() or L[i]<L[j:i].min(): ends.append(i)
    ends=sorted(rnd.choice(ends,30,replace=False).tolist()); hits=[]
    # candles that reach the target of the main trade (seen from a 5,000 candle chart)
    for e in range(5400,len(T),900):
        d=C.Data(900,D.Tl[e-4999:e+1],D.Ol[e-4999:e+1],D.Hl[e-4999:e+1],D.Ll[e-4999:e+1],D.Cl[e-4999:e+1])
        for a in ref(d,tol=1e-6)[1][0][-1:]:
            dr,b,sb,sp,bo=a; h,l=np.array(d.Hl),np.array(d.Ll); t=np.array(d.Tl); j=min(int(np.searchsorted(t,t[b]-7*86400,'left')),max(b-199,0)); hh,ll=h[j:b+1].max(),l[j:b+1].min(); tp=ll+(hh-ll)*.625 if dr==1 else hh-(hh-ll)*.625
            k=np.flatnonzero(h[b+1:]>=tp if dr==1 else l[b+1:]<=tp)
            if len(k): hits.append(e-4999+b+1+int(k[0]))
    hits=sorted(set(hits))[:20]
    for nm,ex in (('original',[]),('open candle left out',PX['open candle left out of the range']),('target on the open candle',PX['target hit not seen on the open candle'])):
        mmrun.EXTRA[:]=ex; w=[0,0]; first=None
        for q,E_ in enumerate((ends,hits)):
            for e in E_:
                er=LA.check1(D,int(e),5000,0.01,np.random.default_rng(int(e)),full=True)[0]
                w[q]+=bool(er); first=first or er
        print(nm,'| new week high / low moments',len(ends),'wrong',w[0],'| target moments',len(hits),'wrong',w[1],str(first)[:200],flush=True)
