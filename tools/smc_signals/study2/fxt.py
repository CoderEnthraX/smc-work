"""the same simple rules on 11 currency pairs (15m + 1h), none of them used to find the rules"""
import glob,numpy as np,pandas as pd;SP='/tmp/claude-0/s/626716654269/scratchpad/st31/';L=[]
for p in glob.glob(SP+'ev*[A-Z].pkl'):
    x=pd.read_pickle(p);s=int(''.join(c for c in p.split('/')[-1] if c.isdigit()));x['tf']=s;x['p']=p[-10:-4];u=x[x.sig=='smc'].sort_values('t');te=u.t.values
    j=np.searchsorted(te,x.t.values,'right')-1;k=np.maximum(j,0);x['smcn']=(j>=0)&(u.d.values[k]==x.d)&((x.t.values-te[k])/s<=20);L.append(x[x.w2.notna()&x.sig.isin(['mm bo1','mm bo2','mm bo3','mm bo1 noavg','T3 MACD cross','T1 MACD cross','T3 average 28','smc','rnd'])])
f=pd.concat(L);f['a']=f.w2*3-1-f.cost;v5=f['F vol last 5 / 50'];ny=f['F hour New York 08-12']==1
def rep(n,m,b=None):
    g=f[m];o='';
    if b is not None:z=(g.groupby('p').a.mean()>f[b&~m].groupby('p').a.mean()).sum();o='better than the rest on %d of 11'%z
    print('%-40s n%6d %4.1f/%4.1f/%4.1f%% %+.3fR (before costs %+.3f) 15m %+.3f 1h %+.3f'%(n,len(g),100*g.w1.mean(),100*g.w2.mean(),100*g.w3.mean(),g.a.mean(),(g.w2*3-1).mean(),g[g.tf==900].a.mean(),g[g.tf==3600].a.mean()),o)
for sg in('mm bo1 noavg','mm bo1','mm bo2','mm bo3','T1 MACD cross','T3 MACD cross','T3 average 28','smc','rnd'):
    b=f.sig==sg;d=b&(f.big==1);print('==',sg);rep('all',b);rep('daily trend with',d,b);rep('volume surge 1.3x',b&(v5>1.3),b);rep('New York 08-12',b&ny,b);rep('daily + surge',d&(v5>1.3),b);rep('pullback signal within 20',b&f.smcn,b) if sg!='smc' else 0;rep('daily + pullback within 20',d&f.smcn,b) if sg!='smc' else 0
