"""fast experiments on the 17 known periods. cross-validation: each candle is forecast by a model that never saw its period (two different splits, averaged results)"""
import numpy as np,sys,os,lightgbm as lgb
from fold import P0,names
from rules import edges
from impf import fam
z=np.load('m17/z.npz');N=list(z['N']);E=list(z['E']);per=z['p'];ok=z['ok'];T_=z['t'];Y={k:z['y'+k] for k in 'sml'};X=np.load('m17/X.npy',mmap_mode='r')
OUT={}
def out(st):
    if st not in OUT: q=np.load(f'm17/out_{st}.npz');OUT[st]=(q['r'],q['c'])
    return OUT[st]
SPL={'odd':[i%2 for i in range(17)],'blk':[(i//3)%2 for i in range(17)]}
SG=np.array([1. if n.startswith('u_') else -1. for n in N],'f4')
def fit(tr,c,y,par={},rounds=200,wt=None):
    Xt=np.asarray(X[tr][:,c]);s1=SG[c];g=lgb.train(dict(P0,**par),lgb.Dataset(np.concatenate([Xt,Xt*s1]),np.r_[y[tr],-y[tr]],weight=None if wt is None else np.r_[wt[tr],wt[tr]]),rounds);fc=lambda x:g.predict(x)-g.predict(x*s1);return g,fc,np.quantile(abs(fc(Xt)),[.5,.8,.9,.95,.98])
def cv(c,y,split='odd',par={},rounds=200,step=4,wt=None):
    """forecast + thresholds for every candle"""
    s=np.array(SPL[split])[per];f=np.zeros(len(per));Q=np.zeros((len(per),5))
    for h in(0,1):
        tr=np.flatnonzero((s!=h)&ok)[::step];te=np.flatnonzero(s==h);g,fc,q=fit(tr,c,y,par,rounds,wt);f[te]=fc(np.asarray(X[te][:,c]));Q[te]=q
    return f,Q
def wt_(x,t):
    """t-value by weeks"""
    w=t//604800;o=np.argsort(w,kind='stable');x=x[o];w=w[o];b=np.add.reduceat(x,np.flatnonzero(np.r_[True,w[1:]!=w[:-1]]));return b.sum()/max(np.sqrt((b**2).sum()),1e-9)
def trades(f,Q,q,st,cool=16):
    e=edges(f>=Q[:,q],f<=-Q[:,q],cool);i=np.flatnonzero(e!=0);R,C=out(st);s=(e[i]<0).astype(int);return i,s,R[i,s],C[i,s]
def line(f,Q,qs=(2,3),sts=('c100','a8')):
    ic=np.array([np.corrcoef(f[(per==p)&ok],Y['m'][(per==p)&ok])[0,1] for p in range(17)]);a='corr %+.3f t%+.1f'%(ic.mean(),ic.mean()/ic.std()*np.sqrt(17))
    for st in sts:
        for q in qs:
            i,s,r,c=trades(f,Q,q,st);a+=' | %s %s n%4d'%(st,('50','20','10','5','2')[q]+'%',len(i))
            for g in(0,1,2):
                k=~np.isnan(r[:,g]);x=(r[:,g]-c)[k];a+=' %2.0f%%%+.2f(%+.1f)'%(100*(r[k,g]>0).mean(),x.mean(),wt_(x,T_[i][k]))
    return a
def both(c,y,**k):
    a=[cv(c,y,s,**k) for s in SPL];return a
def rep(nm,c,y,**k):
    for s in SPL: f,Q=cv(c,y,s,**k);print('%-34s %-3s %3d facts '%(nm,s,len(c)),line(f,Q),flush=True)
if __name__=='__main__':
    p,P=int(sys.argv[1]),int(sys.argv[2]);c0=np.array(names(N,'px'));F=np.array([fam(N[j]) for j in c0]);J=[('ALL',c0)]
    for f in sorted(set(F)): J+= [('without '+f,c0[F!=f]),('only '+f,c0[F==f])]
    for n,c in J[p::P]:
        if all(N[j].startswith('u_') for j in c): continue
        rep(n,c,Y['m'])
