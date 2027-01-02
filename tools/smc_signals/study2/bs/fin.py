"""final comparison on all gold data: 15m+ = 2004-06 .. Oct 2026, below = 2011-18 + 2021-26"""
from scan import *;from pool import SE,shift;import warnings;warnings.filterwarnings('ignore')
def both(s):
    r=[load(s)]
    if s>=900:r.append(load('%dXK'%s))
    return r
def strong(f,o,m=15,l=5.,v=1.):
    i=f.i.values;c=o['B2'];V=o['v'];b=np.where(f.d.values==1,c[i],V[i]-c[i]);cv=np.r_[0.,np.cumsum(V)];av=(cv[i]-cv[i-m])/m;return (b>=l*(V[i]-b)-1e-9)&(V[i]>=v*av)
def ln(g,mo):
    a=g.a.values;return 'n%6d %5.1f/mo  %2.0f / %2.0f / %2.0f / %2.0f%%  1R %+.2f 2R %+.2f avg %+.3f +-%.2f'%(len(g),len(g)/mo,*[100*g[x].mean() for x in('w1','w2','w3','w4')],g.r1.mean(),g.r3.mean(),a.mean(),1.96*a.std()/max(1,len(a))**.5)
if __name__=='__main__':
    for s in(60,180,300)+tuple(SE[1:]):
        F=[];mo=0
        for f,o in both(s):f=f.copy();f['st']=strong(f,o);F.append(f);mo+=len(np.unique(f.t//2629800))
        f=pd.concat(F);B=f[f.k==best(s)];A=f[f.k==1];T=A[A.big==1];TB=B[B.big==1];print('== %dm'%(s//60))
        for n,g in(('1 all early arrows',A),('2 + strong arrow candle',A[A.st]),('3 early arrows + big trend',T),('4 + strong arrow candle',T[T.st]),('5 Best BO + big trend (v3.0)',TB),('6 + strong arrow candle',TB[TB.st]),('7 5 without a strong candle',TB[~TB.st])):print('  %-32s'%n,ln(g,mo))
    print('does the buy / sell split add something to the total volume? 15m-4h early arrows, arrow candle, volume / 30 before (rows <1, 1-1.5, 1.5-2.5, >2.5) x own share by candle shape (<50, 50-70, 70-85, >85%)')
    for w in(0,1):
        R=np.zeros((4,4,2))
        for s in SE[1:]:
            for f,o in both(s):
                g=f[(f.k==1)&((f.big==1)|(w==0))];i=g.i.values;V=o['v'];cv=np.r_[0.,np.cumsum(V)];x=V[i]/((cv[i]-cv[i-30])/30);b=np.where(g.d.values==1,o['B2'][i],V[i]-o['B2'][i])/V[i]
                np.add.at(R,(np.digitize(x,[1,1.5,2.5]),np.digitize(b,[.5,.7,.85])),np.c_[np.ones(len(g)),g.a.values])
        print(['all','big trend'][w]);print('\n'.join('  '.join('%+.3f (%5d)'%(r[1]/max(r[0],1),r[0]) for r in z) for z in R))
