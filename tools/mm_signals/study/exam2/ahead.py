"""no look-ahead: cut the data at random times, calculate again, compare every signal of the candles that are complete at the cut"""
from noise import *
full={}
base={'OLD':lib._old(),'NEW':lib._new()}
use(base)
for nm in base:
    for lo in(0.,.6,1.):
        c=CL(nm,900);b,s=S_(lo)(c);full[nm,lo]=(c.B['t'].copy(),edges(np.asarray(b,bool),np.asarray(s,bool),32).copy())
g=np.random.default_rng(5);bad=0;n=0
for q in range(24):
    nm=('OLD','NEW')[q%2];r=base[nm];lim=np.searchsorted(r['t'],1420070400) if nm=='OLD' else len(r['t']);k=int(g.integers(300000,lim));use({nm:{x:v[:k] for x,v in r.items()}})
    for lo in(0.,.6,1.):
        c=CL(nm,900);b,s=S_(lo)(c);e=edges(np.asarray(b,bool),np.asarray(s,bool),32);m=len(e)-1;t,f=full[nm,lo]     # the last candle may be incomplete
        d=int((e[:m]!=f[:m]).sum())+int((c.B['t'][:m]!=t[:m]).sum());bad+=d;n+=int((e[:m]!=0).sum())
print('24 random cuts, signals compared',n,'different',bad)
