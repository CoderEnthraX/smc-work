# the file's own Pine on the user's EURUSD candles (MT5 + HeatCharting, + 0.3 pip) at the photo moments of 30 Dec, next to the original
import sys;sys.path.insert(0,'../c21')
import eng as E9;agg,m1=E9.agg,E9.m1;import a3b;del sys.modules['eng']
for q_ in [p for p in sys.path if 'mm19' in p]:sys.path.remove(q_)
sys.modules.pop('mmrun',None)
from own22 import *
print(MM.SRC[-10:]);x0=[('plain feed',m1())]+[('OANDA lows from the photos, noise %d'%s,a3b.patched(s or None)) for s in range(0,7)];ORG={'1m':'CONT BUY 1.06219 / 1.06185 / 1.06719 from 01:15','5m':'MAIN BUY 1.06250 / 1.06185 / 1.06650 from 02:15','15m':'CONT BUY 1.06219 / 1.06185 / 1.06719 from 01:15'}
for nm,x in x0:
    print('##',nm)
    for k,m,cut in(('1m',1,'12:57'),('5m',5,'13:00'),('15m',15,'13:11')):
        y=agg(x[x.index<pd.Timestamp('2026-12-30 '+cut,tz='Asia/Kolkata')],m).iloc[-5500:];d=Data(60*m,y.index.tz_convert('UTC').as_unit('s').asi8,*[y[q].values for q in('open','high','low','close')]);e=mkenv(d,{},'eur',vis=(d.TMl[-150],d.TMl[-1]),now=d.TMl[-1]+20000,tick=.00001);run(e);g=e.g;c=e.reg.objs['table'][0].d['cells']
        print(k,cut,[c[q]['text'] for q in((0,1),(0,2),(0,3),(1,4),(2,4))],[g[q].lb.d['text'] for q in('rEn','rSl','rTp') if not isna(g[q].lb.d['x'])],'from',ist(g['rEn'].ln.d['x1']),'| ORIGINAL',ORG[k])
