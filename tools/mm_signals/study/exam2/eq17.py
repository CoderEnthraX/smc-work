"""alignment score: plain average of 'where is price in the range of ...' facts, nothing fitted. thresholds = share of all candles"""
from x17 import *
K_=np.flatnonzero(ok)
def col(n,clip=2.5):
    x=np.nan_to_num(np.asarray(X[:,N.index(n)]));s=np.sqrt((x[K_]**2).mean());return np.clip(x/s,-clip,clip)
def score(names_): return np.mean([col(n) for n in names_],0)
def thr(f): return np.tile(np.quantile(abs(f[K_]),[.5,.8,.9,.95,.98]),(len(f),1))
SETS={'day':['dpos'],'day+yday+week':['dpos','pdpos','wpos'],'day..50d':['dpos','pdpos','wpos','drng10','drng20','drng50'],'10d+20d+50d':['drng10','drng20','drng50'],'day..50d+asia+month':['dpos','pdpos','wpos','drng10','drng20','drng50','asia','mopen'],
 'day..200d':['dpos','pdpos','wpos','drng10','drng20','drng50','drng100','drng200'],'day+20d':['dpos','drng20'],'day+20d+50d':['dpos','drng20','drng50'],'yday+20d':['pdpos','drng20'],'asia+20d':['asia','drng20'],'asia+week+20d':['asia','wpos','drng20'],'dpos+asia+pdpos+asiab':['dpos','asia','pdpos','asiab'],
 'top8':['dpos','asia','pdpos','asiab','drng10','wpos','dopen','drng20'],'all32':[N[j] for j in names(N,'px') if fam(N[j]) in('daily trend (days)','daily volatility / last day','day / week levels') and not N[j].startswith('u_')]}
if __name__=='__main__':
    p,P=int(sys.argv[1]),int(sys.argv[2])
    for n in list(SETS)[p::P]:
        f=score(SETS[n]);Q=thr(f);print('%-24s'%n,line(f,Q,qs=(1,2,3)),flush=True)
