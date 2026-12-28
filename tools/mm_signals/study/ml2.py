"""ceiling test, honest version: raw values, buy / sell mirrored, trade side = sign of the forecast, 'strong' = above the 80% / 95% size of the forecasts on the TRAINING periods"""
from ic import *
import lightgbm as lgb
HARD=('u_month','u_dom','rnd','u_rnd')
def prep(sec,K):
    D={}
    for e,(nm,a,b) in ER.items():
        N,X,at,A=feats(nm,sec);B=tf(nm,sec);y=yr(B['t']);m=np.flatnonzero((y>=a)&(y<=b));m=m[m+1+K<len(B['o'])]
        f=np.clip((B['o'][m+1+K]-B['o'][m+1])/(at[m]*np.sqrt(K)),-3,3);D[e]=(X[m],f,B['day'][m]//7)
    keep=[j for j,n in enumerate(N) if n not in('u_month','u_dom')]
    return [N[j] for j in keep],{e:(v[0][:,keep],v[1],v[2]) for e,v in D.items()}
def side(p,f,bl,th=0.):
    s=np.where(p>th,1.,np.where(p<-th,-1.,0.));r=s*f;w=np.add.reduceat(r,np.flatnonzero(np.r_[True,bl[1:]!=bl[:-1]]));n=(s!=0).sum()
    return (r.sum()/max(n,1),w.sum()/max(np.sqrt((w**2).sum()),1e-9),n/len(f),(r[s!=0]>0).mean() if n else np.nan)
if __name__=='__main__':
    sec,K=int(sys.argv[1]),int(sys.argv[2]);N,D=prep(sec,K);S1=np.array([1. if n.startswith('u_') else -1. for n in N],'f4')
    mo=[N.index(k) for k in('emas50','emx20_50','mom34','macd')]
    P=dict(objective='regression',learning_rate=.02,num_leaves=15,min_data_in_leaf=400,feature_fraction=.3,bagging_fraction=.5,bagging_freq=1,lambda_l2=50,verbose=-1,num_threads=1,seed=1)
    pool=[]
    for te in ER:
        tr=[e for e in ER if e!=te];Xt=np.concatenate([D[e][0][::4] for e in tr]);yt=np.concatenate([D[e][1][::4] for e in tr]);f,bl=D[te][1],D[te][2]
        g=lgb.train(P,lgb.Dataset(np.concatenate([Xt,Xt*S1]),np.r_[yt,-yt]),200);fc=lambda X:g.predict(X)-g.predict(X*S1)
        pt=fc(Xt);pe=fc(D[te][0]);q=[0,np.quantile(abs(pt),.8),np.quantile(abs(pt),.95)]
        s=' | '.join('%s %+.3f (t %+.1f, %2.0f%%, win %4.1f)'%((n,)+(lambda v:(v[0],v[1],100*v[2],100*v[3]))(side(pe,f,bl,h))) for n,h in zip(('all','top20','top5'),q))
        m=sum(np.sign(D[te][0][:,j]) for j in mo);v=side(m,f,bl,3.5)
        print(sec,K,'%-5s'%te,'trees',s,'| 4 momentum agree %+.3f (t %+.1f, %2.0f%%, win %4.1f)'%(v[0],v[1],100*v[2],100*v[3]),flush=True)
