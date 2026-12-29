"""learn the formula on ~58 other futures markets (gold and the precious metals left out, and also the test years left out), test on gold daily closes"""
import sys
from law import *
import lightgbm as lgb
from sklearn.linear_model import Ridge
OUT={'GOLD','GOLD_micro','SILVER','SILVER-mini','PLAT','PALLAD'}
SG=[f'p{k}' for k in(3,5,10,20,50,100,200,250)]+[f'm{k}' for k in(1,2,3,5,10,20,40,60,120,250)]
def names_u(m): return [k for k in m['F'] if k.startswith('u_')]
M=[m for m in allm() if m['n'] not in OUT];G=calc('GOLD');UN=names_u(G);print(len(M),'markets to learn from:',' '.join(m['n'] for m in M))
def mat(m):
    A=np.stack([np.clip(np.nan_to_num(m['F'][k]),-6,6) for k in SG],1);U=np.stack([np.clip(np.nan_to_num(m['F'][k]),-3,3) for k in UN],1);k=np.isfinite(m['F']['p250'])&np.isfinite(m['F']['u_v14_250'])&np.isfinite(m['F']['m250'])&(m['F']['sd']>0);return A,U,k
XM=[mat(m) for m in M];AG,UG,kG=mat(G);yG=G['y'];tG=G['t']
def years(t): return t.astype('datetime64[Y]').astype(int)+1970
def lin_x(A,U): return np.concatenate([A]+[A*U[:,[UN.index(q)]] for q in('u_v14_250','u_w60','u_w20')],1)
def fit_pred(h,kind,test,step=1):
    """train without the test years; prediction for gold (odd function: mirrored market = mirrored prediction)"""
    A=[];U=[];Y=[];W=[]
    for m,(a,u,k) in zip(M,XM):
        y=m['y'][h];q=k&~np.isnan(y)&~np.isin(years(m['t']),test);q=np.flatnonzero(q)[::step];A.append(a[q]);U.append(u[q]);Y.append(y[q])
    A=np.concatenate(A);U=np.concatenate(U);Y=np.concatenate(Y)
    if kind=='lin':
        X=lin_x(A,U);s=np.sqrt((X**2).mean(0));f=lambda a,u:np.clip(lin_x(a,u)/s,-4,4);r=Ridge(alpha=len(X)*.02,fit_intercept=False).fit(f(A,U),Y);return r.predict(f(AG,UG)),r
    X=np.concatenate([np.c_[A,U],np.c_[-A,U]]);Y2=np.r_[Y,-Y];d=lgb.Dataset(X,Y2,free_raw_data=True);b=lgb.train(dict(objective='regression',num_leaves=15,learning_rate=.03,min_data_in_leaf=2000,feature_fraction=.5,bagging_fraction=.5,bagging_freq=1,verbose=-1,num_threads=2,seed=1),d,250)
    return .5*(b.predict(np.c_[AG,UG])-b.predict(np.c_[-AG,UG])),b
if __name__=='__main__':
    kind=sys.argv[1];ht=int(sys.argv[2]);yr_=years(tG);blocks=[(1975,1982),(1983,1989),(1990,1996),(1997,2003),(2004,2010),(2011,2017),(2018,2024)];P=np.full(len(tG),np.nan)
    for a,b in blocks:
        te=np.arange(a,b+1);f,mdl=fit_pred(ht,kind,te);q=np.isin(yr_,te);P[q]=f[q]
        if a==2018 and kind=='lin':
            nm=SG+[f'{x}*{u}' for u in('calm','w60','w20') for x in SG];o=np.argsort(-abs(mdl.coef_))[:14];print('biggest weights:',' '.join('%s %+.3f'%(nm[j],mdl.coef_[j]) for j in o))
    np.save(f'm17/tr_{kind}{ht}.npy',P);k=kG&np.isfinite(P);q8=np.mean([G['F'][f'p{n}'] for n in(5,10,20,50,100,200)],0);calm=G['F']['u_v14_250']<0;rule=k&(abs(q8)>=.36)&calm;star=k&(abs(q8)>=.42)&calm
    def line(lb,d,s):
        o='%-34s days %5d'%(lb,s.sum())
        for h in(1,3,5,10):
            y=yG[h]*d;v=s&~np.isnan(y);x=y[v];o+=' | %2dd %.1f%% %+.3f (%+.1f)'%(h,100*(x>0).mean(),*bt(x,tG[v],14 if h<6 else 28))
        e=[];
        for a,b in blocks: v=s&(yr_>=a)&(yr_<=b)&~np.isnan(yG[3]);e.append('%+.2f'%(yG[3]*d)[v].mean() if v.sum()>5 else '-')
        print(o,'| 3d by block',' '.join(e),flush=True)
    d=np.sign(P);dr=np.sign(q8);line('rule .36 calm',dr,rule);line('rule .42 calm',dr,star)
    for lb,n in(('as many days as rule .36',rule.sum()),('as many days as rule .42',star.sum()),('strongest 5%',int(.05*k.sum())),('strongest 2%',int(.02*k.sum()))):
        z=np.sort(abs(P[k]))[-n];line(f'{kind}{ht} {lb}',d,k&(abs(P)>=z))
    # model as a second opinion on the rule days
    z=np.where(rule,P*dr,np.nan);md=np.nanmedian(z);line('rule days, model strong half',dr,rule&(z>=md));line('rule days, model weak half',dr,rule&(z<md))
