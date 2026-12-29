import pandas as pd,numpy as np
from fiteng import *
RR=pd.read_pickle('rr.pkl')
RR['5m']=prep(frames()['5m']);pd.to_pickle(RR,'rr.pkl')
def at(k,ist):
    r=RR[k];return int(np.searchsorted(r.t,pd.Timestamp(ist,tz='Asia/Kolkata').tz_convert('UTC'),'right')-1)
for k,ist,ok in(('15m','2026-12-22 19:15','3580 -> 5no 10,20'),('1h','2026-12-22 19:30','3600 -> 20 25 50 100'),('1h','2026-12-22 18:30',''),('4h','2026-11-25 23:30','not 50 (3550), 20'),('4h','2026-11-27 07:30','3600: 100 200'),('1D','2025-12-29 23:30','4400: 100 200'),('1D','2026-02-02 23:30','500 ok'),('1W','2026-03-17','1000'),('1M','2026-06-03','not 500'),('1M','2026-10-03','1000 (or 500)')):
    r=RR[k];i=at(k,ist);s=pd.Series(r.tr).rolling(10).mean().values
    print(k,r.t[i],'sma10',s[i].round(1),'prev',s[i-1].round(1),'wma14',r.atr[i].round(1),'prev',r.atr[i-1].round(1),'c',r.c[i].round(1),ok)
r=RR['1D'];m=(r.t>='2025-03-08')&(r.t<='2025-04-12');print([(str(t)[:10],round(l,2)) for t,l in zip(r.t[m],r.l[m])])
r=RR['1M'];m=(r.t>='2024-11-01')&(r.t<='2025-05-12');print([(str(t)[:10],round(l,2)) for t,l in zip(r.t[m],r.l[m])])
