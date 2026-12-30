import requests,pandas as pd,numpy as np,sys,concurrent.futures as F
def get(p,s,e,g=3600):
    out=[];t=pd.Timestamp(s,tz='UTC');E=pd.Timestamp(e,tz='UTC');st=pd.Timedelta(seconds=g*300);L=[]
    while t<E:L.append(t);t+=st
    def one(t):
        for _ in range(6):
            r=requests.get(f'https://api.exchange.coinbase.com/products/{p}/candles',params=dict(granularity=g,start=t.isoformat(),end=(t+st-pd.Timedelta(seconds=g)).isoformat()),timeout=20)
            if r.status_code==200:return r.json()
            import time;time.sleep(1)
        return []
    with F.ThreadPoolExecutor(4) as x:
        for j in x.map(one,L):out+=j
    d=pd.DataFrame(out,columns=['t','low','high','open','close','v']).drop_duplicates('t').sort_values('t');d.index=pd.to_datetime(d.t,unit='s',utc=True);return d
P=[x['id'] for x in requests.get('https://api.exchange.coinbase.com/products',timeout=20).json() if 'EUR' in x['id'] and any(k in x['id'] for k in('USD','EURC'))];print(P)
for p in sys.argv[1:]:
    d=get(p,'2022-06-01','2026-12-30');d.to_pickle(p+'.pk');print(p,len(d),d.index.min(),d.index.max(),d.close.iloc[-1] if len(d) else '')
