"""which part of the rest matters: no new extreme WITH the trend, no new extreme AGAINST the trend, or both? 15m, trend vote, last 5-day extreme with the trend, outer quarter; gold (and silver / euro)"""
from ep import *
@memo
def sinceH(c,n): return since(c.B['h']>=rmax_(c,n))
@memo
def sinceL(c,n): return since(c.B['l']<=rmin_(c,n))
WN=(50,100,150,200)
def rr_(c,kind):
    H=np.maximum.reduce([np.minimum(sinceH(c,n)/n,3.) for n in WN]);L=np.maximum.reduce([np.minimum(sinceL(c,n)/n,3.) for n in WN])
    return H,L
def SD(kind,lo,hi=9.,lastq=500,top=.25,m=50):
    def f(c):
        v=vote(c,*D6);x=np.where(v>=.5,1,np.where(v<=-.5,-1,0));p=rpos(c,m);H,L=rr_(c,kind);E=rval(c)
        # with = since the last extreme in the trend direction, against = since the last extreme against it
        w=np.where(x>0,H,L);a=np.where(x>0,L,H);q={'either':E,'with':w,'against':a}[kind];q=(q>=lo)&(q<hi)
        b=q&(x==1)&(p>top);s=q&(x==-1)&(p<-top)
        if lastq: l=last(c,lastq);b&=l==1;s&=l==-1
        return b,s
    return f
if __name__=='__main__':
    p=int(sys.argv[1]);J=[]
    for lq in(500,0):
        for kind in('either','with','against'):
            for a,b in((0,.3),(.3,.6),(.6,1.),(1.,1.5),(1.5,2.),(2.,3.01),(1.,9.)): J.append((f'last {lq} {kind:7s} {a}-{b}',SD(kind,a,b,lq)))
    for n,f in J[p::4]: sh('gold '+n,run2(900,f,ER));sh('silver '+n,run2(900,f,EK['XAG']));sh('euro '+n,run2(900,f,EK['EUR']))
