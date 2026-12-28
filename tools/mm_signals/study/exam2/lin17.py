"""which daily facts carry the simple weighted sum? weights from all periods, and the sign of each fact alone in each period"""
from x17b import *
sg=[j for j in D if not N[j].startswith('u_')];M=np.nan_to_num(np.asarray(X[:,sg]));k=np.flatnonzero(ok);sd=np.sqrt((M**2).mean(0));A=np.clip(M/sd,-2.5,2.5);NM=[N[j] for j in sg]
W={}
for a in(3000.,30000.,300000.): r=Ridge(alpha=a,fit_intercept=False).fit(A[k][::4],Y['m'][k][::4]);W[a]=r.coef_
wk=(T_//604800)
def tper(x,p):
    """weekly t of fact x times the forward move inside period p"""
    q=(per==p)&ok;v=x[q]*(Y['m'][q]);w=wk[q];b=np.add.reduceat(v,np.flatnonzero(np.r_[True,w[1:]!=w[:-1]]));return b.sum()/np.sqrt((b**2).sum())
print('fact       weight(3000 / 30000 / 300000, x1000) | t in every period '+' '.join(E))
o=np.argsort(-abs(W[30000.]))
for j in o:
    t=np.array([tper(A[:,j],p) for p in range(17)]);print('%-8s %+6.1f %+6.1f %+6.1f | all %+5.1f same sign %2d | '%(NM[j],*(1000*W[a][j] for a in W),t.sum()/np.sqrt(17),int((np.sign(t)==np.sign(t.sum())).sum()))+' '.join('%+4.1f'%x for x in t))
C=np.corrcoef(A[k][::10].T);print('strongly linked facts (corr > 0.8):',[(NM[i],NM[j],round(C[i,j],2)) for i in range(len(NM)) for j in range(i) if abs(C[i,j])>.8])
