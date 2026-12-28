"""rank correlation of every signed measurement with the move of the next K candles, tested by 5-day blocks. chosen on 2011-14 + 2021-23, checked on 2024-26 (2015-18 stays hidden)"""
from feats import *
import sys,warnings;warnings.filterwarnings('ignore')
from scipy.stats import rankdata
def yr(t): return t.astype('datetime64[s]').astype('datetime64[Y]').astype(int)+1970
ER={'11-12':('OLD',2011,2012),'13-14':('OLD',2013,2014),'21':('NEW',2021,2021),'22':('NEW',2022,2022),'23':('NEW',2023,2023),'24-26':('NEW',2024,2026)}
def run(sec,Ks):
    res={}
    for e,(nm,a,b) in ER.items():
        N,X,at,A=feats(nm,sec);B=tf(nm,sec);y=yr(B['t']);m=np.flatnonzero((y>=a)&(y<=b));bl=(B['day'][m]//7)
        ob=np.flatnonzero(np.r_[True,bl[1:]!=bl[:-1]])
        Fw=[]
        for K in Ks:
            j=np.minimum(m+1+K,len(B['o'])-1);f=(B['o'][j]-B['o'][np.minimum(m+1,len(B['o'])-1)])/(at[m]*np.sqrt(K));f=np.clip(f,-3,3);f-=f.mean();Fw.append(f)
        for q,na in enumerate(N):
            if na.startswith('u_'): continue
            x=X[m,q];g=~np.isnan(x)
            if g.mean()<.5: continue
            r=np.zeros(len(x));r[g]=rankdata(x[g])/g.sum()-.5;r[g]-=r[g].mean()
            for K,f in zip(Ks,Fw):
                p=r*f;w=np.add.reduceat(p,ob);t=w.sum()/np.sqrt((w**2).sum());ic=p[g].sum()/np.sqrt((r[g]**2).sum()*(f[g]**2).sum())
                res.setdefault((na,K),{})[e]=(ic,t)
    return res
if __name__=='__main__':
    sec=int(sys.argv[1]);Ks=[int(x) for x in sys.argv[2].split(',')];R=run(sec,Ks);se=['11-12','13-14','21','22','23']
    for K in Ks:
        L=[]
        for (na,k),v in R.items():
            if k==K and len(v)==6:
                z=sum(v[e][1] for e in se)/np.sqrt(5);L.append((z,na,v))
        L.sort(key=lambda x:-abs(x[0]));n=len(L);hold=sum(np.sign(z)==np.sign(v['24-26'][1]) for z,na,v in L[:20])
        print(f'--- candles {sec}s, next {K} candles: {n} measurements; strongest 14 of the search years (z = all search years together); same direction in 2024-26: {hold} of the top 20')
        for z,na,v in L[:14]: print('  %-9s z %+5.1f | '%(na,z)+' '.join('%s %+.3f(%+.1f)'%(e,*v[e]) for e in ER))
