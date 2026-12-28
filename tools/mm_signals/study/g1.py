"""plateau check: one trend measure (many look-backs) x rest, all timeframes measured in HOURS so that they can be compared. value = average next move (0.01 of the normal size), t by 5-day blocks"""
from rules import *
from feats import lag
def fwd(c,Ks):
    B=c.B;n=len(B['o']);m=np.arange(n);f=np.zeros(n)
    for K in Ks:
        j=np.minimum(m+1+K,n-1);f+=np.clip((B['o'][j]-B['o'][np.minimum(m+1,n-1)])/(c.at*np.sqrt(K)),-3,3)/len(Ks)
    f[n-max(Ks)-2:]=np.nan;return f
@njit(cache=True)
def since(x):
    r=np.empty(len(x));k=1e6
    for i in range(len(x)): k=0 if x[i] else k+1;r[i]=k
    return r
def ex(c,n):
    """candles since the last new high or low of n candles"""
    H=rmax_(c,n);L=rmin_(c,n);return since((c.B['h']>=H)|(c.B['l']<=L))
def score(c,s,f,a,b):
    w=(c.y>=a)&(c.y<=b)&~np.isnan(f);r=(s*f)[w];bl=c.B['day'][w]//7;st=np.flatnonzero(np.r_[True,bl[1:]!=bl[:-1]]);z=np.add.reduceat(r,st);k=(s[w]!=0).sum()
    return 100*r.sum()/max(k,1),z.sum()/max(np.sqrt((z**2).sum()),1e-9),100*k/len(r)
def line(nm,sec,sg,Ks):
    o=[]
    for e,(q,a,b) in ER.items(): c=C(q,sec);o.append(score(c,sg(c),fwd_(c,Ks),a,b))
    print('%-46s z %+4.1f | '%(nm,sum(v[1] for v in o)/6**.5)+' '.join('%+5.1f(%+.1f,%2.0f%%)'%v for v in o),flush=True)
_F={}
def fwd_(c,Ks):
    k=(c.nm,c.sec,Ks)
    if k not in _F:_F[k]=fwd(c,Ks)
    return _F[k]
if __name__=='__main__':
    sec=int(sys.argv[1]);h=3600//sec;d=23*h;Ks=tuple(int(x*h) for x in(4,8,16));N=25*h
    print('timeframe',sec,'window',N,'candles; next',Ks,'candles')
    for rest in(0,.5,.9):
        for days in(.25,.5,1,2,3,5,7,10,15,20,30,40,60):
            k=int(round(days*d))
            def sg(c,k=k,rest=rest):
                x=np.sign(c.B['c']-lag(c.B['c'],k));x=np.where(np.isnan(x),0,x);return np.where(ex(c,N)>=rest*N,x,0) if rest else x
            line(f'rest>={rest}xN, side of the price {days} days ago',sec,sg,Ks)
