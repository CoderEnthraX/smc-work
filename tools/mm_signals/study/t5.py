from split import *
@njit(cache=True)
def _last(h,l,H,L):
    """+1: the last new extreme of the window was a high, -1: a low"""
    r=np.zeros(len(h));d=0
    for i in range(len(h)):
        a=h[i]>=H[i];b=l[i]<=L[i]
        if a and not b: d=1
        elif b and not a: d=-1
        r[i]=d
    return r
@memo
def last(c,n): return _last(c.B['h'],c.B['l'],rmax_(c,n),rmin_(c,n))
@memo
def swp(c):
    """+1: today's low is below yesterday's low; -1: today's high above yesterday's high (from the measurement)"""
    return c('swpl')
def mk5(lo,ns=(),top=.25,n50=50,tr=T('v',.5),extra=None,rf=rs):
    def f(c):
        x=tr(c);p=rpos(c,n50);q=rf(c)>=lo;b=q&(x==1)&(p>top);s=q&(x==-1)&(p<-top)
        for n in ns: b&=last(c,n)==1;s&=last(c,n)==-1
        if extra is not None: e=extra(c);b&=e[0];s&=e[1]
        return b,s
    return f
if __name__=='__main__':
    p=int(sys.argv[1]);J=[]
    for lo in(0.,.3,.6,.9,1.2):
        for ns in((),(50,),(100,),(200,),(300,),(500,),(700,),(1000,),(200,500),(500,1000),(100,200,500),(200,500,1000)): J.append((f'rest>={lo} last {ns}',mk5(lo,ns)))
    for n,f in J[p::4]: sh(n,run(900,f,('low',100,0.),32))
