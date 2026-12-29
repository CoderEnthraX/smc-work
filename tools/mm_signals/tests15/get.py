import json,subprocess,datetime as D,sys,numpy as np,time
def get(g,s,e):
    u=f"https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity={g}&start={s:%Y-%m-%dT%H:%M:%SZ}&end={e:%Y-%m-%dT%H:%M:%SZ}"
    for k in range(6):
        r=subprocess.run(['curl','-sS','-m','20',u],capture_output=True,text=True)
        try:
            x=json.loads(r.stdout)
            if isinstance(x,list):return x
        except Exception:pass
        if k==5: print(r.stdout[:200],r.stderr[:200]);sys.exit(1)
        time.sleep(3)
end=D.datetime(2026,12,29,10,0)
for g,days,n in((900,75,'15m'),(3600,400,'1h')):
    rows={};e=end
    while e>end-D.timedelta(days=days):
        s=e-D.timedelta(seconds=g*299)
        for t,l,h,o,c,v in get(g,s,e):rows[t]=(t,o,h,l,c)
        e=s;time.sleep(.12)
    a=np.array([rows[k] for k in sorted(rows)]);np.save(n+'.npy',a);print(n,len(a),D.datetime.utcfromtimestamp(a[0,0]),a[-1],'gaps',(np.diff(a[:,0])!=g).sum())
