"""forecast for every candle of every period from models trained ONLY on the other periods (leave one period out). 2015-18 is never touched here"""
from ic import *
from impf import fam
import lightgbm as lgb
P0=dict(objective='regression',learning_rate=.02,num_leaves=15,min_data_in_leaf=400,feature_fraction=.3,bagging_fraction=.5,bagging_freq=1,lambda_l2=50,verbose=-1,num_threads=1,seed=1)
def label(B,at,m,Ks):
    f=np.zeros(len(m))
    for K in Ks:
        j=np.minimum(m+1+K,len(B['o'])-1);f+=np.clip((B['o'][j]-B['o'][np.minimum(m+1,len(B['o'])-1)])/(at[m]*np.sqrt(K)),-3,3)/len(Ks)
    return f
def cols(N,drop): return [j for j,n in enumerate(N) if n not in('u_month','u_dom') and fam(n) not in drop]
def forecast(sec,Ks,drop=('daily trend (days)',),rounds=200,par=None,step=4,eras=ER,tag=None,keep=None):
    """returns per period: bar indices, forecast, thresholds of the training periods (50 / 80 / 90 / 95%)"""
    p=f'{S}/P_{tag}.npz' if tag else None
    if p and os.path.exists(p): return np.load(p,allow_pickle=True)['r'].item()
    D={};mx=max(Ks)
    for e,(nm,a,b) in eras.items():
        N,X,at,A=feats(nm,sec);B=tf(nm,sec);y=yr(B['t']);m=np.flatnonzero((y>=a)&(y<=b));c=cols(N,drop) if keep is None else [N.index(k) for k in keep]
        D[e]=(X[m][:,c],label(B,at,m,Ks),m,m+1+mx<len(B['o']))
    s1=np.array([1. if N[j].startswith('u_') else -1. for j in c],'f4');R={}
    for te in eras:
        tr=[e for e in eras if e!=te];Xt=np.concatenate([D[e][0][D[e][3]][::step] for e in tr]);yt=np.concatenate([D[e][1][D[e][3]][::step] for e in tr])
        g=lgb.train(dict(P0,**(par or {})),lgb.Dataset(np.concatenate([Xt,Xt*s1]),np.r_[yt,-yt]),rounds);fc=lambda X:g.predict(X)-g.predict(X*s1)
        pt=abs(fc(Xt));R[te]=(D[te][2],fc(D[te][0]),np.quantile(pt,[.5,.8,.9,.95]))
    if p: np.savez(p,r=np.array(R,dtype=object))
    return R
if __name__=='__main__':
    sec=int(sys.argv[1]);Ks=[int(x) for x in sys.argv[2].split(',')];forecast(sec,Ks,tag=sys.argv[3]);print('done',sys.argv[1:])
