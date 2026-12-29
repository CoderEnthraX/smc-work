import numpy as np, pandas as pd
R='/home/user/smc-work/'
d=np.load(R+'tools/data/gold_m1_utc.npz')
a=pd.DataFrame({k:d[k]/100 for k in 'hl'},index=pd.to_datetime(d['t'],unit='s',utc=True))
a=a.resample('15min').agg({'h':'max','l':'min'}).dropna()
c=pd.read_csv('/root/.claude/uploads/eb6486b2-7cf2-5248-a237-c428eec1f5b4/11d7eed7-OANDA_XAUUSD__15_1.csv')
c.index=pd.to_datetime(c.time,utc=True); c=c.rename(columns={'high':'h','low':'l'})[['h','l']]
a=pd.concat([a[a.index<c.index[0]],c]); a.index=a.index.tz_convert('America/New_York')
def tf(x):
    b=a.copy(); i=b.index.tz_localize(None)+pd.Timedelta(hours=7)   # day starts 17:00 NY
    k=i.floor(x); g=b.groupby(k).agg({'h':'max','l':'min'}); g.index=g.index-pd.Timedelta(hours=7); return g
S={'1h':[('L','2026-07-17',0),('H','2026-07-06',0),('H','2026-07-22',0),('L','2026-07-29',0),('H','2026-08-25',1),('L','2026-10-07',0),('H','2026-10-11',0),('L','2026-11-01',0),('H','2026-11-10',0),('L','2026-11-25',1),('H','2026-12-10',1),('L','2026-12-22',1)],
'4h':[('H','2025-04-22',0),('L','2025-05-15',0),('H','2025-06-16',0),('L','2025-06-30',0),('H','2025-07-23',0),('L','2025-07-31',0),('H','2026-01-29',1),('L','2026-03-23',0),('H','2026-04-17',0),('L','2026-06-30',1),('H','2026-08-25',1),('L','2026-11-25',1)],
'1D':[('H','2022-03-08',0),('L','2022-09-28',1),('H','2026-01-29',1),('L','2026-11-25',0)]}
for t in S:
    g=tf(t)
    print(t)
    for s,day,star in S[t]:
        D=pd.Timestamp(day); w=g[(g.index>=D-pd.Timedelta(days=2.2))&(g.index<D+pd.Timedelta(days=1.2))]
        T=w.h.idxmax() if s=='H' else w.l.idxmin(); i=g.index.get_loc(T)
        v=g.h.values if s=='H' else g.l.values
        p=v[:i]; j=np.nonzero(p>v[i] if s=='H' else p<v[i])[0]
        print('  ',s,T,round(v[i],2),'STAR' if star else 'dot ','candles back to a more extreme:',i-j[-1] if len(j) else 'none in data (%d)'%i, g.index[j[-1]] if len(j) else '')
