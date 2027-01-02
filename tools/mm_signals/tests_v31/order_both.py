import pandas as pd,numpy as np
P='/tmp/claude-0/s/626716654269/scratchpad/st31/'
sh=lambda g:'n %5d  %.0f / %.0f / %.0f%%  2R %+.3f'%(len(g),100*g.w1.mean(),100*g.w2.mean(),100*g.w3.mean(),(g.w2*3-1-g.cost).mean())
R={}
for s in(300,900,1800,3600):
    f=pd.read_pickle(P+'ev%d.pkl'%s);f=f[f.w2.notna()];b=3 if s<=1800 else 2;u=f[f.sig=='smc'].sort_values('t');a=f[f.sig=='mm bo%d'%b].sort_values('t')
    def near(x,y,k=20):
        j=np.searchsorted(y.t.values,x.t.values,'right')-1;q=np.maximum(j,0);return (j>=0)&(y.d.values[q]==x.d.values)&((x.t.values-y.t.values[q])/s<=k)
    for nm,g in(('arrow after pullback',a[near(a,u)]),('pullback after arrow',u[near(u,a)]),('arrow all',a),('pullback all',u)):
        for t in(0,1):R.setdefault((nm,t),[]).append(g[g.big==1] if t else g)
    for k in(1,2,3) :
        for z in('T%d MACD cross'%k,'mm bo%d'%k):
            g=f[f.sig==z]
            if len(g):
                for t in(0,1):R.setdefault((z,t),[]).append(g[g.big==1] if t else g)
for k,v in R.items():print(k,sh(pd.concat(v)),'|',' '.join('%+.2f(%d)'%((g.w2*3-1-g.cost).mean(),len(g)) for g in v))
