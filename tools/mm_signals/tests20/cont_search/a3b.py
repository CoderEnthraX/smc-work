from eng import *
def patched(seed=None):
    x=m1();I=lambda a,b:(x.index>=pd.Timestamp('2026-12-29 '+a,tz='Asia/Kolkata'))&(x.index<=pd.Timestamp('2026-12-29 '+b,tz='Asia/Kolkata'))
    if seed:
        g=np.random.default_rng(seed);x=x+g.normal(0,.7e-5,x.shape)+g.normal(0,.3e-5);x['high']=x.max(axis=1);x['low']=x.min(axis=1);x=x.round(5)
    x.loc[I('13:25','13:34'),'low']=x.loc[I('13:25','13:34'),'low'].clip(lower=1.06619);x.loc[I('18:20','18:45'),'low']=x.loc[I('18:20','18:45'),'low'].clip(lower=1.06618)
    x.loc[I('18:25','18:29'),'low']=x.loc[I('18:25','18:29'),'low'].clip(lower=1.06619)
    for t,v in(('13:33',(627,627,619,620)),('13:34',(621,628,619,620)),('13:35',(620,623,616,621)),('13:36',(620,641,620,641))):x.loc[I(t,t),['open','high','low','close']]=[1.06+q/1e5 for q in v]
    return x
