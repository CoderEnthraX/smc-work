import os,sys
os.chdir('../fit');sys.path.insert(0,'.')
from data import BASE
import pandas as pd,numpy as np
f,m5,m15=BASE['f'],BASE['m5'],BASE['m15'];m5=m5[m5.index>=pd.Timestamp('2026-10-02 21:00',tz='UTC')];m15=m15[m15.index>m5.index[-1]]
X=pd.concat([f,m5,m15]);X1=f
k=sys.argv[1];D=pd.read_pickle(f'../mt/{k}.pkl');Y=X1 if k=='1m' else X
ix=Y.index.as_unit('ns').asi8;h=Y.h.tolist();l=Y.l.tolist();bad=0;bars=dict(zip(['1m','5m','15m','30m','1h','2h','3h','4h'],[1,5,15,30,60,120,180,240]))[k]
A=[]
for z in D.itertuples():
    i=int(np.searchsorted(ix,z.t.value));d=z.d
    # no earlier touch between the order candle's close and the fill
    j=int(np.searchsorted(ix,(z.setup+pd.Timedelta(minutes=bars)).value));q=j
    while not(l[q]<=z.en<=h[q] or (d==1 and l[q]<=z.en) or (d==-1 and h[q]>=z.en)):q+=1
    if q!=i:bad+=1
    best=0;x=i;stopped=False
    while x<len(h):
        worst=(l[x]-z.en)*d if d==1 else (h[x]-z.en)*d
        if worst<=-z.risk+1e-9:stopped=True;break
        if x>i:best=max(best,(h[x]-z.en if d==1 else z.en-l[x])/z.risk)
        if best>=max(5,z.rr):break
        x+=1
    for j in range(1,6):
        w=1 if best>=j-1e-9 else -1 if stopped else 0
        if w!=getattr(z,f'r{j}'):bad+=1
    w=1 if best>=z.rr-1e-9 else -1 if stopped else 0
    if w!=z.own:bad+=1
D['y']=D.t.dt.tz_convert('Asia/Kolkata').dt.year
print(k,'differences',bad,'| wins at 1R/2R/3R by year (trades)',{int(y):(len(g),*[round(100*(g[f'r{j}']==1).sum()/max(1,(g[f'r{j}']!=0).sum())) for j in(1,2,3,5)],round(g.r1n.sum(),1),round(g.r2n.sum(),1),round(g.r3n.sum(),1),round(g.ownn.sum(),1)) for y,g in D.groupby('y')})
print('    mean net R +-95%:',[(round(D[f'r{j}n'].mean(),2),round(1.96*D[f'r{j}n'].std()/len(D)**.5,2)) for j in range(1,6)],'own',round(D.ownn.mean(),2),round(1.96*D.ownn.std()/len(D)**.5,2),'open',[int((D[f'r{j}']==0).sum()) for j in range(1,6)],'long share',round((D.d==1).mean(),2),'cost',round(D.c.mean(),3),'rr<1',int((D.rr<1).sum()))
