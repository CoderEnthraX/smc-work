"""combinations of up to 4 conditions: chosen on the other years (6 blocks, leave one out), checked on the hidden block; plus machine learning. python3 comb.py base"""
import sys,numpy as np,pandas as pd,warnings;warnings.filterwarnings('ignore');SP='/tmp/claude-0/s/626716654269/scratchpad/st31/'
base=sys.argv[1];TF=(300,900,1800,3600);L=[]
for s in TF:
    g=pd.read_pickle(SP+'ev%d.pkl'%s);g=g[(g.sig==base)&g.w2.notna()].assign(tf=s);g=g[g.big==1] if 'big' in sys.argv else g;L.append(g)
f=pd.concat(L,ignore_index=True);y=pd.to_datetime(f.t,unit='s').dt.year.values;f['a']=f.w2*3-1-f.cost;a=f.a.values;tf=f.tf.values
K=[k for k in f.columns if k.startswith('F ') and f[k].notna().mean()>.9]
B=[(2004,2010),(2011,2013),(2014,2017),(2018,2021),(2022,2023),(2024,2026)];blk=np.zeros(len(f),int)
for j,(p,q) in enumerate(B):blk[(y>=p)&(y<=q)]=j
R=f.groupby('tf')[K].rank(pct=True).values      # place among the signals of its timeframe (needs no result)
C=[];N=[]
for j,k in enumerate(K):
    for b,s,n in((.5,1,'above middle'),(.5,-1,'below middle'),(.67,1,'top third'),(.33,-1,'bottom third')):
        m=(R[:,j]>b) if s==1 else (R[:,j]<=b)
        if .1<m.mean()<.9:C.append(m);N.append(k[2:]+' '+n)
for n,m in(('daily trend with',f.big==1),('daily trend not against',f.big>=0),('higher tf structure with',f.h0==1),('chart structure with',f.tr==1)):
    if .1<m.mean()<.95:C.append(m.values);N.append(n)
C=np.array(C).T;W=np.zeros(len(f))
for s in TF:W[tf==s]=1/np.sqrt((tf==s).sum())       # small timeframes do not decide alone
def sc(m):
    w=W[m];
    if len(w)<50:return -9
    x=a[m];mu=(w*x).sum()/w.sum();return mu/np.sqrt((w*w).sum()/w.sum()**2)/1.45      # t value
def search(tr,depth=4,beam=12,mn=.12):
    best=[((),tr,sc(tr))];out=[]
    for d in range(depth):
        cand={}
        for c,m,_ in best:
            for j in range(C.shape[1]):
                if j in c or any(N[j].rsplit(' ',2)[0]==N[i].rsplit(' ',2)[0] for i in c):continue
                key=tuple(sorted(c+(j,)))
                if key in cand:continue
                q=m&C[:,j]
                if q.sum()<mn*tr.sum():continue
                cand[key]=(key,q,sc(q))
        best=sorted(cand.values(),key=lambda z:-z[2])[:beam];out.append(best[0])
    return out
def rep(m):return 'n%6d (%2.0f%%) %4.1f/%4.1f/%4.1f%% %+.3fR by tf '%(m.sum(),100*m.mean(),100*f.w1[m].mean(),100*f.w2[m].mean(),100*f.w3[m].mean(),a[m].mean())+' '.join('%+.2f'%a[m&(tf==s)].mean() for s in TF)+' | by block '+' '.join('%+.2f'%a[m&(blk==b)].mean() if (m&(blk==b)).any() else '-' for b in range(6))
print('#####',base,sys.argv[2:],'conditions',C.shape[1]);al=np.ones(len(f),bool);print('base           ',rep(al));
for n in('daily trend with',):
    if n in N:print('only daily     ',rep(C[:,N.index(n)]))
OO=[np.zeros(len(f),bool) for _ in range(4)];from collections import Counter;cn=Counter()
for b in range(6):
    for d,(c,m,t) in enumerate(search(blk!=b)):
        q=(blk==b)
        for j in c:q=q&C[:,j]
        OO[d]|=q
        if d in(1,2):cn.update(N[j] for j in c)
        print('  block',B[b],d+1,'seen %+.3f hidden %+.3f'%(a[m].mean(),a[q].mean() if q.any() else np.nan),[N[j] for j in c]) if d==2 else None
for d in range(4):print('HIDDEN, %d cond. '%(d+1),rep(OO[d]))
print('  often chosen:',cn.most_common(12))
import lightgbm as lgb
p=np.zeros(len(f));X=np.c_[np.where(f[K].notna(),R,np.nan),f.big,f.h0,f.tr,f.tf]
for b in range(6):
    tr=blk!=b
    for s in range(3):p[~tr]+=lgb.LGBMRegressor(n_estimators=150,learning_rate=.02,num_leaves=8,min_child_samples=200,subsample=.7,subsample_freq=1,colsample_bytree=.4,reg_lambda=20,random_state=s,verbose=-1,n_jobs=1).fit(X[tr],np.clip(a[tr],-1.5,2)).predict(X[~tr])
z=pd.Series(p).groupby([blk,tf]).rank(pct=True).values
for c in(.5,.7,.85):print('MACHINE best %2d%%'%(100-100*c),rep(z>c))
