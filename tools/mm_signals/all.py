import numpy as np, pandas as pd
from base import d
X=pd.read_pickle('px.pkl'); t0=pd.to_datetime(d.time).dt.tz_localize(None)
Y=X[X.t>t0.iloc[-1]]
t=np.r_[t0.values.astype('datetime64[s]'),Y.t.values.astype('datetime64[s]')]
o=np.r_[d.open.values,Y.o.values];h=np.r_[d.high.values,Y.h.values];l=np.r_[d.low.values,Y.l.values];c=np.r_[d.close.values,Y.c.values]
o=np.where(np.isnan(o),pd.Series(c).shift(1).values,o)
def at(s): return int(np.where(t==np.datetime64(s,'s'))[0][0])
i23,i24,i25=at('2026-12-22T19:15'),at('2026-12-24T15:00'),at('2026-12-28T19:30'); e23,e24,e25=at('2026-12-22T18:30'),at('2026-12-24T14:30'),at('2026-12-28T19:00')
