"""repeat visits: how often did price come into the outer quarter (trend side) since the quiet phase began? every visit = one signal (no pause between signals)"""
from d2 import *
@njit(cache=True)
def visits(st,ep,side):
    """st = in the zone (+1/-1/0) per candle; number of the visit in this quiet phase (ep), candles since the first visit of the phase"""
    n=len(st);k=np.zeros(n,np.int64);a=np.zeros(n,np.int64);e=-1;v=0;f=0;sd=0
    for i in range(n):
        if ep[i]!=e: e=ep[i];v=0;f=i;sd=0
        if st[i]!=0:
            if st[i]!=sd: v=0;sd=st[i];f=i
            if i==0 or st[i-1]!=st[i]: v+=1
            k[i]=v;a[i]=i-f
    return k,a
def zone(c,v0=.5,top=.25,m=50,lastq=500):
    v=vote(c,*D6);x=np.where(v>=v0,1,np.where(v<=-v0,-1,0));p=rpos(c,m);l=last(c,lastq) if lastq else x
    return np.where((x==1)&(p>top)&(l==1),1,np.where((x==-1)&(p<-top)&(l==-1),-1,0)).astype(np.int64)
def VS(kmin,kmax,rlo=0.,rhi=9.,n=100,amin=0,v0=.5,cool=0,top=.25,m=50):
    """signal = the start of the visits number kmin..kmax of a quiet phase (phase = no new n-candle extreme)"""
    def f(c):
        z=zone(c,v0,top,m);k,a=visits(z,epi(c,n),1);r=rval(c);q=(k>=kmin)&(k<=kmax)&(r>=rlo)&(r<rhi)&(a>=amin)
        st=np.r_[False,z[1:]!=z[:-1]];return q&st&(z==1),q&st&(z==-1)
    return f
if __name__=='__main__':
    w=sys.argv[1]
    if w=='1':
        for n in(100,200):
            for r in((0.,9.),(.3,.6),(.6,.8),(.8,1.),(1.,1.25),(1.25,9.)):
                for k in((1,1),(2,2),(3,4),(5,99)): sc(f'phase {n} rest {r[0]}-{r[1]} visit {k[0]}-{k[1]}',run2(900,VS(k[0],k[1],r[0],r[1],n),ER,cool=0))
    if w=='2':     # every start of the zone with rest>=R, by the time since the first visit
        for lo in(.6,.8,1.):
            for a,b in((0,8),(8,32),(32,64),(64,100),(100,999)):
                def g(c,a=a,b=b,lo=lo):
                    z=zone(c);k,ag=visits(z,epi(c,100),1);r=rval(c);st=np.r_[False,z[1:]!=z[:-1]];q=st&(r>=lo)&(ag>=a)&(ag<b);return q&(z==1),q&(z==-1)
                sc(f'rest>={lo} first visit {a}-{b} candles ago',run2(900,g,ER,cool=0))
