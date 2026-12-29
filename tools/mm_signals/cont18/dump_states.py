import sys,pickle
S='/tmp/claude-0/s/626716654269/scratchpad';sys.path[:0]=[S+'/c6',S+'/fix17']
import score as Q,refp,numpy as np,pandas as pd
refp.__dict__.update(dict(D30=1,AGE='swing',RX2=2,OPP=0,FO=1,PS=2,WS=2,RA=1));Q.R=refp;O={}
for k in Q.T:
    r,st,c=Q.go(k);rr,kk,tick,pip,tz,g,J0,_=Q.T[k];g=g if g is not None else Q.RGC[(k,1)]
    O[k]=dict(tf=kk,tick=tick,pip=pip,tz=tz,J0=J0,c=c,t=pd.DatetimeIndex(rr.t).as_unit('s').asi8,o=np.array(rr.o),h=np.array(rr.h),l=np.array(rr.l),cl=np.array(rr.c),H=np.array(g[0]),L=np.array(g[1]),want=Q.ns['WANT'].get(k),z=st[c]['z'],last=st[c]['last'],arm=st[c]['arm']);print(k,len(rr.c),c,J0,O[k]['want'],O[k]['z'],O[k]['last'],O[k]['arm'])
pickle.dump(O,open('../mm18/states18.pkl','wb'))
