"""trades from the leave-one-period-out forecasts on 15 years. usage: use17.py tag part parts"""
from exam import *
from ic15 import ALL
def joined(tag):
    """per data name: forecast and the threshold arrays (from each fold's own training candles)"""
    F={};Q={}
    for e,(nm,a,b) in ALL.items():
        z=np.load(f'loo/{tag}_{e}.npz');n=len(tf(nm,900)['t'])
        if nm not in F: F[nm]=np.full(n,np.nan);Q[nm]=np.full((n,5),np.inf)
        F[nm][z['m']]=z['f'];Q[nm][z['m']]=z['q']
    return F,Q
def sig(F,Q,q): return lambda c:(F[c.nm]>=Q[c.nm][:,q],F[c.nm]<=-Q[c.nm][:,q])
if __name__=='__main__':
    tag=sys.argv[1];p,P=int(sys.argv[2]),int(sys.argv[3]);F,Q=joined(tag);J=[]
    for q,n in enumerate(('top 50%','top 20%','top 10%','top 5%','top 2%')):
        for st,sn in((('low',100,0.),'100-candle stop'),(('low',50,0.),'50-candle stop'),(('atr',4.),'4 ATR'),(('atr',8.),'8 ATR')):
            for cool in(16,48): J.append((f'{n} {sn} pause {cool}',q,st,cool))
    for n,q,st,cool in J[p::P]: sc(n,runx(900,sig(F,Q,q),ALL,stop=st,cool=cool))
