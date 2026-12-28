from t3 import *
from sig import _K
@memo
def dayinfo(c):
    """yesterday's range / average range, inside day, narrowest of 4 / 7, for every candle"""
    D,ix=daily(c.B);R=D['h']-D['l'];avg=sma(R,20);n=len(R);nr=np.full(n,np.nan);ins=np.zeros(n);n4=np.zeros(n);n7=np.zeros(n)
    nr[1:]=R[:-1]/avg[:-1]
    for i in range(8,n): ins[i]=(D['h'][i-1]<=D['h'][i-2])&(D['l'][i-1]>=D['l'][i-2]);n4[i]=R[i-1]<=R[i-4:i].min();n7[i]=R[i-1]<=R[i-7:i].min()
    yh=np.r_[np.nan,D['h'][:-1]];yl=np.r_[np.nan,D['l'][:-1]];return nr[ix],ins[ix],n4[ix],n7[ix],yh[ix],yl[ix]
def width(c,N): return (rmax_(c,N)-rmin_(c,N))/c.A       # range of the last N candles in average days
def coil(c,k):
    if k[0]=='rest': return rest(c,k[1])>=k[2]
    if k[0]=='wid': return width(c,k[1])<=k[2]
    if k[0]=='nr': return dayinfo(c)[0]<=k[1]
    if k[0]=='ins': return dayinfo(c)[1]>0
    if k[0]=='n4': return dayinfo(c)[2]>0
    if k[0]=='n7': return dayinfo(c)[3]>0
    if k[0]=='all': return np.ones(len(c.at),bool)
def trig(c,g):
    if g[0]=='top': p=rpos(c,g[1]);return np.where(p>g[2],1,np.where(p<-g[2],-1,0))
    if g[0]=='brk': H=lag(rmax_(c,g[1]),1);L=lag(rmin_(c,g[1]),1);return np.where(c.B['c']>H,1,np.where(c.B['c']<L,-1,0))
    if g[0]=='yd': i=dayinfo(c);return np.where(c.B['c']>i[4],1,np.where(c.B['c']<i[5],-1,0))
def mk(tr,k,g,prev=False):
    def f(c):
        x=tr(c);q=coil(c,k);q=np.r_[False,q[:-1]] if prev else q;t=trig(c,g);return q&(x==1)&(t==1),q&(x==-1)&(t==-1)
    return f
if __name__=='__main__':
    p=int(sys.argv[1]);tr=T('v',.5);J=[]
    C1=[('all',)]+[('rest',N,int(N*f)) for N in(50,100,150,200) for f in(.6,.9)]+[('wid',100,w) for w in(.6,.8,1.)]+[('wid',50,w) for w in(.4,.6)]+[('nr',.6),('nr',.8),('ins',),('n4',),('n7',)]
    for k in C1:
        for g in(('top',50,.25),('top',100,.25)): J.append((f'coil {k} in {g}',mk(tr,k,g)))
        for g in(('brk',50),('brk',100),('yd',)): J.append((f'coil before {k} out {g}',mk(tr,k,g,True)))
    for n,f in J[p::4]: sh(n,run(900,f,('low',100,0.),32))
