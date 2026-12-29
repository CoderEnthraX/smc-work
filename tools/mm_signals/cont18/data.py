# EURUSD candles: the user's M1 file (MT5 server UTC+2) + 0.5 pip = about OANDA; index IST
import pandas as pd,numpy as np
S='/tmp/claude-0/s/626716654269/scratchpad'
def rd(f,add=.00005):
    d=pd.read_csv(f,sep='\t');d.columns=[c.strip('<>').lower() for c in d.columns]
    d['t']=(pd.to_datetime(d.date+' '+d.time,format='%Y.%m.%d %H:%M:%S')-pd.Timedelta('2h')).dt.tz_localize('UTC').dt.tz_convert('Asia/Kolkata')
    return (d.set_index('t')[['open','high','low','close']]+add).round(5)
M1=rd(S+'/c4/m1_oct.csv')
def agg(n,a=None):
    a=M1 if a is None else a
    return a.resample(f'{n}min').agg(dict(open='first',high='max',low='min',close='last')).dropna()
P=lambda x:int(round((x-1.06)*1e5))
T=lambda s:pd.Timestamp(s,tz='Asia/Kolkata')
if __name__=='__main__':
    old=rd(S+'/eu/m1.csv');j=old.index.intersection(M1.index);print('same candles',len(j),'different',int((abs(old.loc[j]-M1.loc[j]).max(axis=1)>1e-9).sum()),M1.index[0],M1.index[-1],len(M1))
    print(old.loc[j][(abs(old.loc[j]-M1.loc[j]).max(axis=1)>1e-9)].tail(3))
    d=agg(3);print(d['2026-12-29 18:30':].map(P).to_string())
