"""does it help when related markets (same group, itself left out) trend the same way? other markets first, gold as test"""
import sys
from law import *
PM={'GOLD','GOLD_micro','SILVER','SILVER-mini','PLAT','PALLAD'}
M={m['n']:m for m in allm()}
def st(m):
    F=m['F'];q=np.mean([F[f'p{n}'] for n in(5,10,20,50,100,200)],0);return q,F['m250'],F['u_v14_250']<0
SER={n:dict(zip(('q','m','c'),st(m)),t=m['t']) for n,m in M.items()}
def mates(n):
    g=[k for k,v in GR.items() if n in v.split()][0];return [x for x in GR[g].split() if x!=n and x in M and not (n=='GOLD' and x=='GOLD_micro')]
def at(x,key,t):
    """value of another market on the same date (last known, at most 5 days old)"""
    s=SER[x];i=np.searchsorted(s['t'],t,side='right')-1;ok=i>=0;j=np.maximum(i,0);ok&=(t-s['t'][j])<=np.timedelta64(5,'D');return np.where(ok,np.nan_to_num(s[key][j],nan=np.nan),np.nan)
def facts_(n):
    m=M[n];s=SER[n];d=np.sign(np.nan_to_num(s['q']));k=(abs(s['q'])>=.36)&s['c']&np.isfinite(s['m'])&(m['F']['sd']>0);t=m['t'];ms=mates(n)
    if len(ms)<2: return None
    gm=np.nanmean(np.stack([np.clip(at(x,'m',t),-3,3) for x in ms]),0)*d;gq=np.nanmean(np.stack([at(x,'q',t) for x in ms]),0)*d;return dict(t=t,k=k&np.isfinite(gm)&np.isfinite(gq),d=d,own=s['m']*d,gm=gm,gq=gq,y={h:m['y'][h]*d for h in(1,5,10)},n=n)
import warnings;warnings.filterwarnings('ignore')
A=[facts_(n) for n in M if n not in PM];A=[a for a in A if a]
def pool_(sel,h):
    T=np.concatenate([a['t'][sel(a)&~np.isnan(a['y'][h])] for a in A]);Y=np.concatenate([a['y'][h][sel(a)&~np.isnan(a['y'][h])] for a in A]);return '%6d %+.3f (%+.1f)'%(len(Y),*mean_t(T,Y,14 if h<6 else 28))
G=facts_('GOLD');gt=lambda sel,h:(lambda k:'%5d %.1f%% %+.3f (%+.1f)'%(k.sum(),100*(G['y'][h][k]>0).mean(),*bt(G['y'][h][k],G['t'][k],14 if h<6 else 28)))(sel(G)&~np.isnan(G['y'][h]))
print('gold mates',mates('GOLD'))
for lb,sel in(('all rule days',lambda a:a['k']),('group 1-year agrees >= .5',lambda a:a['k']&(a['gm']>=.5)),('group 1-year between',lambda a:a['k']&(a['gm']>=0)&(a['gm']<.5)),('group 1-year against',lambda a:a['k']&(a['gm']<0)),
  ('own 1y >= .8',lambda a:a['k']&(a['own']>=.8)),('own 1y >= .8, group agrees >= .5',lambda a:a['k']&(a['own']>=.8)&(a['gm']>=.5)),('own 1y >= .8, group < .5',lambda a:a['k']&(a['own']>=.8)&(a['gm']<.5)),
  ('own 1y >= .8, group place >= .2',lambda a:a['k']&(a['own']>=.8)&(a['gq']>=.2)),('own 1y >= .8, group place < .2',lambda a:a['k']&(a['own']>=.8)&(a['gq']<.2)),('own 1y >= .8, group place < 0',lambda a:a['k']&(a['own']>=.8)&(a['gq']<0))):
    print('%-34s others: 5d %s 10d %s | gold 1d %s 5d %s 10d %s'%(lb,pool_(sel,5),pool_(sel,10),gt(sel,1),gt(sel,5),gt(sel,10)),flush=True)
