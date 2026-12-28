"""inside the aligned candles (strongest 20% of the 8-horizon score): which other fact separates good from bad? weekly t, periods with the same sign; result = average of 1R / 2R / 3R net, stop c100 and a8"""
from eq17 import *
from scipy.stats import rankdata
BASE=['dpos','pdpos','wpos','drng10','drng20','drng50','drng100','drng200']
def res(st):
    R,C=out(st);return R-C[:,:,None]
if __name__=='__main__':
    f=score(BASE);q=np.quantile(abs(f[K_]),float(sys.argv[1]));b=np.flatnonzero((abs(f)>=q)&ok);d=np.sign(f[b]).astype(int);s=(d<0).astype(int);y=(np.nanmean(res('c100')[b,s],1)+np.nanmean(res('a8')[b,s],1))/2;g=~np.isnan(y);b=b[g];d=d[g];s=s[g];y=np.clip(y[g],-1.5,3);p=per[b];w=T_[b]//604800;y0=y.copy()
    for z_ in range(17):
        for sd in(0,1): k=(p==z_)&(s==sd);y0[k]-=y0[k].mean() if k.any() else 0
    st=np.flatnonzero(np.r_[True,w[1:]!=w[:-1]]);L=[]
    for j in names(N,'px'):
        x=np.asarray(X[b][:,j]) if False else XB[:,j][b] if False else np.nan_to_num(X[b,j]);x=x*d if not N[j].startswith('u_') else x
        r=rankdata(x)/len(x)-.5;v=r*y0;t=np.add.reduceat(v,st);T=t.sum()/np.sqrt((t**2).sum());pp=np.array([v[p==z_].sum() for z_ in range(17)]);lo=r<-.25;hi=r>.25;L.append((T,N[j],int((np.sign(pp)==np.sign(T)).sum()),y[r<-.3].mean(),y[abs(r)<=.1].mean(),y[r>.3].mean(),float(np.quantile(x,.2)),float(np.quantile(x,.8))))
    L.sort(key=lambda v:-abs(v[0]));print('aligned candles',len(b),'mean result %+.3f'%y.mean(),'(facts tested %d)'%len(L))
    for v in [(a[1],a[0])+a[2:] for a in L[:30]]: print('  %-9s t %+5.1f same sign %2d of 17 | lowest 20%%: %+.3f  middle %+.3f  highest 20%%: %+.3f  (borders %.2f / %.2f)'%v)
