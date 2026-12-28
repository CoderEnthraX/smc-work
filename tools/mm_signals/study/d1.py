"""design questions, gold only: long trend, calm, outer part, 12h window, days in the vote. compact print: 1R / 2R / 3R win %, net R, weekly t, periods at 1R and 2R"""
from ep import *
def sc(nm,O,extra=''):
    a=[summ(O,t) for t in(1.,2.,3.)];n=a[0][1]
    print('%-46s %4d | '%(nm,n)+' | '.join('%4.1f%% %+.3f t%+.1f'%(x[2],x[3],x[4]) for x in a)+' | 1R '+' '.join('%+.2f'%q[2] for q in a[0][0])+' | 2R '+' '.join('%+.2f'%q[2] for q in a[1][0]),flush=True)
def S_(lo,hi=9.,D=D6,v0=.5,m=50,top=.25,lastq=500,extra=None,W=(50,100,150,200)):
    def f(c):
        v=vote(c,*D);x=np.where(v>=v0,1,np.where(v<=-v0,-1,0));p=rpos(c,m);r=np.maximum.reduce([np.minimum(rest(c,n)/n,3.) for n in W]);q=(r>=lo)&(r<hi);b=q&(x==1)&(p>top);s=q&(x==-1)&(p<-top)
        if lastq: l=last(c,lastq);b&=l==1;s&=l==-1
        if extra is not None: b=b&extra(c,1);s=s&extra(c,-1)
        return b,s
    return f
def lt(n,agree): return lambda c,d:(np.sign(c.B['c']-dclose(c,n))*d>0) if agree else (np.sign(c.B['c']-dclose(c,n))*d<=0)
def cal(a,b,lo,hi): return lambda c,d:(vr(c,a,b)>=lo)&(vr(c,a,b)<hi)
if __name__=='__main__':
    p=int(sys.argv[1]);J=[]
    for lo in(.6,1.):
        J.append((f'rest {lo} base',S_(lo)))
        for n in(90,120,180,250):
            for ag in(True,False): J.append((f'rest {lo} {n}-day side {"agrees" if ag else "against"}',S_(lo,extra=lt(n,ag))))
        for a,b in((14,60),(14,120),(14,250),(5,20),(5,60)):
            for l,h in((0,.9),(.9,1.1),(1.1,9)): J.append((f'rest {lo} calm {a}/{b} {l}-{h}',S_(lo,extra=cal(a,b,l,h))))
        for m in(30,40,50,70,100):
            for top in(.1,.2,.25,.3,.4): J.append((f'rest {lo} outer {top} of {m}',S_(lo,m=m,top=top)))
        for D in((10,20,40),(5,10,20),(20,40,60),(10,20,30),(15,30,60),(20,),(30,),(40,),(60,),(10,15,20,30,40,60,90,120),(20,60,120),(5,10,15,20,30,40,60)):
            for v0 in((.01,.5,1.) if len(D)>1 else(.01,)): J.append((f'rest {lo} days {D} vote>={v0}',S_(lo,D=D,v0=v0)))
        for lq in(200,300,400,500,700,1000,1500): J.append((f'rest {lo} last extreme {lq}',S_(lo,lastq=lq)))
    for n,f in J[p::4]: sc(n,run2(900,f,ER))
