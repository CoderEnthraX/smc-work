"""same rule on two price feeds: FxPro 15m candles against the user's OANDA file (OANDA from its first full day on, FxPro before it for the 250 days)"""
import lib
from yr15 import *
from rules import rmax_,rmin_,edges
O=data('OANDA');A=tf('NEW',900);t0=int(O['t'][0])+3*86400
def mix():
    k=A['t']<t0;q=O['t']>=t0;f=lambda x,y:np.r_[A[x][k],O[y][q]];return dict(t=f('t','t'),o=f('o','o'),h=f('h','h'),l=f('l','l'),c=f('c','c'),v=np.r_[A['v'][k],O['v'][q]],sp=np.r_[A['sp'][k],np.full(q.sum(),.30)])
_m0=lib._mk
lib._mk=lambda n:mix() if n=='MIX' else _m0(n)
print('OANDA candles',len(O['t']),np.datetime64(int(O['t'][0]),'s'),np.datetime64(int(O['t'][-1]),'s'));sg=lambda x:np.sign(np.nan_to_num(x))
def go(nm):
    B=tf(nm,900);P,_,nd,_=parts_(nm,900);C=calm_(nm,14,250,900);y=year_(nm,900);d=sg(y);ag=(nd>=250)&(d!=0)&(sg(year_(nm,900,60))==d)&(sg(year_(nm,900,120))==d);c=CL(nm,900);H=rmax_(c,50);L=rmin_(c,50);q=np.where(H>L,(B['c']-L)/np.maximum(H-L,1e-9)-.5,0)
    f=np.clip(score_(nm,'raw.5',RN,900),-.5,.5);st=ag&(abs(y)>=.8)&(C<1)&(f*d>=.37);T=walk_(nm,edges(ag&(q>=.4-1e-9)&(d>0),ag&(q<=-.4+1e-9)&(d<0),16),('low',100,0.),900);return B,T,st[T['i']],ag
B1,T1,s1,a1=go('NEW');B2,T2,s2,a2=go('MIX');lo,hi=t0+5*86400,u('2026-10-02T00:00')
g1=(T1['t']>=lo)&(T1['t']<hi);g2=(T2['t']>=lo)&(T2['t']<hi);A1={(int(B1['t'][i]),int(d)):j for j,(i,d) in enumerate(zip(T1['i'],T1['d'])) if g1[j]};A2={(int(B2['t'][i]),int(d)):j for j,(i,d) in enumerate(zip(T2['i'],T2['d'])) if g2[j]}
b=set(A1)&set(A2);print('signals from',np.datetime64(lo,'s'),'to',np.datetime64(hi,'s'),': FxPro',len(A1),'OANDA',len(A2),'on the same candle',len(b))
near=sum(any((t+e*900,d) in A2 for e in range(-4,5)) for t,d in A1);print('FxPro signals with an OANDA signal within 1 hour: %d of %d; the other way %d of %d'%(near,len(A1),sum(any((t+e*900,d) in A1 for e in range(-4,5)) for t,d in A2),len(A2)))
same=sum(1 for k in b for q in(0,1,2) if (T1['r'][A1[k],q]==T2['r'][A2[k],q]));print('same results among the shared signals: %d of %d (3 targets each)'%(same,3*len(b)))
i1={int(t):i for i,t in enumerate(B1['t'])};k=[(i1[int(t)],i) for i,t in enumerate(B2['t']) if lo<=t<hi and int(t) in i1];k=np.array(k);print('15m candles in both',len(k),'median close difference %.3f'%np.median(abs(B1['c'][k[:,0]]-B2['c'][k[:,1]])),'direction the same on %.2f%%'%(100*(a1[k[:,0]]==a2[k[:,1]]).mean()))
print('results FxPro',txt(T1,g1));print('results OANDA',txt(T2,g2))
