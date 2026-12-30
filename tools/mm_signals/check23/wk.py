import pandas as pd,numpy as np
def wk():
    R=[]
    for p in('USDC-EUR','USDT-EUR'):
        d=pd.read_pickle(p+'.pk');z=pd.DataFrame(dict(open=1/d.open,high=1/d.low,low=1/d.high,close=1/d.close));z.index=z.index.tz_convert('America/New_York').tz_localize(None)
        k=z.index+pd.Timedelta(hours=7);z=z[k.dayofweek<5];k=k[k.dayofweek<5];z['w']=(k.normalize()-pd.to_timedelta(k.dayofweek,unit='D'));R.append(z)
    j=R[0].index.intersection(R[1].index);a,b=R[0].loc[j],R[1].loc[j]
    a=a[~a.index.duplicated()];b=b[~b.index.duplicated()]
    z=pd.DataFrame(dict(open=(a.open+b.open)/2,high=np.minimum(a.high,b.high),low=np.maximum(a.low,b.low),close=(a.close+b.close)/2,w=a.w))
    return z.groupby('w').agg(open=('open','first'),high=('high','max'),low=('low','min'),close=('close','last')),z
if __name__=='__main__':
    q,_=wk()
    K={'2022-10-17':(.97237,.98757,.97049,.98605),'2022-10-24':(.98605,1.00938,.98070,.99660),'2023-09-18':(1.06592,1.07369,1.06150,1.06448),'2023-09-25':(1.06448,1.06557,1.04880,1.05744),'2023-10-02':(1.05744,1.06002,1.04485,1.05872),'2023-10-09':(1.05872,1.06399,1.04954,1.05090),'2023-10-16':(1.05090,1.06168,1.05090,1.05948),'2025-06-16':(1.15332,1.16148,1.14463,1.15222),'2025-06-23':(1.14570,1.17540,1.14536,1.17185)}
    for t,v in K.items():print(t,v,((q.loc[t]-v)*1e4).round().tolist(),'pips off')
    x=q[(q.index>='2023-09-01')&(q.index<'2026-12-01')]
    for s in(.05,):
        print('straddles of',s,'(low below, close above):')
        for t,r in x.iterrows():
            rn=np.floor((r.close+.0008)/s)*s
            if r.low<rn+.0012:
                print(t.date(),r.round(4).tolist(),'RN %.2f'%rn,'close-RN %.0f  RN-low %.0f'%((r.close-rn)*1e4,(rn-r.low)*1e4))
