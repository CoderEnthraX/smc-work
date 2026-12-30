# arrow rule versions on every gold arrow read from the original's pictures
import sys,os,ast,re
sys.path.insert(0,'/home/user/smc-work/tools/mm_signals/tests12')
import numpy as np,pandas as pd
from want import W
src=open('/home/user/smc-work/tools/mm_signals/tests12/base15.py').read()
from ref20 import Zig
def arrows(r,A=120,N=360,rule='old',back=0):
    n=len(r.c);w=np.arange(1,15)/105.;c=r.c
    wt=lambda j:(r.tr[j-13:j+1]*w).sum() if j>=13 else float('nan')
    sl=np.zeros(n)
    for i in range(14,n):sl[i]=np.sign(round(c[i]-c[i-14:i].mean(),9))
    out=[]
    for N_ in(A,N):
        z=Zig(N_,min(N_-1,n//3));L=[]
        for i in range(n):
            k=z.step(r,i,wt)
            if k==1 and L and L[-1][3]==z.d and L[-1][4]=='live':L[-1][4]='gone'
            if k:e=i;met=False;
            if not z.d:continue
            s=-z.d
            if k and back:met=any(sl[max(0,i-back):i]==-s)
            if sl[i]==-s:met=True
            if not z.arrow and i>=15 and s*(c[i]-z.bo)>0 and sl[i]==s:
                turn=sl[i-1]!=s
                if rule=='old' or rule=='met' and met or rule=='turn' and turn:z.arrow=True;L.append([s,i,z.e,z.d,'live'])
        out.append(L)
    return out
if __name__=='__main__':
    RR={k:type('R',(),v[0])() for k,v in pd.read_pickle('../fit/rr2.pkl').items()}
    ns={};m=re.search(r'^S15\s*=',src,re.M);print(bool(m));
    exec(src[m.start():].split('\nif __name__')[0].split('\ndef ')[0],ns) if m else None
    S15=ns.get('S15')
    for rule,back in(('old',0),('met',0),('met',1),('met',3),('turn',0)):
        tot=ok=0;ms=[]
        for k in('15m','1h','4h','1D','1W','1M'):
            r=RR[k];t=r.t.tz_convert('Asia/Kolkata').tz_localize(None)
            if k=='15m':a,w=pd.Timestamp('2026-11-16 08:00'),[(s,pd.Timestamp(x)) for s,x in S15]
            else:a=pd.Timestamp(W[k][0]);w=[(s,pd.Timestamp(x)) for s,x,_ in W[k][2]]
            o=arrows(r,rule=rule,back=back);v=sorted({(t[i],s) for L in o for s,i,e,d,q in L if q=='live' and t[i]>=a})
            if k=='1D':v=[x for x in v if x[0].year<2023 or x[0]>pd.Timestamp('2025-12-10')]
            for s,x in w:
                h=[y for y in v if y[1]==s and abs(y[0]-x)<=pd.Timedelta(hours=1)];tot+=1;ok+=bool(h)
                if h:v.remove(h[0])
                else:ms.append(('missing',k,s,str(x)))
            ms+=[('extra',k,int(s),str(x)) for x,s in v]
        print(rule,back,ok,'of',tot,ms)
