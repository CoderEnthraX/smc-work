from own19 import *
a=pd.read_csv('/root/.claude/uploads/eb6486b2-7cf2-5248-a237-c428eec1f5b4/eb162bad-HeatCharting_CF_EURUSD_1m.csv');a.index=pd.to_datetime(a.time,utc=True).dt.tz_convert('Asia/Kolkata');a=a[['open','high','low','close']]+float(sys.argv[1])*1e-5
m=int(sys.argv[2]);k=f'{m}m'
y=a[a.index<=pd.Timestamp('2026-12-30 12:24',tz='Asia/Kolkata')].resample(f'{m}min').agg(dict(open='first',high='max',low='min',close='last')).dropna().iloc[-4000:]
d=Data(60*m,y.index.tz_convert('UTC').as_unit('s').asi8,*[y[q].values for q in y.columns]);n=len(y)
e=mkenv(d,{},'eur',vis=(d.TMl[-150],d.TMl[-1]),now=d.TMl[-1]+48000,tick=.00001);old=None
isna=lambda v:isinstance(v,float) and v!=v
G=e.g if hasattr(e,'g') else None
for i in range(n):
    e.step(i,n)
    if i<n-170:continue
    g=e.g;mt=g['mt'];z=g.get('zJ')
    s=None if isna(mt) or mt is None else [round(float(getattr(mt,q)),5) for q in('d','en','sl','st')]
    st=(s,'number',g.get('suN'),'armed',g.get('swA'),'zone',g.get('swZ'),'star',getattr(z,'p',None) if z is not None else None)
    if str(st)!=old:print(y.index[i].strftime('%d %H:%M'),y.iloc[i].round(5).tolist(),*st);old=str(st)
