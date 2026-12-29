import numpy as np,pandas as pd,types,sys
exec(open('h.py').read().split("os.chdir(B+'mm15')")[0])
a=np.load('btcd.npy');d=pd.DataFrame(a[:,1:5],columns=list('lhoc'),index=pd.to_datetime(a[:,0],unit='s'))
w=d.resample('W-MON',label='left',closed='left').agg(dict(o='first',h='max',l='min',c='last')).dropna()
r=types.SimpleNamespace(t=pd.DatetimeIndex(w.index).tz_localize('UTC'),**{k:w[k].values for k in 'ohlc'});pc=np.r_[r.c[0],r.c[:-1]];r.tr=np.maximum(r.h,pc)-np.minimum(r.l,pc)
print(w['2025-06-30':'2025-12-10'].round(0).to_string())
B0=B;os.chdir(B0+'mm15')
import day90
# range: 90 days of daily candles
def w90(t,k):
    e=t.tz_localize(None)+pd.Timedelta('7D');q=d[(d.index<e)&(d.index>=e-pd.Timedelta('90D'))];return q.h.max(),q.l.min()
m5.__dict__['w90']=w90
q=m5.prep(r,'1W','UTC')
for DD in(0,1):
  for RX in(0,2):
    z,tr=m5.run(r,'1W',q,TICK=.01,T='T3',B=1,AO=1,ARMB=1,TF=0,RX=RX,DD=DD);print('DD',DD,'RX',RX,'now',z[-2]['w'],z[-2]['t'],z[-2]['arm'])
    for x in tr[-5:]:print('   ',x['d'],x['en'],round(x['sl'],2),round(x['tp'],2),'st',x['st'],r.t[x['o']].date(),r.t[x['t']].date(),r.t[x['x']].date())
for i in range(len(r.t)):
    if r.t[i]>=pd.Timestamp('2025-01-10',tz='UTC') and (q['MA'][2][i] or q['aN'][i] or q['aJ'][i]):print(r.t[i].date(),'newMajor',q['MA'][2][i],q['MA'][0][i],'arrows',q['aN'][i],q['aJ'][i],'2xSMA10',round(2*q['s10'][i]))
for i in range(-80,-54):print(r.t[i].date(),'2xSMA10',round(2*q['s10'][i]),'TP sell',round(q['H'][i]-.625*(q['H'][i]-q['L'][i]),2))
