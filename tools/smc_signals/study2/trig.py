"""the average 14 replaced by other triggers (Minor swing 120, BO distance 1 and 3 ATR)"""
import pandas as pd,numpy as np;SP='/tmp/claude-0/s/626716654269/scratchpad/st31/'
X={s:pd.read_pickle(SP+'ev%d.pkl'%s) for s in(300,900,1800,3600)}
def q(g):
    g=g[g.w2.notna()];a=g.w2*3-1-g.cost;return '%5d %4.1f%% %+.3f'%(len(g),100*g.w2.mean(),a.mean())
for bt in(0,1):
  for bo in(1,3):
    print('--- BO',bo,'ATR','| only with the daily trend' if bt else '| all');N=['mm bo%d'%bo,'mm bo%d noavg'%bo]+[x for x in X[900].sig.unique() if x.startswith('T%d '%bo)]
    R=[]
    for n in N:
        r=[X[s][(X[s].sig==n)&((X[s].big==1)|(not bt))] for s in X];R.append((np.mean([(g.w2*3-1-g.cost).mean() for g in r]),n,' | '.join(q(g) for g in r)))
    for m,n,t in sorted(R,reverse=True):print('%+.3f %-26s %s'%(m,n,t))
