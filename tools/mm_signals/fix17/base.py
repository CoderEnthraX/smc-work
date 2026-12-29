import sys,os,types,numpy as np,pandas as pd
S='/tmp/claude-0/s/626716654269/scratchpad'
os.chdir(S+'/mm16');sys.path.insert(0,S+'/mm16')
import ref16
def bars(src,rule,cut):
    a=np.load(S+'/fix17/'+src+'.npy');d=pd.DataFrame(a[:,1:],columns=list('ohlc'),index=pd.to_datetime(a[:,0],unit='s',utc=True));d=d[d.index<pd.Timestamp(cut,tz='UTC')]
    g=d.resample(rule,label='left',closed='left').agg(dict(o='first',h='max',l='min',c='last')).dropna()
    r=types.SimpleNamespace(t=g.index.as_unit('ns'),**{k:g[k].values for k in 'ohlc'});p=np.r_[r.c[0],r.c[:-1]];r.tr=np.maximum(r.h,p)-np.minimum(r.l,p);return r
ist=lambda t:(t+pd.Timedelta('5h30min')).strftime('%d %b %H:%M')
def log(r,st,frm):
    pz=None;pa=None;pj=None;pl=None
    for i,x in enumerate(st):
        show=r.t[i]>=pd.Timestamp(frm,tz='UTC')
        j=x['maj'][:2]
        if j!=pj and show:print(ist(r.t[i]),'MAJOR','high' if j[0]==1 else 'low',(r.h if j[0]==1 else r.l)[j[1]])
        if x['ar'] and show:print(ist(r.t[i]),'   minor arrow',x['ar'])
        if x['aj'] and show:print(ist(r.t[i]),'   MAJOR arrow',x['aj'])
        if x['arm'] and x['arm']!=pa and show:print(ist(r.t[i]),'   ARM',x['arm'][:2],'2ATR %.0f'%(2*r.tr[i-9:i+1].mean()),'close',r.c[i])
        z=x['z'];q=(z[0],z[1],z[2],z[4]) if z else None
        if q!=pz and show:print(ist(r.t[i]),'      ',('WAIT' if z[4]==0 else 'RUN') if z else 'none',z[:4] if z else '','ohlc',r.o[i],r.h[i],r.l[i],r.c[i],'2ATR %.0f'%(2*r.tr[i-9:i+1].mean()))
        if x['last']!=pl and show:print(ist(r.t[i]),'       CLOSED',x['last'][:5])
        pz=q;pa=x['arm'];pj=j;pl=x['last']
