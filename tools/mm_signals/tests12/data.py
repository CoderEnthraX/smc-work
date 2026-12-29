import numpy as np, pandas as pd, os
R='/home/user/smc-work/'; U='/root/.claude/uploads/eb6486b2-7cf2-5248-a237-c428eec1f5b4/'
def csv(f):
    c=pd.read_csv(U+f); c.index=pd.to_datetime(c.time,utc=True).astype('datetime64[ns, UTC]')
    c=c.rename(columns=dict(open='o',high='h',low='l',close='c'))[['o','h','l','c']]; return c
def agg(b,x):
    n=b.index.tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=7)
    if x=='1W': k=(n.normalize()-pd.to_timedelta(n.dayofweek,unit='D'))
    elif x=='1M': k=n.to_period('M').to_timestamp()
    else: k=n.floor(x)
    if x in('1W','1M','1D'): pass
    g=b.assign(u=b.index).groupby(k).agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'),u=('u','first'))
    return g[g.index.dayofweek<5] if x not in('1W','1M') else g
C='cache.pkl'
if os.path.exists(C): BASE=pd.read_pickle(C)
else:
    d=np.load(R+'tools/data/gold_m1_utc.npz'); f=pd.DataFrame({k:d[k]/100 for k in 'ohlc'},index=pd.to_datetime(d['t'],unit='s',utc=True).astype('datetime64[ns, UTC]'))
    m15=csv('11d7eed7-OANDA_XAUUSD__15_1.csv')
    X=pd.read_pickle('../gk/px.pkl'); X.index=pd.to_datetime(X.t).dt.tz_localize('Asia/Kolkata').dt.tz_convert('UTC').astype('datetime64[ns, UTC]'); X=X[X.index>m15.index[-1]][['o','h','l','c']]
    X['o']=X.o.fillna(X.c.shift()); m15=pd.concat([m15,X.dropna()]); q=pd.Timestamp('2026-12-23 15:15',tz='UTC'); m15.loc[q,'l']=max(m15.loc[q,'l'],3567.94)
    m5=csv('934e1ae7-OANDA_XAUUSD__5.csv'); m1=csv('6180886f-OANDA_XAUUSD__1.csv')
    x=np.load('../acc/ej/XK.npz'); old=pd.DataFrame({k:x[k] for k in 'ohlc'},index=pd.to_datetime(x['t'],unit='s'))
    BASE=dict(f=f,m15=m15,m5=m5,m1=m1,old=old); pd.to_pickle(BASE,C)
if __name__=='__main__':
    for k,v in BASE.items(): print(k,len(v),v.index[0],v.index[-1])
    o=BASE['old']; f=BASE['f']; print(BASE['m15'].tail(3))
    # clock of the old file
    a=f['h'].resample('15min').max().dropna(); a.index=a.index.tz_localize(None)
    for w in (('2023-01-09','2023-01-20'),('2023-07-10','2023-07-20')):
        q=o[w[0]:w[1]].h
        for s in range(-5,6):
            z=q.copy(); z.index=z.index+pd.Timedelta(hours=s); j=z.to_frame('a').join(a.rename('b'),how='inner'); print(w[0],s,round((j.a-j.b).abs().median(),3),end=' | ')
        print()
