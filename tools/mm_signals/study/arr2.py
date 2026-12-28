"""the indicator's own arrows (WMA + BO rule, any window N), split by the trend of the last weeks; gold (six periods) and silver 2011-14"""
from other import *
def arr_run(sec,eras,N,flt,stop='swing',bo=1.,cool=0):
    out={};ev={}
    for e,(nm,a,b) in eras.items():
        if nm not in ev: c=CL(nm,sec);ev[nm]=(c,arrows(c.B,N,bo),flt(c))
        c,A,F=ev[nm];i=A[:,1].astype(int);d=A[:,0].astype(int);k=(c.y[i]>=a)&(c.y[i]<=b)&(F[i]*d>0);i=i[k];d=d[k].astype(np.int64);sw=A[k,3]
        k0=c.B['i1'][i];ok=k0<len(c.M['t']);i=i[ok];k0=k0[ok];d=d[ok];sw=sw[ok];x=c.M['o'][k0]
        st=sw if stop=='swing' else stops(c,i,d,x,stop)
        W=walk(c.M['h'],c.M['l'],c.M['o'],c.M['c'],k0,d,st,0.,1440*40,LV);risk=(x-st)*d
        out[e]=dict(i=i,d=d,k0=k0,t=c.M['t'][k0],risk=risk,cost=(c.M['sp'][k0]+comm(nm))/np.where(risk>0,risk,np.nan),stopi=W[:,0],mfe=W[:,1],hit=W[:,2:],valid=np.isfinite(W[:,1])&(risk>0),x=x,at=c.at[i])
    return out
class both:  # filter that keeps both directions
    pass
if __name__=='__main__':
    p=int(sys.argv[1]);J=[]
    TR=lambda v0,s:(lambda c:s*np.where(vote(c,*D6)>=v0,1,np.where(vote(c,*D6)<=-v0,-1,0)))
    for N in(10,20,50,100):
        for sn,st in(('swing',"swing"),('4 ATR',('atr',4.))):
            for fn,fl in(('with the trend',TR(.5,1)),('against the trend',TR(.5,-1))):
                J.append((f'N {N} stop {sn} {fn}',N,fl,st))
    for n,N,fl,st in J[p::4]:
        sh('gold '+n,arr_run(900,ER,N,fl,st));sh('silver '+n,arr_run(900,EK['XAG'],N,fl,st))
