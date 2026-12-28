"""luck test with the whole search: the signals are moved by a random number of weeks (their clusters and the drift of gold stay), the best result of ALL searched rules is kept.
rules searched: 14 alignment sets x (no second fact + each of 146 facts, lower or upper half) x top 10% / 5%"""
from eq17 import *
from numba import njit
import sys
CA={}
R,C=out('c100');NR=(R-C[:,:,None])
@njit(cache=True)
def score_all(ptr,idx,sd,yy,wk,sh,n,mn):
    """weekly t of every rule for every shift"""
    m=len(ptr)-1;S_=len(sh);o=np.zeros((S_,m))
    for a in range(S_):
        for q in range(m):
            s2=0.;s1=0.;cur=-1;acc=0.;cnt=0
            for k in range(ptr[q],ptr[q+1]):
                j=idx[k]+sh[a]
                if j>=n: j-=n
                v=yy[j,sd[k]]
                if np.isnan(v): continue
                w=wk[j];cnt+=1
                if w!=cur: s2+=acc*acc;acc=0.;cur=w
                acc+=v;s1+=v
            s2+=acc*acc
            o[a,q]=s1/np.sqrt(s2) if s2>0 and cnt>=mn else 0.
    return o
if __name__=='__main__':
    seed=int(sys.argv[1]);nS=int(sys.argv[2]);nms=[N[j] for j in names(N,'px')];ptr=[0];ID=[];SD=[];LB=[]
    for sn,ss in SETS.items():
        f=score(ss)
        for sh_ in(.1,.05):
            q=np.quantile(abs(f[K_]),1-sh_);b=(f>=q);s=(f<=-q);on=np.flatnonzero(b|s);d=np.where(b[on],1,-1)
            def add(bb,sl,lb):
                e=edges(bb,sl,16);i=np.flatnonzero(e!=0);ID.append(i);SD.append((e[i]<0).astype(np.int8));ptr.append(ptr[-1]+len(i));LB.append(lb)
            add(b,s,(sn,sh_,'-'))
            XX=np.nan_to_num(X[on]) if False else None
            for n_ in nms:
                x=np.nan_to_num(np.asarray(X[:,N.index(n_)])) if (n_ not in CA) else CA[n_];CA.setdefault(n_,x);x_=x[on]*(1 if n_.startswith('u_') else d);md=np.median(x_)
                for up in(0,1):
                    g=np.zeros(len(f),bool);g[on[(x_>md) if up else (x_<md)]]=True;add(b&g,s&g,(sn,sh_,n_+(' high' if up else ' low')))
    ptr=np.array(ptr);idx=np.concatenate(ID);sd=np.concatenate(SD).astype(np.int64);n=len(per);wk=T_//604800;rng=np.random.default_rng(seed);sh=np.r_[0,rng.integers(9000,n-9000,nS)]
    yy=NR[:,:,1].astype(float);o=score_all(ptr,idx,sd,yy,wk,sh,n,300);real=o[0];mx=o[1:].max(1);j=np.argsort(-real)[:12]
    if seed==1:
        print('rules',len(LB),'signals',len(idx));print('best real rules (2R):');[print('   %-24s top %2.0f%% %-14s t %.2f'%(LB[k][0],100*LB[k][1],LB[k][2],real[k])) for k in j]
    np.savez(f'm17/luck_{seed}.npz',mx=mx,real=real,all0=o[1:,0]);print('seed',seed,'best of the shifted searches: median %.2f, 90%% %.2f, 95%% %.2f, 99%% %.2f, max %.2f'%(np.median(mx),*np.quantile(mx,[.9,.95,.99]),mx.max()),flush=True)
