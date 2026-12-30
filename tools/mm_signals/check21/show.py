from load import *
h=pd.read_csv(U+'eb162bad-HeatCharting_CF_EURUSD_1m.csv');h.index=pd.to_datetime(h.time,utc=True);h=h[['open','high','low','close']]+3e-5
m=a[['<OPEN>','<HIGH>','<LOW>','<CLOSE>']].copy();m.columns=h.columns;m+=5e-5
m=pd.concat([m[m.index<h.index[0]],h])
def agg(n):
    if n<60:g=m.index.floor(f'{n}min')
    else:
        ny=m.index.tz_convert('America/New_York').tz_localize(None);k=(ny-pd.Timedelta(hours=17)).floor('1D')+pd.Timedelta(hours=17);q=((ny-k)//pd.Timedelta(minutes=n)).astype(int)
        g=pd.DatetimeIndex((k+q*pd.Timedelta(minutes=n))).tz_localize('America/New_York',ambiguous=True,nonexistent='shift_forward').tz_convert('UTC')
    return m.groupby(g).agg(open=('open','first'),high=('high','max'),low=('low','min'),close=('close','last')).tz_convert('Asia/Kolkata')
K=[(1,'29 13:33',1),(5,'29 18:25',1),(3,'29 21:00',-1),(5,'29 22:05',1),(1,'30 01:14',1),(15,'30 01:00',1),(60,'30 06:30',1)]
if __name__=='__main__':
    for n,t,d in K:
        r=agg(n);i=r.index.searchsorted(pd.Timestamp('2026-12-'+t,tz='Asia/Kolkata'));print(n,t,d)
        for j in range(i-9,i+5):x=r.iloc[j];print('  *' if j==i else '   ',r.index[j].strftime('%d %H:%M'),*['%6.1f'%((v-1.06)*1e4) for v in x],'%+.1f'%((x.close-x.open)*1e4))
    r=agg(1);print(((r['2026-12-30 13:00':'2026-12-30 13:23']-1.06)*1e4).round(1).to_string())
