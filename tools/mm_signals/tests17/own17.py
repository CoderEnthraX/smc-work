import sys,os
B='/tmp/claude-0/s/626716654269/scratchpad/';sys.path.insert(0,B+'mm17');k=sys.argv[1]
import c17 as T
day=sys.modules.get('day90');os.chdir(B+'eu');sys.path.append(B+'eu')
import c as C
if day:sys.modules['day90']=day
import f as F
CS={'1m':60,'5m':300,'15m':900,'30m':1800,'1h':3600,'4h':14400}
r=C.load('m1.csv') if k=='1m' else C.load('m5.csv') if k=='5m' else F.agg({'15m':'15min','30m':'30min','1h':'1h','4h':'4h'}[k],'1h' if k=='4h' else None)
T.CS[k]=CS[k];os.chdir(B+'mm17');n={'1m':6000,'5m':6000}.get(k,6000)
d=T.Data(CS[k],r.t.as_unit('s').asi8[-n:],r.o[-n:],r.h[-n:],r.l[-n:],r.c[-n:])
X=dict(ov=dict(iCon=True),rk=dict(cont=(7,.3,50))) if len(sys.argv)>2 else {}
bad,env,al=T.test(k,d,'EURUSD XM +0.5 pip',sym='eur',**X);g=env.g
if k in('1m','5m'):print(k,'arrows',[(('B' if s.d>0 else 'S')+('*' if s.sb==g['zJ'].b or s.sb in g['mj'] else ''),T.pd.Timestamp(s.t,unit='ms',tz='UTC').tz_convert('Asia/Kolkata').strftime('%d %H:%M')) for s in g['sg']][-12:])
