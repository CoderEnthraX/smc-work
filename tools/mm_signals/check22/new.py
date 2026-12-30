from load import *
f=U+'106c9df0-HeatCharting_CF_EURUSD_1m_1.csv';g=U+'eb162bad-HeatCharting_CF_EURUSD_1m.csv'
def rd(p):
    h=pd.read_csv(p);h.index=pd.to_datetime(h.time,utc=True);return h[['open','high','low','close']]
A=rd(g);B=rd(f)
m=a[['<OPEN>','<HIGH>','<LOW>','<CLOSE>']].copy();m.columns=A.columns;m+=5e-5
def agg(n,x=None,add=3e-5):
    h=pd.concat([A[A.index<B.index[0]],B])+add;z=pd.concat([m[m.index<h.index[0]],h]) if x is None else x
    if n<60:q=z.index.floor(f'{n}min')
    else:
        ny=z.index.tz_convert('America/New_York').tz_localize(None);k=(ny-pd.Timedelta(hours=17)).floor('1D')+pd.Timedelta(hours=17);j=((ny-k)//pd.Timedelta(minutes=n)).astype(int)
        q=pd.DatetimeIndex(k+j*pd.Timedelta(minutes=n)).tz_localize('America/New_York',ambiguous=True,nonexistent='shift_forward').tz_convert('UTC')
    return z.groupby(q).agg(open=('open','first'),high=('high','max'),low=('low','min'),close=('close','last')).tz_convert('Asia/Kolkata').round(6)
if __name__=='__main__':
    print(len(B),B.index[0],B.index[-1],'dup',B.index.duplicated().sum(),'nan',B.isna().sum().sum(),'bad',((B.high<B[['open','close']].max(axis=1)-1e-9)|(B.low>B[['open','close']].min(axis=1)+1e-9)).sum())
    j=A.index.intersection(B.index);print('overlap',len(j),'max diff',(A.loc[j]-B.loc[j]).abs().max().max(),'rows differing',((A.loc[j]-B.loc[j]).abs().max(axis=1)>1e-9).sum())
    gp=B.index.to_series().diff().dropna();print('gaps>1m',(gp>pd.Timedelta(minutes=1)).sum(),gp.sort_values().tail(4).to_dict())
    P=lambda n,s,e:print(n,'\n'+((agg(n)['2026-12-'+s:'2026-12-'+e]-1.06)*1e4).round(1).to_string(header=False))
    P(1,'30 18:26','30 18:48');P(30,'30 10:30','30 19:59');P(60,'29 20:30','30 19:59');P(120,'29 13:30','30 19:59');P(180,'29 10:30','30 19:59');P(240,'29 07:30','30 19:59')
