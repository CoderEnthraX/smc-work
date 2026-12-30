import srch3,inspect
s=inspect.getsource(srch3.run2).replace('same=0):','same=0,near=None,nl=None,pos=0):',1)
s=s.replace("and i>=free and i-e>=age and s and","and i>=free and i-e>=age and s and (near is None or abs((lo-l[e]) if s==1 else (h[e]-hi))<=near*r.at[i]) and (nl is None or (lo<=l[i-nl:i].min() if s==1 else hi>=h[i-nl:i].max())) and")
assert 'near*r.at' in s and 'near=None' in s
ns=srch3.__dict__;exec(s,ns)
import n4,n3
from n3 import *
import pandas as pd
_r=ns['run2']
def run2(r,i0,**q):
    if not hasattr(r,'at'):r.at=pd.Series(r.tr).rolling(14).mean().values
    return _r(r,i0,**q)
n3.run2=run2
L=[('near',v) for v in(0.05,.35,.7,1.5)]+[('nl',v) for v in(2,3,5,8,12)]
n3.OPT[:]=[('v1.9',dict(part=-99,rep=1)),('K7 KC7 RA0 age0',dict(K=7,KC=7,RA=0))]+[('K%d KC%d age%d %s%s'%(k,kc,ag,a,v),{**dict(K=k,KC=kc,RA=0,age=ag),a:v}) for k in(1,4,6,7,8,9,10,12,14) for kc in(1,3,5,6,7,8,9) for ag in(0,1) for a,v in L]
if __name__=='__main__':
    import time;t=time.time();table(seeds=8);print(len(n3.OPT),round(time.time()-t))
