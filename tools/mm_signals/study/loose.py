# looser strong rule. usage: loose.py ALL 15 | NEW minutes ; prints wins 1R/2R/3R for the whole rule and for the ADDED signals only
import sys,warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd,numba as nb
MODE,mins=sys.argv[1],int(sys.argv[2]);R='/home/user/smc-work/tools/'
src=open('e.py').read();a=src.index('@nb.njit\ndef walk') if '@nb.njit\ndef walk' in src else src.index('def walk');a=src.rfind('@nb',0,a+1) if not src[a:].startswith('@nb') else a
exec(src[a:src.index("for nm,N in(('MINOR'")])
z=np.load('all15.npz') if MODE=='ALL' else np.load(R+'data/gold_m1_utc.npz');k=1. if MODE=='ALL' else .01
q={x:z[x]*k for x in 'ohlc'};q['t']=z['t'].astype(np.int64);q['sp']=z['sp']*k
G=dict(__name__='x');exec(open(R+'mm_signals/study/final/separate_program/rule_b.py').read().replace('900',str(mins*60)),G);c,d=G['table'](q)
lc=np.log(d['close']);s=1.2533*lc.diff().abs().rolling(60).mean().shift(1);x=np.log(c['c'])
for n in(60,120,250):c['m%d'%n]=((x-c['day'].map(lc.shift(n)))/(c['day'].map(s)*n**.5)).where(c['closed']>=250)
H=c['h'].rolling(50).max();L=c['l'].rolling(50).min();pos=np.where(H>L,(c['c']-L)/(H-L)-.5,0);M=c[['m60','m120','m250']]
E=[]
for sd,on in((1,(M.gt(0).all(axis=1)&(pos>=.4-1e-9)).values),(-1,(M.lt(0).all(axis=1)&(pos<=-.4+1e-9)).values)):
    last=-99
    for i in np.flatnonzero(on&~np.r_[False,on[:-1]]):
        if i-last>=16:E.append((i,sd));last=i
E.sort();i=np.array([e[0] for e in E]);sd=np.array([e[1] for e in E]);lr=c['last_row'].values;ok=lr[i]+1<len(q['t']);i,sd=i[ok],sd[ok]
st=np.where(sd==1,c.stop_buy.values[i],c.stop_sell.values[i]);RR=np.full((len(i),3,2),np.nan)
for n in range(len(i)):
    for k_ in(1,2,3):RR[n,k_-1]=walk(q['h'],q['l'],q['o'],q['sp'],lr[i[n]]+1,sd[n],st[n],k_,60000 if MODE=='NEW' else 4000)
y=np.abs(c.m250.values[i]);ca=c.calm.values[i];pl=c.score.values[i]*sd;tm=pd.to_datetime(c.t.values[i],unit='s');Y=tm.year.values;mo=tm.strftime('%Y-%m').values
first=c.t.values[np.argmax(c.closed.values>=250)];allm=pd.period_range(pd.Timestamp(first,unit='s'),pd.Timestamp(q['t'][-1],unit='s'),freq='M').astype(str);mid=2016 if MODE=='ALL' else 2024
W=RR[:,:,0]>0;NET=RR[:,:,0]-RR[:,:,1];V=~np.isnan(RR[:,:,0])
def r(m):
    if not m.any():return 'none'
    f=lambda mm,k:100*W[mm&V[:,k],k].mean() if (mm&V[:,k]).any() else np.nan
    return 'n %5d %6.1f/mo | %.0f / %.0f / %.0f | net %+.2f %+.2f %+.2f | 2R halves %.0f %.0f'%(m.sum(),m.sum()/len(allm),*[f(m,k) for k in range(3)],*[NET[m&V[:,k],k].mean() for k in range(3)],f(m&(Y<mid),1),f(m&(Y>=mid),1))
def full(nm,m,base):
    e=np.array([(mo[m]==x_).sum() for x_ in allm]);n26=np.array([(mo[m]==x_).sum() for x_ in allm if x_>='2026'])
    print('%-26s %s | empty months %d of %d | 2026 %d'%(nm,r(m),(e==0).sum(),len(e),n26.sum()));a_=m&~base
    if a_.any():print('%-26s %s'%('   only the ADDED ones',r(a_)))
print('==',MODE,mins,'min',allm[0],allm[-1]);S=(y>=.8)&(ca<1)&(pl>=.37);full('STRONG now',S,S)
for v in(1.1,1.2,1.3,1.5,99):full('calm < %s'%v,(y>=.8)&(ca<v)&(pl>=.37),S)
for v in(.3,.2,-9):full('place >= %s'%v,(y>=.8)&(ca<1)&(pl>=v),S)
for v in(.4,0):full('year >= %s'%v,(y>=v)&(ca<1)&(pl>=.37),S)
full('calm 1.2 + place .3',(y>=.8)&(ca<1.2)&(pl>=.3),S);full('calm 1.2 + place .2',(y>=.8)&(ca<1.2)&(pl>=.2),S);full('any 2 of 3',((y>=.8).astype(int)+(ca<1)+(pl>=.37))>=2,S)
print('calm bands (year ok, place ok)')
for lo,hi in((0,.8),(.8,.9),(.9,1),(1,1.1),(1.1,1.2),(1.2,1.3),(1.3,1.5),(1.5,9)):print('   %.1f-%.1f'%(lo,hi),r((y>=.8)&(pl>=.37)&(ca>=lo)&(ca<hi)))
print('ALL trend signals',r(y>-1));print('not strong       ',r(~S))
if MODE=='ALL' or mins==5:
    for nm,m in(('now',S),('calm<1.2',(y>=.8)&(ca<1.2)&(pl>=.37)),('calm 1.2+place .2',(y>=.8)&(ca<1.2)&(pl>=.2))):
        print(nm,' '.join('%d:%d/%.0f%%'%(v,(m&(Y==v)).sum(),100*W[m&(Y==v)&V[:,1],1].mean()) for v in sorted(set(Y[m]))))
    rg=np.random.default_rng(1);A=(y>=.8)&(ca>=1)&(ca<1.2)&(pl>=.37)
    um=sorted(set(mo));N=[W[S&V[:,1]&(mo==u),1] for u in um];B=[W[A&V[:,1]&(mo==u),1] for u in um];bs=[]
    for _ in range(3000):
        p=rg.integers(0,len(um),len(um));bs.append((100*np.concatenate([B[j] for j in p]).mean(),100*np.concatenate([N[j] for j in p]).mean()))
    print('95%% range by months, 2R: added calm 1-1.2 %s, strong now %s'%(np.percentile([b[0] for b in bs],[2.5,97.5]).round(),np.percentile([b[1] for b in bs],[2.5,97.5]).round()))
