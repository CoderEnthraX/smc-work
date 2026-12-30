import sys;sys.path[:0]=['../mm18','../mm17']
import os;os.chdir('../mm18')
import numpy as np,pandas as pd,types
import ref18 as REF
A=np.load('../v19/1m.npy')
def bars(m,upto=None):
    d=pd.DataFrame(A[:,1:5],columns=list('ohlc'),index=pd.to_datetime(A[:,0],unit='s',utc=True))
    if upto:d=d[d.index<pd.Timestamp(upto,tz='Asia/Kolkata')]
    if m>1:d=d.resample(f'{m}min').agg(dict(o='first',h='max',l='min',c='last')).dropna()
    return d
def rr(d):
    r=types.SimpleNamespace(t=d.index,o=d.o.values,h=d.h.values,l=d.l.values,c=d.c.values);pc=np.r_[r.c[0],r.c[:-1]];r.tr=np.maximum(r.h,pc)-np.minimum(r.l,pc);return r
ist=lambda t:t.tz_convert('Asia/Kolkata').strftime('%d %H:%M')
if __name__=='__main__':
    for m,k in((1,'1m'),(3,'3m')):
        d=bars(m,'2026-12-30 12:21');r=rr(d);S=REF.states(r,k,.01,1,tz='UTC');p=None;print(k,len(d))
        for i,s in enumerate(S):
            if i<len(S)-(600 if m==1 else 330):continue
            z=s['z'];key=(z and(z[0],z[1],z[2],z[4]),s['arm'] and s['arm'][:3],s['last'] and s['last'][5],s['maj'][:3])
            if key!=p:print(ist(d.index[i]),'c',r.c[i],'z',z and [round(float(x),2) for x in z[:5]],'arm',s['arm'] and (s['arm'][0],round(float(s['arm'][1])),round(float(s['arm'][4]),2)),'last',s['last'] and [round(float(x),2) for x in s['last'][:5]],'maj',s['maj'][0],ist(d.index[s['maj'][1]]),s['maj'][2],'HL',s['hh'],s['ll'],s['aj'] or '')
            p=key
