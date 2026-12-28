"""variants of the simple rule on the 17 known periods (results of every candle from m17/out_*)"""
from ac import *
from x17 import *
from ic15 import ALL
import sys
def on17(fn): return np.concatenate([fn(ALL[e][0])[z['m'][per==i]] for i,e in enumerate(E)])
K_=np.flatnonzero(ok)
def ev(nm,b,sl,st='c100',cool=16,sides=False,show=True):
    e=edges(np.asarray(b,bool),np.asarray(sl,bool),cool);i=np.flatnonzero(e!=0);s=(e[i]<0).astype(int);R,C=out(st);r=R[i,s];c=C[i,s];a='%-40s %-4s n%4d'%(nm,st,len(i));m=[]
    for g in(0,1,2): k=~np.isnan(r[:,g]);x=(r[:,g]-c)[k];a+=' %4.1f%%%+.2f(%+.1f)'%(100*(r[k,g]>0).mean(),x.mean(),wt_(x,T_[i][k]));m.append(x.mean())
    for g in(0,1):
        v=[np.nanmean((r[:,g]-c)[per[i]==u]) for u in range(17) if (per[i]==u).sum()>=8];a+=' | %dR + %d/%d'%(g+1,sum(q>0 for q in v),len(v))
    if sides:
        for sd in(0,1):
            k=(s==sd);a+=' | %s %d'%(('buys','sells')[sd],k.sum())+''.join(' %.0f%%%+.2f'%(100*(r[k&~np.isnan(r[:,g]),g]>0).mean(),np.nanmean((r[:,g]-c)[k])) for g in(0,1,2))
    if show: print(a,flush=True)
    return i,s,r,c
def ths(f,sh): return np.nanquantile(abs(f[K_]),1-sh)
if __name__=='__main__':
    p,P_=int(sys.argv[1]),int(sys.argv[2]);C_=on17(calm_);J=[]
    for kind in('rms','raw1','raw.5','vote'):
        for nm,rn in(('8 ranges',RN),('no yday',('day','week','r10','r20','r50','r100','r200')),('days only',('r10','r20','r50','r100','r200')),('day+20+50+200',('day','r20','r50','r200'))):
            for sh in(.1,.05): J.append((kind,nm,rn,sh))
    for kind,nm,rn,sh in J[p::P_]:
        f=on17(lambda q:score_(q,kind,rn));t=ths(f,sh)
        ev(f'{kind} {nm} top {sh*100:.0f}% (border {t:.3f})',f>=t,f<=-t);ev('      + calm < 1.0',(f>=t)&(C_<1),(f<=-t)&(C_<1),sides=True)
