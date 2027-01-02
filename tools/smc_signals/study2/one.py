"""removing the average / the ATR, and every reading alone: weak half against strong half, side chosen on the other years"""
import sys,numpy as np,pandas as pd,warnings;warnings.filterwarnings('ignore');SP='/tmp/claude-0/s/626716654269/scratchpad/st31/'
X={s:pd.read_pickle(SP+'ev%d.pkl'%s) for s in(300,900,1800,3600)}
net=lambda g:(g.w2*3-1-g.cost)
def ln(g):
    g=g[g.w2.notna()];a=net(g);y=g.t.values;h=np.median(y) if len(g) else 0;return 'n%6d %4.1f/%4.1f/%4.1f%% %+.3fR (%+.2f %+.2f)'%(len(g),100*g.w1.mean(),100*g.w2.mean(),100*g.w3.mean(),a.mean(),a[y<h].mean(),a[y>=h].mean())
print('== A: with / without average and ATR')
for s in X:
    for nm in X[s].sig.unique():g=X[s][X[s].sig==nm];print('%3dm %-14s all %s | HTF+daily agree %s'%(s//60,nm,ln(g),ln(g[(g.h0==1)&(g.big==1)])))
print('== B: readings. gain = strong half minus weak half in R at 2R; side + border from the other half of the years')
def test(g,k):
    g=g[g.w2.notna()&g[k].notna()];y=g.t.values;h=np.median(y);a=net(g).values;x=g[k].values;r=[];sd=[]
    for q in(y<h,y>=h):
        tr=~q;b=np.median(x[tr]);b=b if (x[tr]>b).mean()>.1 else b-1e-9;u=x>b
        if u[tr].mean() in(0,1) or u[q].mean() in(0,1):return None
        s=1 if a[tr&u].mean()>a[tr&~u].mean() else -1;r.append(s*(a[q&u].mean()-a[q&~u].mean()));sd.append(s)
    se=np.sqrt(4*a.var()/len(a));return r[0],r[1],sd,np.mean(r)/se
for fam,sel in(('smc',lambda g:g.sig=='smc'),('smc with trend',lambda g:(g.sig=='smc')&(g.h0==1)&(g.big==1)),('mm bo1',lambda g:g.sig=='mm bo1'),('mm bo1 daily agrees',lambda g:(g.sig=='mm bo1')&(g.big==1)),('rnd',lambda g:g.sig=='rnd')):
    print('---',fam);R=[]
    for k in [c for c in X[900].columns if c.startswith('F ')]:
        o=[]
        for s in X:
            g=X[s][sel(X[s])]
            o.append(test(g,k) if g[k].notna().sum()>200 else None)
        if all(z is None for z in o):continue
        z=[q for q in o if q];R.append((np.mean([q[3] for q in z]),k,o,len({tuple(q[2]) for q in z})))
    for m,k,o,_ in sorted(R,reverse=True):print('%+.2f %-32s'%(m,k[2:]),' | '.join('   -   ' if q is None else '%s%s %+.2f %+.2f'%('+-'[q[2][0]<0],'+-'[q[2][1]<0],q[0],q[1]) for q in o))
