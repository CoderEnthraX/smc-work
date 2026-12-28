"""the same rule on slightly different feeds: every minute moved by a random amount (5 / 10 cents, scaled to the price level), or 15m candles that start 5 / 10 minutes later"""
import lib
from d1 import *
import other,feats,sig,rules
def clean():
    lib.data.cache_clear();lib.tf.cache_clear();other._L.clear();sig._K.clear();rules._R.clear()
def noisy(seed,cents,shift=0):
    base={'OLD':lib._old(),'NEW':lib._new()};out={}
    for nm,r in base.items():
        g=np.random.default_rng(seed*1000+(nm=='NEW'));n=len(r['t']);s=cents/100.*r['c']/4000.*2    # cents at a gold price of 2,000 = the same share of the price in every year
        e=g.normal(0,1,(4,n))*s;o,h,l,c=[r[k]+e[j] for j,k in enumerate('ohlc')];h=np.maximum(h,np.maximum(o,c));l=np.minimum(l,np.minimum(o,c));q=dict(r,o=o,h=h,l=l,c=c)
        if shift: q['t']=r['t']+shift     # candle borders move against the prices
        out[nm]=q
    return out
def use(ov,shift=0):
    clean()
    def f(name):
        r=dict(ov[name]);t=r['t']-shift;r['ny']=t+ny_off(t);r['ld']=t+lon_off(t)
        r['day']=(r['ny']-61200)//86400;return r
    import functools
    d=functools.lru_cache(None)(f);lib.data=d
    for m in(sys.modules['other'],sys.modules['rules'],sys.modules['ic'],sys.modules['feats'],sys.modules['lib'],sys.modules['__main__'],sys.modules['t8']): 
        if hasattr(m,'data'): m.data=d
if __name__=='__main__':
    p=int(sys.argv[1]);lib.data=lib.data;T=[]
    for sd in range(p,20,3):
        ov=noisy(sd,5 if sd<10 else 10);d0=None
        use(ov)
        for lo in(.6,1.):
            O=run2(900,S_(lo),ER);a=[summ(O,t) for t in(1.,2.,3.)];print('feed',sd,'noise',5 if sd<10 else 10,'rest',lo,a[0][1],' '.join('%.1f %+.3f'%(x[2],x[3]) for x in a),flush=True)
    if p<2:
        sh_=(300,600)[p];ov=noisy(99,0,sh_);use(ov,sh_)
        for lo in(.6,1.):
            O=run2(900,S_(lo),ER);a=[summ(O,t) for t in(1.,2.,3.)];print('candles start',sh_//60,'minutes later rest',lo,a[0][1],' '.join('%.1f %+.3f'%(x[2],x[3]) for x in a),flush=True)
