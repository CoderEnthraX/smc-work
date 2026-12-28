"""is 'calm' (daily range in % of the price) real? several definitions, table by year"""
from cond17 import *
import rules
def dvol_defs():
    """per candle of the matrix: daily ATR(14) in % of price, and the same against its own past"""
    D_={}
    from ic15 import ALL
    from feats import daily,lag,sma,trange
    from lib import tf
    R={}
    for nm in ('OLD','EJ_XAUUSD:2018:2020','NEW'):
        B=tf(nm,900);D,ix=daily(B);tr=trange(D['h'],D['l'],D['c']);pc=100*tr/D['c'];a14=lag(sma(pc,14),1);o={'atr14%':a14,'atr5%':lag(sma(pc,5),1),'atr40%':lag(sma(pc,40),1)}
        for n in(60,120,250):
            m=lag(sma(pc,n),1);o[f'14d/{n}d']=a14/m
        ab=lag(sma(np.abs(np.diff(np.log(D['c']),prepend=np.log(D['c'][0])))*100,20),1);o['absret20%']=ab
        R[nm]={k:v[ix] for k,v in o.items()}
    F={k:np.concatenate([R[ALL[e][0]][k][z['m'][per==i]] for i,e in enumerate(E)]) for k in R['OLD']};return F
if __name__=='__main__':
    F=dvol_defs();f=score(BASE);Q=thr(f)
    for q in(1,2):
        i=np.flatnonzero(edges(f>=Q[:,q],f<=-Q[:,q],16)!=0);s=(f[i]<0).astype(int);r=(np.nanmean(res('c100')[i,s],1)+np.nanmean(res('a8')[i,s],1))/2;g=~np.isnan(r);i=i[g];s=s[g];r=np.clip(r[g],-1.5,3);p=per[i]
        print('--- signals of the strongest',('50%','20%','10%')[q],len(i),'mean %+.3f'%r.mean())
        for n,v in F.items():
            x=v[i];k=~np.isnan(x);b=np.quantile(x[k],[.2,.4,.6,.8]);c=np.searchsorted(b,x);y=r.copy()
            for u in range(17): y[p==u]-=y[p==u].mean()
            t=np.array([np.corrcoef(rankdata(x[k&(p==u)]),y[k&(p==u)])[0,1]*np.sqrt((k&(p==u)).sum()) if (k&(p==u)).sum()>20 else 0 for u in range(17)]);print('%-10s borders %s | mean by fifth %s | inside years: together %+.1f, negative in %d of %d'%(n,' '.join('%.2f'%q_ for q_ in b),' '.join('%+.2f'%r[k&(c==u)].mean() for u in range(5)),t.sum()/np.sqrt((t!=0).sum()),(t<0).sum(),(t!=0).sum()))
        x=F['atr14%'][i];print('by year: daily range (median), then mean result below / above 1.2% , count')
        print('   '+' | '.join('%s %.2f%% %+.2f/%+.2f %d/%d'%(E[u],np.nanmedian(x[p==u]),r[(p==u)&(x<1.2)].mean() if ((p==u)&(x<1.2)).any() else np.nan,r[(p==u)&(x>=1.2)].mean() if ((p==u)&(x>=1.2)).any() else np.nan,((p==u)&(x<1.2)).sum(),((p==u)&(x>=1.2)).sum()) for u in range(17)))
