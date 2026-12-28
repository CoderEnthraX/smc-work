"""aligned + calm: neighbours. compact: n, 1R / 2R / 3R win and net, weekly t, periods in plus at 1R and 2R (periods with at least 8 signals)"""
from vol17 import *
def ev(nm,b,sl,st='c100',cool=16,show=True,sides=False):
    i=np.flatnonzero(edges(b,sl,cool)!=0);s=np.where(b[i],0,1);R,C=out(st);r=R[i,s];c=C[i,s];a='%-44s %-4s n%4d'%(nm,st,len(i));m=[]
    for g in(0,1,2): k=~np.isnan(r[:,g]);x=(r[:,g]-c)[k];a+=' %4.1f%%%+.2f(%+.1f)'%(100*(r[k,g]>0).mean(),x.mean(),wt_(x,T_[i][k]));m.append(x.mean())
    for g in(0,1):
        v=[np.nanmean((r[:,g]-c)[per[i]==u]) for u in range(17) if (per[i]==u).sum()>=8];a+=' | %dR + in %d of %d'%(g+1,sum(q>0 for q in v),len(v))
    if sides:
        for sd in(0,1):
            k=(s==sd);a+=' | %s %d'%(('buys','sells')[sd],k.sum())+''.join(' %.0f%%%+.2f'%(100*(r[k&~np.isnan(r[:,g]),g]>0).mean(),np.nanmean((r[:,g]-c)[k])) for g in(0,1,2))
    if show: print(a,flush=True)
    return i,s,r,c
if __name__=='__main__':
    F=dvol_defs();f=score(BASE);v=F['atr14%'];w=F['14d/250d'];w=np.where(np.isnan(w),F['14d/120d'],w);w=np.where(np.isnan(w),F['14d/60d'],w);J=[]
    for sh in(.8,.85,.9,.95):
        q=np.quantile(abs(f[K_]),sh)
        for n,x in(('any',np.ones(len(f),bool)),('range<1.0%',v<1.),('range<1.2%',v<1.2),('range<1.4%',v<1.4),('range>=1.4%',v>=1.4),('14d/250d<0.8',w<.8),('14d/250d<0.9',w<.9),('14d/250d<1.0',w<1.),('14d/250d>=1.0',w>=1.),('both <1.4% or <0.9',(v<1.4)&(w<1.1))):
            J.append(('top %d%% %s'%(round(100-100*sh),n),(f>=q)&x,(f<=-q)&x))
    p,P=int(sys.argv[1]),int(sys.argv[2])
    for n,b,s in J[p::P]: ev(n,b,s,'c100',sides=True)
