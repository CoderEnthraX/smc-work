# the EURUSD candles of every picture of 29 Dec (last row = the candle that was still open), saved for mm18/pics18.py
from eng2 import *
import pickle
P=lambda *x:[1.06+v*1e-5 for v in x]
def cut(d,t,run):                       # closed candles before t + the open candle t
    d=d[d.index<T(t)][['open','high','low','close']].astype(float);d.loc[T(t)]=P(*run);return d.round(5)
D3m=pd.concat([D3l[D3l.index<=T('2026-12-29 22:09')],pd.DataFrame([P(*x) for x in((440,449,420,425),(430,440,412,420),(420,425,405,416),(418,420,390,400),(400,412,395,406),(405,408,375,378),(371,381,357,370),(370,380,360,370))],index=pd.date_range(T('2026-12-29 22:12'),periods=8,freq='3min'),columns=D3l.columns)])
def raw(d,t):                           # open candle built from the 1m candles up to that minute
    return d
M=D1;O={}
def part(n,t,upto):
    a=M[(M.index>=T(t))&(M.index<=T(upto))];r=a.open.iloc[0],a.high.max(),a.low.min(),a.close.iloc[-1];return [round((x-1.06)*1e5) for x in r]
O['1m 15:45']=('1m',cut(D1,'2026-12-29 15:45',part(1,'2026-12-29 15:45','2026-12-29 15:45')),'2026-12-29 15:45:30')
O['1m 18:25']=('1m',cut(D1,'2026-12-29 18:25',part(1,'2026-12-29 18:25','2026-12-29 18:25')),'2026-12-29 18:25:30')
O['1m 18:34']=('1m',cut(D1,'2026-12-29 18:34',part(1,'2026-12-29 18:34','2026-12-29 18:34')),'2026-12-29 18:34:43')
O['1m 18:43']=('1m',cut(D1,'2026-12-29 18:43',part(1,'2026-12-29 18:43','2026-12-29 18:43')),'2026-12-29 18:43:20')
O['15m 15:45']=('15m',cut(big(15),'2026-12-29 15:45',(714,718,708,712)),'2026-12-29 15:45:36')
O['4h 15:45']=('4h',cut(big(240),'2026-12-29 15:30',(680,729,646,717)),'2026-12-29 15:45:14')
O['5m 18:38']=('5m',cut(D5n,'2026-12-29 18:35',part(5,'2026-12-29 18:35','2026-12-29 18:37')),'2026-12-29 18:38:00')
i=D5n.index.get_loc(T('2026-12-29 19:50'));v=D5n.loc[T('2026-12-29 19:45'):T('2026-12-29 19:50')]
O['15m 19:55']=('15m',cut(big(15),'2026-12-29 19:45',[round((x-1.06)*1e5) for x in(v.open.iloc[0],v.high.max(),v.low.min(),v.close.iloc[-1])]),'2026-12-29 19:55:00')
x=D3l.loc[T('2026-12-29 22:09')] if T('2026-12-29 22:09') in D3l.index else None
O['3m 22:11']=('3m',cut(D3l,'2026-12-29 22:09',[round((q-1.06)*1e5) for q in x] if x is not None else (430,449,425,432)),'2026-12-29 22:11:19')
O['15m 22:13']=('15m',cut(big(15),'2026-12-29 22:00',(399,454,381,436)),'2026-12-29 22:13:46')
O['1h 22:19']=('1h',cut(big(60),'2026-12-29 21:30',(589,606,381,418)),'2026-12-29 22:19:39')
O['5m 22:24']=('5m',cut(D5n,'2026-12-29 22:20',(418,420,386,406)),'2026-12-29 22:24:14')
O['5m 22:29']=('5m',cut(D5n,'2026-12-29 22:25',(406,412,382,385)),'2026-12-29 22:29:31')
O['5m 22:30']=('5m',cut(D5n,'2026-12-29 22:30',(371,374,370,372)),'2026-12-29 22:30:02')
O['3m 22:37']=('3m',cut(D3m,'2026-12-29 22:36',(373,380,368,376)),'2026-12-29 22:37:09')
O['5m 23:50']=('5m',cut(D5n,'2026-12-29 23:50',(311,312,310,311)),'2026-12-29 23:50:15')
pickle.dump({k:(a,b.index.tz_convert('UTC').as_unit('s').asi8.copy(),b[['open','high','low','close']].values.copy(),pd.Timestamp(c,tz='Asia/Kolkata').timestamp()) for k,(a,b,c) in O.items()},open('../mm18/eurpics.pkl','wb'))
for k,(a,b,c) in O.items():print(k,len(b),b.index[0].strftime('%d %b'),[round((x-1.06)*1e5) for x in b.iloc[-1]],'closed',[round((x-1.06)*1e5) for x in b.iloc[-2]])
