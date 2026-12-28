import lib,feats,numpy as np,sys
from lib import *
base=lib.data.__wrapped__;CUT={}
def data2(name):
    if name in CUT: return CUT[name]
    return D0(name)
D0=lib.data;lib.data=data2;feats.data=data2
def tf2(name,s2):
    if name not in CUT: return T0(name,s2)
    Q=lib.tf.__wrapped__(name,s2)
    if s2>sec:                      # a higher candle that is not finished at the cut does not count as closed
        end=(Q['ny'][-1]-61200)//s2*s2+61200+s2 if s2>3600 else (Q['t'][-1]//s2+1)*s2
        last=(CUT[name]['ny'] if s2>3600 else CUT[name]['t'])[-1]+60
        lastbar=(CUT[name]['t'][-1]//sec+1)*sec-CUT[name]['t'][-1]-60     # the chart candle itself is closed even when its last minutes have no trades
        if last+lastbar<end: Q={k:(v[:-1] if hasattr(v,'__len__') and not isinstance(v,str) else v) for k,v in Q.items()}
    return Q
T0=lib.tf;feats.tf=tf2
import builtins
nm,sec=sys.argv[1],int(sys.argv[2]);rng=np.random.default_rng(int(sys.argv[3]));N,X,at,A=feats.feats(nm,sec);B=T0(nm,sec);full=D0(nm);bad={};cnt=0
g=lib.tf.__wrapped__.__globals__;g['data']=data2
for q in range(int(sys.argv[4])):
    i=int(rng.integers(len(B['t'])//3,len(B['t'])-5));k=B['i1'][i]
    CUT['CUT']={a:b[:k] for a,b in full.items()}
    n2,x2,a2,A2=feats.build('CUT',sec);cnt+=1
    u=X[i];w=x2[-1]
    for j,na in enumerate(N):
        a,b=float(u[j]),float(w[j])
        if np.isnan(a)!=np.isnan(b) or (not np.isnan(a) and abs(a-b)>1e-3*max(1,abs(a))): bad.setdefault(na,[]).append((i,round(a,4),round(b,4)))
print(nm,sec,'cuts',cnt,'measurements that change',{k:(len(v),v[0]) for k,v in bad.items()} or 'none')
