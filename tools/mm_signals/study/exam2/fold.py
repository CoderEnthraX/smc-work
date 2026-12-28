"""forecasts of the 17 periods under different training schemes. fold.py tag scheme(loo|past|future|gap) horizon(s|m|l) features(all|px) part parts [key=value ...]
px = price only: no spread, no volume, no round numbers, nothing that needs minutes"""
import numpy as np,sys,lightgbm as lgb
P0=dict(objective='regression',learning_rate=.02,num_leaves=15,min_data_in_leaf=400,feature_fraction=.3,bagging_fraction=.5,bagging_freq=1,lambda_l2=50,verbose=-1,num_threads=1,seed=1)
MIN=('dlt','dlq','cvddiv','skew','u_rv','late');NOT=('u_month','u_dom');VOL=('mfi14','cmf20','dvw','dvwz','wvw','wvwz','u_volr','u_vol5','u_relv','u_spr','rnd10','rnd50','u_rnd10','u_rnd50')
def names(N,fs):
    c=[j for j,n in enumerate(N) if not n.startswith(MIN) and n not in NOT]
    if fs=='px': c=[j for j in c if N[j] not in VOL]
    return c
def train_set(E,i,scheme):
    n=len(E)
    if scheme=='loo': return [j for j in range(n) if j!=i]
    if scheme=='gap': return [j for j in range(n) if abs(j-i)>1]           # neighbours left out too
    if scheme=='past': return list(range(i))
    if scheme=='future': return list(range(i+1,n))
if __name__=='__main__':
    tag,scheme,h,fs,p,P=sys.argv[1:7];p,P=int(p),int(P);opt=dict(a.split('=') for a in sys.argv[7:]);z=np.load('m17/z.npz');X=np.load('m17/X.npy',mmap_mode='r');N=list(z['N']);E=list(z['E']);c=names(N,fs);y=z['y'+h];per=z['p'];ok=z['ok']
    s1=np.array([1. if N[j].startswith('u_') else -1. for j in c],'f4');par=dict(P0,**{k:(int(v) if v.isdigit() else float(v)) for k,v in opt.items() if k not in('rounds','step')});rounds=int(opt.get('rounds',200));step=int(opt.get('step',4))
    todo=[i for i in range(len(E)) if len(train_set(E,i,scheme))>=(3 if scheme in('past','future') else 1)]
    for i in todo[p::P]:
        tr=np.flatnonzero(np.isin(per,train_set(E,i,scheme))&ok)[::step];Xt=X[tr][:,c];yt=y[tr];g=lgb.train(par,lgb.Dataset(np.concatenate([Xt,Xt*s1]),np.r_[yt,-yt]),rounds);fc=lambda x:g.predict(x)-g.predict(x*s1)
        q=np.quantile(abs(fc(Xt)),[.5,.8,.9,.95,.98]);te=np.flatnonzero(per==i);f=fc(X[te][:,c]);np.savez(f'loo/{tag}_{E[i]}.npz',m=z['m'][te],f=f,q=q);k=ok[te];s=(abs(f)>=q[3])&k;print(tag,E[i],'corr %+.3f'%np.corrcoef(f[k],y[te][k])[0,1],'strongest 5%%: n %d right %.1f%%'%(s.sum(),100*(np.sign(f[s])==np.sign(y[te][s])).mean() if s.any() else 0),flush=True)
