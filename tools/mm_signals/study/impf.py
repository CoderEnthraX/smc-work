"""what do the models use? gain share by family + single measurements, and the effect of leaving a family out"""
from ml2 import *
import re
def fam(n):
    if n in('u_hour',):return 'hour'
    if n in('u_dow',):return 'weekday'
    if n.startswith(('d1','d2','d3','d4','d5','d6','dema','drng')):return 'daily trend (days)'
    if n in('dopen','dpos','pdpos','pdc','swpl','wopen','wpos','pwpos','mopen','u_drng','asia','asiab'):return 'day / week levels'
    if n in('u_dvol','u_dvr','u_nr','dclv','dbody'):return 'daily volatility / last day'
    if n.startswith(('dvw','wvw')):return 'vwap'
    if n.startswith(('mom','ema','emx','rng','rsi','macd','er','dmi','st','zz','h1','h4','streak')) :return 'momentum / trend (hours)'
    if n.startswith(('u_w','u_atr','u_er','u_adx','u_range','u_rv','u_relr','u_za','u_sa')):return 'volatility / range size'
    if n.startswith(('u_vol','u_relv','dl','mfi','cmf','cvd')):return 'volume / delta'
    if n.startswith(('rnd','u_rnd')):return 'round numbers'
    return 'candle shape / spread'
if __name__=='__main__':
    sec,K=int(sys.argv[1]),int(sys.argv[2]);N,D=prep(sec,K);S1=np.array([1. if n.startswith('u_') else -1. for n in N],'f4')
    P=dict(objective='regression',learning_rate=.02,num_leaves=15,min_data_in_leaf=400,feature_fraction=.3,bagging_fraction=.5,bagging_freq=1,lambda_l2=50,verbose=-1,num_threads=1,seed=1)
    F=np.array([fam(n) for n in N]);Z={}
    def go(cols,seed=1):
        zz=[]
        for te in ER:
            tr=[e for e in ER if e!=te];Xt=np.concatenate([D[e][0][::4][:,cols] for e in tr]);yt=np.concatenate([D[e][1][::4] for e in tr]);s1=S1[cols]
            g=lgb.train(dict(P,seed=seed),lgb.Dataset(np.concatenate([Xt,Xt*s1]),np.r_[yt,-yt]),150);fc=lambda X:g.predict(X)-g.predict(X*s1)
            th=np.quantile(abs(fc(Xt)),.8);v=side(fc(D[te][0][:,cols]),D[te][1],D[te][2],th);zz.append(v)
            if len(cols)==len(N):
                gi=g.feature_importance('gain');
                for n,x in zip(N,gi/gi.sum()):Z[n]=Z.get(n,0)+x/6
        t=np.array([v[1] for v in zz]);return '%+.2f | '%(t.sum()/np.sqrt(6))+' '.join('%+.3f(%+.1f)'%(v[0],v[1]) for v in zz)
    allc=np.arange(len(N));print(sec,K,'ALL       ',go(allc))
    fs=sorted({(sum(Z[n] for n in np.array(N)[F==f]),f) for f in set(F)},reverse=True);print('  gain share:',', '.join('%s %.0f%%'%(f,100*x) for x,f in fs));print('  top single:',', '.join('%s %.1f'%(n,100*x) for n,x in sorted(Z.items(),key=lambda x:-x[1])[:24]))
    for x,f in fs: print('  without %-28s'%f,go(allc[F!=f]),flush=True)
    for x,f in fs[:6]: print('  only    %-28s'%f,go(allc[F==f]),flush=True)
