import sys,pandas as pd,numpy as np
sys.path.insert(0,'../fit')
from mmrun import *
import trade as TR
RR={k:type('R',(),v[0])() for k,v in pd.read_pickle('../fit/rr2.pkl').items()}
CS={'1m':60,'5m':300,'15m':900,'1h':3600,'4h':14400,'1D':86400,'1W':604800,'1M':2629800}
def mk(k,n=None,a=None,b=None):
    r=RR[k];m=np.ones(len(r.c),bool)
    s=slice(a,b) if a is not None or b is not None else slice(-n if n else None,None)
    t=(r.t.asi8//10**9 if r.t.unit=='ns' else r.t.asi8)[s]
    return Data(CS[k],t,r.o[s],r.h[s],r.l[s],r.c[s])
if __name__=='__main__':
    k=sys.argv[1];d=mk(k,5200);env=make(d,{},vis=(d.TMl[-150],d.TMl[-1]),now=d.TMl[-1]+30000 if CS[k]>60 else d.TMl[-1]+20000)
    al=run(env);g=env.g;I=lambda ms:str(pd.Timestamp(ms,unit='ms',tz='UTC').tz_convert('Asia/Kolkata'))[2:16]
    print(k,'arrows',[('B' if s.d==1 else 'S')+I(s.t)+('*' if (s.sb in g['mj'] or s.sb==g['zJ'].b) else '') for s in g['sg'][-13:]])
    for (c,r),v in sorted(env.reg.objs['table'][0].d['cells'].items(),key=lambda x:(x[0][1],x[0][0])):print('  ',(c,r),repr(v['text']),'|',repr(v['tooltip'])[:170])
    for o in env.reg.objs['label']:
        if not o.dead and o.d['style'] in('left','right') and not isna(o.d['x']):print('   ',o.d['text'],round(o.d['y'],2))
