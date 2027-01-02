"""a few simple rules fixed by hand on top of BO 3 + daily trend"""
import numpy as np,pandas as pd;SP='/tmp/claude-0/s/626716654269/scratchpad/st31/';TF=(300,900,1800,3600);X={s:pd.read_pickle(SP+'ev%d.pkl'%s) for s in TF};UP={300:1800,900:3600,1800:3600,3600:3600}
L=[]
for s in TF:
    x=X[s];te=x.t+s
    for sig in('mm bo3','mm bo2','T3 MACD cross','T3 average 28','smc','rnd'):
        g=x[(x.sig==sig)&x.w2.notna()].copy();g['tf']=s
        def last(sec,nm):
            u=X[sec];u=u[u.sig==nm].sort_values('t');te=u.t.values+sec;j=np.searchsorted(te,g.t.values+s,'right')-1;return np.where(j>=0,u.d.values[np.maximum(j,0)],0)*g.d.values,(g.t.values+s-te[np.maximum(j,0)])/s
        g['hmm']=last(UP[s],'mm bo3')[0];q,age=last(s,'smc');g['smcn']=(q==1)&(age<=20);q,age=last(s,'mm bo1');g['mmn']=(q==1)&(age<=20);L.append(g)
f=pd.concat(L);f['a']=f.w2*3-1-f.cost;f['y']=pd.to_datetime(f.t,unit='s').dt.year;v5,va=f['F vol last 5 / 50'],f['F ATR 5 / 50'];ny=f['F hour New York 08-12']==1
B=[(2004,2010),(2011,2013),(2014,2017),(2018,2021),(2022,2023),(2024,2026)]
def rep(n,m):
    g=f[m];print('%-44s n%6d %4.1f/%4.1f/%4.1f%% %+.3fR tf'%(n,len(g),100*g.w1.mean(),100*g.w2.mean(),100*g.w3.mean(),g.a.mean()),' '.join('%+.2f(%d)'%(h.a.mean(),len(h)) for h in(g[g.tf==s] for s in TF)),'| blocks',' '.join('%+.2f'%g[(g.y>=p)&(g.y<=q)].a.mean() for p,q in B),'| buys %+.2f sells %+.2f'%(g[g.d==1].a.mean(),g[g.d==-1].a.mean()))
for sg in('mm bo3','mm bo2','T3 MACD cross','T3 average 28','smc','rnd'):
    b=(f.sig==sg);d=b&(f.big==1);print('==',sg);rep('all',b);rep('daily trend with',d);rep('  + volume of 5 candles above normal',d&(v5>1));rep('  + volume surge 1.3x',d&(v5>1.3));rep('  + volume below normal',d&(v5<=1));rep('  + candles bigger than normal',d&(va>1));rep('  + New York 08-12',d&ny);rep('  + not London 02-08',d&(f['F hour London 02-08']==0));rep('  + structure above with (h0)',d&(f.h0==1));rep('  + last arrow of a higher tf with',d&(f.hmm==1))
    if sg!='smc':rep('  + pullback signal within 20 candles',d&f.smcn)
    else:rep('  + Minor arrow within 20 candles',d&f.mmn)
    rep('no daily: volume surge 1.3x',b&(v5>1.3));rep('no daily: volume below normal',b&(v5<=1))
