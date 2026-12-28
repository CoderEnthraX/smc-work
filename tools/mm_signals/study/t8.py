from t7 import *
def gen2(sec,lo,hi=9.,scale=1.,D=D6,top=.25,side=1,v0=.5,lastq=500,cd=None):
    """setup with scaled windows, own trend days; side -1 = trade AGAINST the trend (mirror check)"""
    f_=(900/sec)*scale;W=[int(round(n*f_)) for n in(50,100,150,200)];n5=int(round(lastq*f_));m=max(4,int(round(50*f_)))
    def f(c):
        v=vote(c,*D);x=np.where(v>=v0,1,np.where(v<=-v0,-1,0))*side;p=rpos(c,m);r=np.maximum.reduce([np.minimum(rest(c,n)/n,3.) for n in W]);q=(r>=lo)&(r<hi)
        b=q&(x==1)&(p>top);s=q&(x==-1)&(p<-top)
        if lastq: l=last(c,n5);b&=l==1;s&=l==-1
        return b,s
    return f,W[1]
if __name__=='__main__':
    p=int(sys.argv[1]);J=[]
    for sc in(.125,.25,.5,1.,2.,4.):
        for lo in(.6,.9,1.2): f,n=gen2(900,lo,scale=sc);J.append((f'A scale {sc} rest {lo}',f,n,int(32*max(sc,.25))))
    for sc in(.125,.25,.5,2.,4.):
        D=tuple(max(1,int(round(d*sc))) for d in D6)
        for lo in(.6,.9): f,n=gen2(900,lo,scale=sc,D=tuple(sorted(set(D))));J.append((f'B scale {sc} trend scaled {D} rest {lo}',f,n,int(32*max(sc,.25))))
    for a,b in((0,.3),(.3,.6),(.6,.8),(.8,1.),(1.,1.25),(1.25,1.5),(1.5,2.),(2.,9.)): f,n=gen2(900,a,b);J.append((f'C rest {a}-{b}',f,n,32))
    for lo in(0.,.6,.9,1.2): f,n=gen2(900,lo,side=-1);J.append((f'D against the trend rest {lo}',f,n,32))
    for lo in(0.,.6,.9,1.2): f,n=gen2(900,lo,side=-1,lastq=0);J.append((f'D against the trend (no last) rest {lo}',f,n,32))
    for n,f,w,cd in J[p::4]: sh(n,run(900,f,('low',w,0.),cd))
