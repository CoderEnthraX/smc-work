from wk import *
q,z=wk();q=q[q.index<'2026-12-28'];q['rk']=(q.open.shift(-1)-q.low)*1e4+3;q['rkc']=(q.close-q.low)*1e4+3
q['rs']=(q.high-q.open.shift(-1))*1e4+3
d=z.groupby((z.index+pd.Timedelta(hours=7)).normalize()).agg(high=('high','max'),low=('low','min'))
def rg(t):
    e=t+pd.Timedelta(days=5);x=d[(d.index<e)&(d.index>=e-pd.Timedelta(days=90))];return (x.low.min(),x.high.max())
q['range']=[(lambda a:(q.close[t]-a[0])/(a[1]-a[0])*100)(rg(t)) for t in q.index]
x=q[(q.index>='2022-10-01')]
print('BUY risk <= 60 pips');
for t,r in x[x.rk<=60].iterrows():
    print(t.date(),'low %.4f close %.4f nextopen %.4f'%(r.low,r.close,q.open.shift(-1)[t]),'risk open %.0f close %.0f range %.0f%%'%(r.rk,r.rkc,r.range))
