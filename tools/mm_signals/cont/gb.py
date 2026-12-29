import urllib.request,json,time,datetime as D,numpy as np
o={};t=D.datetime(2015,7,20,tzinfo=D.timezone.utc);end=D.datetime(2026,12,30,tzinfo=D.timezone.utc)
while t<end:
    e=min(t+D.timedelta(days=290),end);u=f"https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=86400&start={t:%Y-%m-%dT00:00:00Z}&end={e:%Y-%m-%dT00:00:00Z}"
    for x in json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'candles'}),timeout=30)):o[x[0]]=x
    t=e;time.sleep(.2)
a=np.array([o[k] for k in sorted(o)]);np.save('btcd.npy',a);print(len(a),a[0],a[-1])
