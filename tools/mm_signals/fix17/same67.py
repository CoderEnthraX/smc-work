# EURUSD: v1.6 rules vs v1.7 rules on the user's MT5 candles - where do they differ?
import sys,os
from base import *
sys.path.insert(0,S+'/fix17');import ref17 as R
day=sys.modules.get('day90');os.chdir(S+'/eu');sys.path.append(S+'/eu')
import c as C
if day:sys.modules['day90']=day
import f as F
for k in('1m','5m','15m','30m','1h','4h'):
    r=C.load('m1.csv') if k=='1m' else C.load('m5.csv') if k=='5m' else F.agg({'15m':'15min','30m':'30min','1h':'1h','4h':'4h'}[k],'1h' if k=='4h' else None)
    n=9000;r=types.SimpleNamespace(**{q:getattr(r,q)[-n:] for q in('t','o','h','l','c','tr')})
    G=R.ranges(r,k,'America/New_York');J=119 if k=='4h' else None
    R.__dict__.update(D30=1,AGE='swing',RX2=2);a=R.states(r,k,1e-5,10,RG=G,J0=J)
    R.__dict__.update(D30=1,AGE='born',RX2=1);b=R.states(r,k,1e-5,10,RG=G,J0=J)
    d=[i for i in range(len(a)) if a[i]['z']!=b[i]['z']];t=pd.Timestamp('2026-12-28 18:30',tz='UTC')
    print(k,'candles',len(a),'different',len(d),'| on 29 Dec IST',sum(r.t[i]>=t for i in d),'of',int((r.t>=t).sum()),'| last different',ist(r.t[d[-1]]) if d else '-','| now',a[-1]['z'] and a[-1]['z'][:5],b[-1]['z'] and b[-1]['z'][:5],'| last trade same',a[-1]['last']==b[-1]['last'])
