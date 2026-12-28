"""year by year, sides, stops, one trade at a time, monthly blocks"""
from acv import *
def yr_(nm,i,s,r,c,extra=''):
    print(nm)
    for g in(0,1,2): print('    %dR: '%(g+1)+' '.join('%s:%d %2.0f%% %+.2f'%(E[p],((per[i]==p)&~np.isnan(r[:,g])).sum(),100*np.nanmean(np.where(np.isnan(r[per[i]==p,g]),np.nan,r[per[i]==p,g]>0)) if (per[i]==p).any() else np.nan,np.nanmean((r[:,g]-c)[per[i]==p]) if (per[i]==p).any() else np.nan) for p in range(17)),flush=True)
def mt(x,t):
    w=t.astype('datetime64[s]').astype('datetime64[M]').astype(int);o=np.argsort(w,kind='stable');x=x[o];w=w[o];b=np.add.reduceat(x,np.flatnonzero(np.r_[True,w[1:]!=w[:-1]]));return b.sum()/np.sqrt((b**2).sum()),len(b)
if __name__=='__main__':
    C_=on17(calm_);f=on17(lambda q:score_(q,'raw.5',RN))
    for sh in(.1,.05):
        t=ths(f,sh);b=(f>=t)&(C_<1);s_=(f<=-t)&(C_<1)
        for st in('c100','a8','a4','c50'):
            i,s,r,c=ev(f'raw.5 8 ranges calm top {sh*100:.0f}%',b,s_,st,sides=True);print('      monthly t: '+' '.join('%.1f'%mt((r[:,g]-c)[~np.isnan(r[:,g])],T_[i][~np.isnan(r[:,g])])[0] for g in(0,1,2)))
            if st=='c100': yr_('   by year',i,s,r,c)
        # every candle inside the state, same side, in calm markets: buy / sell of any calm candle
        R,C=out('c100');k=(C_<1)&ok
        print('   any calm candle: buys',' '.join('%.1f%% %+.2f'%(100*np.nanmean(np.where(np.isnan(R[k,0,g]),np.nan,R[k,0,g]>0)),np.nanmean(R[k,0,g]-C[k,0])) for g in(0,1,2)),'| sells',' '.join('%.1f%% %+.2f'%(100*np.nanmean(np.where(np.isnan(R[k,1,g]),np.nan,R[k,1,g]>0)),np.nanmean(R[k,1,g]-C[k,1])) for g in(0,1,2)))
