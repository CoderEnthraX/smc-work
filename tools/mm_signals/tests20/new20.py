# today's Bitcoin pictures: the file's own Pine at the second of the picture
from own20 import *
a=np.load('../v19/1m.npy');x=pd.DataFrame(a[:,1:5],columns=list('ohlc'),index=pd.to_datetime(a[:,0],unit='s',utc=True))
for k,m,t in(('1m',1,'12:20'),('1m',1,'12:21'),('3m',3,'12:21')):
    y=x[x.index<=pd.Timestamp('2026-12-30 12:21' if t!='12:20' else '2026-12-30 12:20',tz='Asia/Kolkata')]
    if m>1:y=y.resample('3min').agg(dict(o='first',h='max',l='min',c='last')).dropna()
    y=y.iloc[-6000:];CS['3m']=180;d=Data(60*m,y.index.as_unit('s').asi8,*[y[q].values for q in 'ohlc']);e=mkenv(d,{},'btc',vis=(d.TMl[-150],d.TMl[-1]),now=d.TMl[-1]+48000,tick=.01);run(e);c=e.reg.objs['table'][0].d['cells'];print(k,t,[c[q]['text'] for q in((0,1),(0,2),(0,3),(1,4),(2,4))],c[(0,1)]['tooltip'].split('\n')[-1])
