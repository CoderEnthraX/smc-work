"""which measurements push the forecast on the strong candles? (average push in the direction of the forecast), and the shape of each"""
from model import *
sec,Ks=900,(16,32,64);D={};N=None
for e,(nm,a,b) in ER.items():
    N,X,at,A=feats(nm,sec);B=tf(nm,sec);y=yr(B['t']);m=np.flatnonzero((y>=a)&(y<=b));c=cols(N,('daily trend (days)',));k=m+1+64<len(B['o']);D[e]=(X[m][:,c],label(B,at,m,Ks),k)
n=[N[j] for j in c];s1=np.array([1. if q.startswith('u_') else -1. for q in n],'f4')
Xt=np.concatenate([D[e][0][D[e][2]][::4] for e in D]);yt=np.concatenate([D[e][1][D[e][2]][::4] for e in D])
g=lgb.train(dict(P0,num_threads=4),lgb.Dataset(np.concatenate([Xt,Xt*s1]),np.r_[yt,-yt]),200)
Q=Xt[::12];sh=g.predict(Q,pred_contrib=True)[:,:-1]-g.predict(Q*s1,pred_contrib=True)[:,:-1];f=sh.sum(1);th=np.quantile(abs(f),.8);S_=abs(f)>=th;sg=np.sign(f)
push=(sh*sg[:,None])[S_].mean(0);o=np.argsort(-push);print('strong candles: total push %.3f'%push.sum());cum=0
for j in o[:40]:
    cum+=push[j];x=Q[S_][:,j]*(1 if n[j].startswith('u_') else sg[S_]);x=x[np.isfinite(x)];allx=Q[:,j]*(1 if n[j].startswith('u_') else 1);allx=allx[np.isfinite(allx)]
    print('  %-10s push %.4f (%2.0f%% cum) | value on strong candles 10/50/90%%: %+.2f %+.2f %+.2f | all candles: %+.2f %+.2f %+.2f'%(n[j],push[j],100*cum/push.sum(),*np.percentile(x,[10,50,90]),*np.percentile(allx,[10,50,90])))
