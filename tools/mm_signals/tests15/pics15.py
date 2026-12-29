import sys;from c15 import *
import mmrun as MM;R1=RR["1D"];MM.DAYS=MM.Days(pd.DatetimeIndex(R1.t).as_unit("s").asi8,R1.h,R1.l)
from want import W;from base15 import S15
IST=lambda ms:pd.Timestamp(ms,unit='ms',tz='UTC').tz_convert('Asia/Kolkata').tz_localize(None)
ex=0;tot=0
for k in('15m','1h','4h','1D','1W','1M'):
    d=mk(k,7000);env=make(d,{'iKeep':150},vis=(d.TMl[-150],d.TMl[-1]));run(env);g=env.g
    if k=='15m': w=[(s,pd.Timestamp(t),int(t in('2026-11-25T22:15:00','2026-12-10T05:45:00','2026-12-22T19:15:00'))) for s,t in S15];a,b=pd.Timestamp('2026-11-16 08:00'),pd.Timestamp('2026-12-30')
    else: a,b,w=W[k];a,b=pd.Timestamp(a),pd.Timestamp('2026-12-30');w=[(s,pd.Timestamp(t),x) for s,t,x in w]
    v=[(s.d,IST(s.t),int(s.sb in g['mj'] or s.sb==g['zJ'].b)) for s in g['sg'] if a<=IST(s.t)<=b]
    if k=='1D': v=[x for x in v if x[1].year<2023 or x[1]>pd.Timestamp('2025-12-10')]
    ok=sum(x[0]==y[0] and x[2]==y[2] and abs(x[1]-y[1])<=pd.Timedelta(hours=1) for x,y in zip(v,w));tot+=len(w);ex+=ok
    m=g['mt'] if not isna(g['mt']) else g['ml'];print(k,'arrows + stars right',ok,'of',len(w),'ours in the same time',len(v),[(str(x[1]),str(y[1])) for x,y in zip(v,w) if abs(x[1]-y[1])>pd.Timedelta(hours=1)],'trade',(m.d,m.en,m.sl,m.tp,['waiting','active','TP','SL'][m.st]) if not isna(m) else None)
print('total',ex,'of',tot)
