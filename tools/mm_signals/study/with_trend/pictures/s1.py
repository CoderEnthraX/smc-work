from cal import *
import json
def old(o,h,l,c):
    pc=np.r_[c[0],c[:-1]];at=E.wma(np.maximum(h,pc)-np.minimum(l,pc),14);d=np.diff(E.wma(c,14),prepend=np.nan);u=d>1e-7*c;v=d<-1e-7*c;tu=u&~np.r_[False,u[:-1]];td=v&~np.r_[False,v[:-1]]
    r=[]
    for N in(120,360):
        B,D,F=E.events(h,l,E.roll(h,N,1),E.roll(l,N,-1));r.append(E.arrows(B,D,F,h,l,c,at,1.,tu,td,E.nxt(tu),E.nxt(td)))
    return r
if __name__=='__main__':
  for s in(14400,3600,900):
    t,o,h,l,c,te=fold(*G,s);ts=pd.to_datetime(t,unit='s');f=pd.Timestamp('2026-08-20' if s==14400 else '2026-11-10' if s==3600 else '2026-11-12')
    for n,A in zip((120,360),old(o,h,l,c)):print(s,n,[(str(ts[i])[5:16],int(d)) for i,_,d in A if ts[i]>=f and abs(d)==1][:30])
    if s==900:
        T=big(te,c)
        for i,w,d in sigs(t,o,h,l,c)[120]:
            if ts[i]>=f:print(ts[i],d,c[i],T[i])
