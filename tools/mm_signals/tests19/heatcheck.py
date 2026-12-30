import pandas as pd,numpy as np
D='/root/.claude/uploads/eb6486b2-7cf2-5248-a237-c428eec1f5b4/'
a=pd.read_csv(D+'eb162bad-HeatCharting_CF_EURUSD_1m.csv');a.index=pd.to_datetime(a.time,utc=True).dt.tz_convert('Asia/Kolkata')
print(len(a),a.index[0],a.index[-1],'dup',a.index.duplicated().sum(),'sorted',a.index.is_monotonic_increasing,'nan',a[['open','high','low','close']].isna().sum().sum())
print('bad ohlc',((a.high<a[['open','close','low']].max(axis=1)-1e-9)|(a.low>a[['open','close']].min(axis=1)+1e-9)).sum())
g=a.index.to_series().diff().dt.total_seconds()/60
print('gaps',g[g>1].value_counts().head(8).to_dict());print(pd.DataFrame(dict(until=g[g>10])).to_string())
p=(a.high-a.low)*1e4;print('range pips max',p.nlargest(4).to_dict());j=(a.open-a.close.shift()).abs()*1e4;print('jumps',j.nlargest(5).to_dict());print('flat',(p<.05).sum())
m=pd.read_csv(D+'ff062c2b-EURUSD_M1_202610010000_202612291553.csv',sep='\t');m.columns=[c.strip('<>').lower() for c in m.columns]
mt=pd.to_datetime(m.date+' '+m.time,format='%Y.%m.%d %H:%M:%S').dt.tz_localize('UTC')
best=[]
for h in(0,1,2,3):
    m.index=(mt-pd.Timedelta(hours=h)).dt.tz_convert('Asia/Kolkata');c=a.join(m[['open','high','low','close']],rsuffix='_m',how='inner');best.append(((c.close-c.close_m).abs().median()*1e4,h,len(c)))
print(best);h=min(best)[1];m.index=(mt-pd.Timedelta(hours=h)).dt.tz_convert('Asia/Kolkata');c=a.join(m[['open','high','low','close']],rsuffix='_m',how='inner')
for q in('open','high','low','close'):
    z=(c[q]-c[q+'_m'])*1e4;print(q,'diff pips median %.2f  5%% %.2f 95%% %.2f max %.1f'%(z.median(),z.quantile(.05),z.quantile(.95),z.abs().max()))
s=m[m.index>=a.index[0]];print('MT5 minutes in span',len(s),'missing in new',len(s.index.difference(a.index)),'new only',len(a.index[a.index<=m.index[-1]].difference(m.index)))
print(a.loc['2026-12-29 13:25':'2026-12-29 13:36',['open','high','low','close']]);print(m.loc['2026-12-29 13:33':'2026-12-29 13:36',['open','high','low','close']])
for x,y in(('2026-12-29 21:00','60'),('2026-12-29 22:00','60')):pass
b=lambda k:a[['open','high','low','close']].resample(k).agg(dict(open='first',high='max',low='min',close='last')).dropna()
print(b('5min').loc['2026-12-29 18:20':'2026-12-29 18:35']);print(b('3min').loc['2026-12-29 20:54':'2026-12-29 21:03']);print(b('5min').loc['2026-12-29 21:55':'2026-12-29 22:10']);print(b('15min').loc['2026-12-30 00:30':'2026-12-30 01:45'])
print('today low',a.loc['2026-12-29 20:00':].low.nsmallest(3))
