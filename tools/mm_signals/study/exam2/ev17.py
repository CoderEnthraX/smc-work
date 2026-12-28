"""short trade table for forecast tags. ev17.py tag [tag ...] ; EV_Q = which thresholds (index in 50 80 90 95 98%), EV_ST = stops"""
from exam import *
from ic15 import ALL
def joined(tag,per=None):
    F={};Q={};P={}
    for e,(nm,a,b) in (per or ALL).items():
        if not os.path.exists(f'loo/{tag}_{e}.npz'): continue
        z=np.load(f'loo/{tag}_{e}.npz');n=len(tf(nm,900)['t'])
        if nm not in F: F[nm]=np.full(n,np.nan);Q[nm]=np.full((n,5),np.inf)
        F[nm][z['m']]=z['f'];Q[nm][z['m']]=z['q'];P[e]=(nm,a,b)
    return F,Q,P
def sig(F,Q,q): return lambda c:(F[c.nm]>=Q[c.nm][:,q],F[c.nm]<=-Q[c.nm][:,q])
STS={'c100':('low',100,0.),'a8':('atr',8.),'a4':('atr',4.),'c50':('low',50,0.)}
if __name__=='__main__':
    qs=[int(x) for x in os.environ.get('EV_Q','2,3,4').split(',')];ss=os.environ.get('EV_ST','c100,a8').split(',')
    for tag in sys.argv[1:]:
        F,Q,P=joined(tag)
        for q in qs:
            for s in ss: sc('%s top %s %s'%(tag,('50%','20%','10%','5%','2%')[q],s),runx(900,sig(F,Q,q),P,stop=STS[s],cool=16))
