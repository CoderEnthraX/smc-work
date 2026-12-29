import json,subprocess,datetime as D,sys,numpy as np,time
from concurrent.futures import ThreadPoolExecutor
def get(a):
    g,s,e=a
    u=f"https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity={g}&start={s:%Y-%m-%dT%H:%M:%SZ}&end={e:%Y-%m-%dT%H:%M:%SZ}"
    for k in range(8):
        r=subprocess.run(['curl','-sS','-m','20',u],capture_output=True,text=True)
        try:
            x=json.loads(r.stdout)
            if isinstance(x,list):return x
        except Exception:pass
        time.sleep(1.5)
    print('FAIL',r.stdout[:200],r.stderr[:200]);sys.exit(1)
end=D.datetime(2026,12,29,14,45)
for g,days,n in((60,25,'1m'),(3600,900,'1h')):
    J=[];e=end
    while e>end-D.timedelta(days=days):
        s=e-D.timedelta(seconds=g*299);J.append((g,s,e));e=s
    rows={}
    with ThreadPoolExecutor(4) as p:
        for x in p.map(get,J):
            for t,l,h,o,c,v in x:rows[t]=(t,o,h,l,c)
    a=np.array([rows[k] for k in sorted(rows)]);np.save(n+'.npy',a);print(n,len(a),D.datetime.utcfromtimestamp(a[0,0]),a[-1],'gaps',(np.diff(a[:,0])!=g).sum())
