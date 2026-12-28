"""one signal per rest episode: the first candle with rest >= R (episode = since the last new 100-candle extreme), or a pause between signals; one trade at a time"""
from calm import *
@njit(cache=True)
def first_of_ep(b,s,ep):
    """first signal of every episode (either side)"""
    n=len(b);r=np.zeros(n,np.int8);e=-1
    for i in range(n):
        if ep[i]==e: continue
        if b[i]: r[i]=1;e=ep[i]
        elif s[i]: r[i]=-1;e=ep[i]
    return r
def rval(c): return np.maximum.reduce([np.minimum(rest(c,n)/n,3.) for n in(50,100,150,200)])
def epi(c,n):
    H=rmax_(c,n);L=rmin_(c,n);return np.cumsum((c.B['h']>=H)|(c.B['l']<=L))
def run3(sec,fn,eras,stop=('low',100,0.),maxbars=1440*40):
    """fn(c) -> +1 / -1 / 0 per candle (final signals)"""
    out={};ev={}
    for e,(nm,a,b) in eras.items():
        if nm not in ev: c=CL(nm,sec);ev[nm]=(c,fn(c))
        c,s=ev[nm];i=np.flatnonzero((s!=0)&(c.y>=a)&(c.y<=b));k0=c.B['i1'][i];ok=k0<len(c.M['t']);i=i[ok];k0=k0[ok];d=s[i].astype(np.int64);x=c.M['o'][k0];st=stops(c,i,d,x,stop)
        W=walk(c.M['h'],c.M['l'],c.M['o'],c.M['c'],k0,d,st,0.,maxbars,LV);risk=(x-st)*d
        out[e]=dict(i=i,d=d,k0=k0,t=c.M['t'][k0],risk=risk,cost=(c.M['sp'][k0]+comm(nm))/np.where(risk>0,risk,np.nan),stopi=W[:,0],mfe=W[:,1],hit=W[:,2:],valid=np.isfinite(W[:,1])&(risk>0),x=x,at=c.at[i])
    return out
def EP(lo,n=100,lastq=500,top=.25,hi=9.):
    f,w=gen2(900,lo,hi,lastq=lastq,top=top)
    def g(c): b,s=f(c);return first_of_ep(np.asarray(b,bool),np.asarray(s,bool),epi(c,n))
    return g
if __name__=='__main__':
    p=int(sys.argv[1]);J=[]
    for lo in(.4,.6,.8,.9,1.,1.1,1.2,1.35,1.5):
        for lq in(0,500):
            for n in(100,200): J.append((f'episode {n} rest>={lo} last {lq}',EP(lo,n,lq)))
    for n,f in J[p::4]: O=run3(900,f,ER);sh(n,O);
