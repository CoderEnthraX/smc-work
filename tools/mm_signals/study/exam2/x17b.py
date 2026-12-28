from x17 import *
c0=names(N,'px');Fm={j:fam(N[j]) for j in c0};g=lambda *f:np.array([j for j in c0 if Fm[j] in f]);ix=lambda *n:np.array([N.index(q) for q in n])
DT=g('daily trend (days)');LD=g('daily volatility / last day');LV_=g('day / week levels');HR=g('hour');D=np.concatenate([DT,LD,LV_]);H=ix('rng50','rng200','dmi','er30','emx20_50','u_atr_r','wick3')
from sklearn.linear_model import Ridge
def lin(c,y,split,alpha=3000.,step=4,inter=False):
    s=np.array(SPL[split])[per];f=np.zeros(len(per));Q=np.zeros((len(per),5));sg=[j for j in c if not N[j].startswith('u_')];M=np.nan_to_num(np.asarray(X[:,sg]))
    for h in(0,1):
        tr=np.flatnonzero((s!=h)&ok)[::step];te=np.flatnonzero(s==h);sd=np.sqrt((M[tr]**2).mean(0));A=np.clip(M/sd,-2.5,2.5);r=Ridge(alpha=alpha,fit_intercept=False).fit(A[tr],y[tr]);p=r.predict(A);f[te]=p[te];Q[te]=np.quantile(abs(p[tr]),[.5,.8,.9,.95,.98])
    return f,Q
if __name__=='__main__':
    p,P=int(sys.argv[1]),int(sys.argv[2]);J=[]
    J.append(('D = days + last day + levels',D,{}));J.append(('D + hour',np.r_[D,HR],{}));J.append(('days + last day',np.r_[DT,LD],{}));J.append(('D + few hourly',np.r_[D,H],{}))
    J.append(('D leaves 7',D,dict(par=dict(num_leaves=7))));J.append(('D leaves 4, 300 trees',D,dict(par=dict(num_leaves=4),rounds=300)));J.append(('D leaves 31',D,dict(par=dict(num_leaves=31))));J.append(('D 100 trees',D,dict(rounds=100)));J.append(('D 500 trees',D,dict(rounds=500)));J.append(('D min leaf 2000',D,dict(par=dict(min_data_in_leaf=2000))))
    J.append(('D linear 3000','lin',3000.));J.append(('D linear 30000','lin',30000.))
    J.append(('D target 8-16','y','s'));J.append(('D target 96-192','y','l'))
    for n,c,k in J[p::P]:
        if isinstance(c,str) and c=='lin':
            for s in SPL: f,Q=lin(D,Y['m'],s,k);print('%-34s %-3s %3d facts '%(n,s,len(D)),line(f,Q),flush=True)
        elif isinstance(c,str): rep(n,D,Y[k])
        else: rep(n,c,Y['m'],**k)
