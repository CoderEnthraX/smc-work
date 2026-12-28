"""15 years, 17 periods: forecast of every candle from a model trained only on the OTHER 16 periods. saves the forecasts. usage: loo17.py Ks part parts"""
from ic15 import *
from model import P0,label
import lightgbm as lgb
MIN=('dlt','dlq','cvddiv','skew','u_rv','late');NOT=('u_month','u_dom')
def load(Ks,step=1):
    D={}
    for e,(nm,a,b) in ALL.items():
        N,X,at,A=feats(nm,900);B=tf(nm,900);m=np.flatnonzero((B['t']>=a)&(B['t']<b));c=[j for j,n in enumerate(N) if not n.startswith(MIN) and n not in NOT]
        D[e]=(X[m][:,c],label(B,at,m,Ks),m,m+1+max(Ks)<len(at))
    return [N[j] for j in c],D
if __name__=='__main__':
    Ks=[int(x) for x in sys.argv[1].split(',')];p,P=int(sys.argv[2]),int(sys.argv[3]);N,D=load(Ks);s1=np.array([1. if n.startswith('u_') else -1. for n in N],'f4');E=list(ALL)
    for te in E[p::P]:
        i=E.index(te);tr=[e for e in E if e!=te]
        Xt=np.concatenate([D[e][0][D[e][3]][::4] for e in tr]);yt=np.concatenate([D[e][1][D[e][3]][::4] for e in tr])
        g=lgb.train(P0,lgb.Dataset(np.concatenate([Xt,Xt*s1]),np.r_[yt,-yt]),200);fc=lambda X:g.predict(X)-g.predict(X*s1);pt=abs(fc(Xt));f=fc(D[te][0])
        np.savez(f'loo/{sys.argv[1].replace(",","_")}_{te}.npz',m=D[te][2],f=f,q=np.quantile(pt,[.5,.8,.9,.95,.98]));y=D[te][1];k=D[te][3];s=abs(f)>=np.quantile(pt,.9)
        print(sys.argv[1],te,'corr %.3f'%np.corrcoef(f[k],y[k])[0,1],'strongest 10%%: n %d right %.1f%%'%((s&k).sum(),100*(np.sign(f[s&k])==np.sign(y[s&k])).mean()),flush=True)
