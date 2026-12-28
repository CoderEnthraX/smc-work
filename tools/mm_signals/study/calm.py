"""live measures of a calm market (only finished days) and what they do to trend signals; gold and silver"""
from other import *
@memo
def dtr(c):
    D,ix=daily(c.B);t=trange(D['h'],D['l'],D['c']);return t,D['c'],ix
@memo
def vr(c,a,b):
    """average daily range of the last a finished days / of the last b finished days"""
    t,cl,ix=dtr(c);x=sma(t,a);y=np.array([t[max(0,i-b+1):i+1].mean() for i in range(len(t))]);r=x/y;return lag(r,1)[ix]
@memo
def vp(c,a,n):
    """rank (0..1) of the average range in % of the price inside the last n finished days"""
    t,cl,ix=dtr(c);x=sma(t,a)/cl;r=np.full(len(x),np.nan)
    for i in range(len(x)):
        w=x[max(0,i-n+1):i+1];w=w[~np.isnan(w)]
        if len(w)>=20 and not np.isnan(x[i]): r[i]=(w<x[i]).mean()+.5*(w==x[i]).mean()
    return lag(r,1)[ix]
MS={'range 5d/20d':lambda c:vr(c,5,20),'range 5d/60d':lambda c:vr(c,5,60),'range 10d/60d':lambda c:vr(c,10,60),'range 14d/60d':lambda c:vr(c,14,60),'range 14d/120d':lambda c:vr(c,14,120),'range 14d/250d':lambda c:vr(c,14,250),'range 20d/250d':lambda c:vr(c,20,250),'range 1d/14d':lambda c:vr(c,1,14),'range 2d/20d':lambda c:vr(c,2,20),
    'rank 14d in 60d':lambda c:vp(c,14,60),'rank 14d in 120d':lambda c:vp(c,14,120),'rank 14d in 250d':lambda c:vp(c,14,250),'rank 5d in 60d':lambda c:vp(c,5,60),'rank 5d in 120d':lambda c:vp(c,5,120),'rank 5d in 250d':lambda c:vp(c,5,250),'rank 1d in 20d':lambda c:vp(c,1,20),'rank 1d in 60d':lambda c:vp(c,1,60)}
def ic(O,eras,m,tg):
    o={}
    for e,T in O.items():
        c=CL(eras[e][0],900);x=MS[m](c);r=rr(T,tg,False);k=~np.isnan(r)&np.isfinite(x[T['i']]);a=x[T['i'][k]];y=r[k];q=np.argsort(np.argsort(a,kind='stable'),kind='stable').astype(float);q=(q-q.mean())/q.std();y=(y-y.mean())/y.std();o[e]=(q*y).mean()*np.sqrt(len(y))
    return o
if __name__=='__main__':
    for top,lq in((0.,0),(.25,500)):
        f,w=gen2(900,0.,lastq=lq,top=top);G=run2(900,f,ER);V=run2(900,f,EK['XAG'])
        print('signals: trend, top',top,'last',lq)
        for m in MS:
            s='  %-18s'%m
            for tg in(1.,2.,3.):
                g=ic(G,ER,m,tg);v=ic(V,EK['XAG'],m,tg);s+=f' | {tg:g}R gold {sum(g.values())/6**.5:+.1f} ('+' '.join('%+.1f'%q for q in g.values())+f') silver {sum(v.values())/2:+.1f} ('+' '.join('%+.1f'%q for q in v.values())+')'
            print(s)
