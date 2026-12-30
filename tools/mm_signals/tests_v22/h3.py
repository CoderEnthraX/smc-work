# 3h EURUSD, 30 Dec 2026: candle 18:30 IST as on the user's pictures (low 1.05959, next open 1.06189)
import sys;sys.argv=['x','']
exec(open('st32.py').read().split("if __name__")[0])
q=agg(a3b.patched(1),180).iloc[-NB[180]:].copy();ix=q.index;print('last candles');print(q.tail(4)[['open','high','low','close']])
t=pd.Timestamp('2026-12-30 18:30',tz='Asia/Kolkata').tz_convert(ix.tz);u=t+pd.Timedelta(hours=3);cl=['open','high','low','close']
q=q[q.index<=t][cl].copy();o=q.loc[t,'open'];q.loc[t]=[o,max(q.loc[t,'high'],1.0628,o),1.05959,1.06189];q.loc[u]=[1.06189,1.06197,1.05952,1.06025]
for src in sys.modules['own22'].MM.SRC,:
  for L in(25,26,26.5,30,50):
    CS['3h']=10800;d=Data(10800,q.index.tz_convert('UTC').as_unit('s').asi8,*[q[x].values for x in cl])
    ex=[] if len(q)>420 else [('ta.highest(high, iMaj)','ta.highest(high, math.min(iMaj, bar_index + 1))'),('ta.lowest(low, iMaj)','ta.lowest(low, math.min(iMaj, bar_index + 1))'),('bar_index < iMaj - 1 ? 0 : f_zz','bar_index < 200 ? 0 : f_zz')]
    e=mkenv(d,{'iCoX':float(L)},'eur',tick=.00001,vis=(d.TMl[-150],d.TMl[-1]),extra=ex);run(e);m=e.g['mt'];c=e.reg.objs['table'][0].d['cells'][(0,1)]
    print('limit',L,'|',c['text'],'|',None if isna(m) else ('%.5f %.5f %.5f'%(m.en,m.sl,m.tp),bool(m.co)))
