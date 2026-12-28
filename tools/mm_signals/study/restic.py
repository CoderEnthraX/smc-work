"""is the rest effect real? inside 'trend + last 5-day extreme + outer quarter' signals: rank correlation of the rest length with the result, per period, with a luck test (weeks shuffled); gold and silver"""
from other import *
def rval(c): return np.maximum.reduce([np.minimum(rest(c,n)/n,3.) for n in(50,100,150,200)])
def go(nm,eras,lastq=500,top=.25,tg=1.,stop=('low',100,0.),cool=32,side=1):
    f,w=gen2(900,0.,lastq=lastq,top=top,side=side);O=run2(900,f,eras,stop,cool);z=[];Z=[];rng=np.random.default_rng(1);txt=[]
    for e,T in O.items():
        c=CL(eras[e][0],900);r=rr(T,tg,False);k=~np.isnan(r);x=rval(c)[T['i'][k]];y=r[k]
        a=np.argsort(np.argsort(x,kind='stable'),kind='stable').astype(float);a=(a-a.mean())/a.std();q=(y-y.mean())/y.std();n=len(a);t=(a*q).mean()*np.sqrt(n);z.append(t)
        # luck test: shift the results against the rest values by whole blocks (circular), keeps the clustering
        S_=[(a*np.roll(q,s)).mean()*np.sqrt(n) for s in rng.integers(20,n-20,2000)];Z.append(S_);txt.append('%+.1f(%d)'%(t,n))
    z=sum(z)/len(z)**.5;Z=np.sum(Z,0)/len(Z)**.5;print(f'{nm:7s} {tg:g}R last {lastq} top {top} side {side:+d}: z {z:+.2f}  luck {np.mean(Z>=z)*100:.1f}%  per period',' '.join(txt),flush=True)
for tg in(1.,2.,3.):
    for lq,tp in((500,.25),(0,.25),(0,0.)): go('gold',ER,lq,tp,tg);go('silver',EK['XAG'],lq,tp,tg)
