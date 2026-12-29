"""star signals by their place in the phase (stars of the same side in the last 10 days before) and by the result of the earlier stars; plus phase statistics. usage phase.py PERIOD"""
import sys
sys.argv=[sys.argv[0],sys.argv[1],'phase']
from acm import *
from fin import *
d_,dot,star,t_=rule();T=tr_(d_,dot,t_);s=star[T['i']];k=np.flatnonzero(s);t=T['t'][k];D=T['d'][k];n=len(k)
b4=np.array([((t<t[j])&(t>=t[j]-10*86400)&(D==D[j])).sum() for j in range(n)]);age=np.array([(t[j]-t[(t<=t[j])&(t>=t[j]-30*86400)&(D==D[j])].min())/86400 for j in range(n)])
def ln(tag,m): z=np.zeros(len(s),bool);z[k[m]]=True;print('  %-46s'%tag,txt(T,z))
print(lb);ln('all stars',np.ones(n,bool))
for a,b in((0,0),(1,2),(3,5),(6,10),(11,99)): ln('stars before it in the last 10 days: %d - %d'%(a,b),(b4>=a)&(b4<=b))
for a,b in((0,.5),(.5,2),(2,5),(5,10),(10,31)): ln('days since the first star (30 days): %.1f - %.1f'%(a,b),(age>=a)&(age<b))
# price above the first star's entry of the phase?
f=np.array([(T['x'][k[j]]-T['x'][k[np.flatnonzero((t<=t[j])&(t>=t[j]-30*86400)&(D==D[j]))[0]]])*D[j]/T['risk'][k[j]] for j in range(n)]);ln('price beyond the first star of the phase',(b4>0)&(f>0));ln('price not beyond it',(b4>0)&(f<=0))
g=np.flatnonzero(np.r_[True,np.diff(t)>10*86400]);R=[]
for a,b in zip(g,np.r_[g[1:],n]): r=(T['r'][k[a:b]]-T['c'][k[a:b]][:,None]);R.append((b-a,np.nanmean(r[:,0]) if np.isfinite(r[:,0]).any() else np.nan,np.nanmean(r[:,1]) if np.isfinite(r[:,1]).any() else np.nan))
R=np.array(R);q=np.isfinite(R[:,1]);print('  phases %d, with a plus at 1R %d, at 2R %d; phases of 1-5 stars: %d, plus at 1R %d; longer ones: %d, plus at 1R %d'%(q.sum(),(R[q,1]>0).sum(),(R[q,2]>0).sum(),(q&(R[:,0]<=5)).sum(),(R[q&(R[:,0]<=5),1]>0).sum(),(q&(R[:,0]>5)).sum(),(R[q&(R[:,0]>5),1]>0).sum()))
