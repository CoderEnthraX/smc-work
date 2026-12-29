import pandas as pd,numpy as np
d=pd.read_pickle('/tmp/claude-0/s/626716654269/scratchpad/fit/rr2.pkl')['1D'];d=d[0] if isinstance(d,(tuple,list)) else d
_t=pd.DatetimeIndex(d['t']);_n=_t.tz_convert('America/New_York').tz_localize(None)
_c=pd.DatetimeIndex((_n+pd.Timedelta(hours=8)).normalize()+pd.Timedelta(hours=17)).tz_localize('America/New_York').tz_convert('UTC')
T=np.asarray(_t.as_unit('ns').asi8);C=np.asarray(_c.as_unit('ns').asi8);H=np.asarray(d['h']);L=np.asarray(d['l']);M={}
def w90(t,k):
    n=t.tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=8);n=n.normalize()
    if k=='1W':n=n-pd.Timedelta(days=n.dayofweek)+pd.Timedelta(days=4)
    elif k=='1M':n=n+pd.offsets.MonthEnd(0)
    elif k=='3M':n=n+pd.offsets.QuarterEnd(0)
    e=(n+pd.Timedelta(hours=17)).tz_localize('America/New_York').value
    if e not in M:
        m=(C<=e)&(T>=e-90*86400*10**9);M[e]=(H[m].max(),L[m].min())
    return M[e]
