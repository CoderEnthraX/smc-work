"""one continuous 15m series June 2004 - 22 Dec 2026: XK file to Dec 2020 (its 2025 has holes, see gaps.py), FxPro Jan 2021 - 2 Oct 2026, then the user's OANDA file. final design + old arrows, by year"""
import lib,json,sys
from yr15 import *
from rules import rmax_,rmin_,edges
from lib import arrows
import other
X=data('XK:2004-06:2025-09');A=tf('NEW',900);O=data('OANDA');t1=u('2021-01-03T22:00:00');t2=u('2026-10-02T21:00:00')
def whole():
    a=X['t']<t1;b=(A['t']>=t1)&(A['t']<t2);c=O['t']>=t2;f=lambda k:np.r_[X[k][a],A[k][b],O[k][c]]
    return dict(t=f('t'),o=f('o'),h=f('h'),l=f('l'),c=f('c'),v=np.r_[X['v'][a],A['v'][b],O['v'][c]],sp=np.r_[X['sp'][a],A['sp'][b],np.full(c.sum(),.30)])
_m0=lib._mk;lib._mk=lambda n:whole() if n=='ALL' else _m0(n);nm='ALL';R3=globals().get('R3',np.array([1.,2.,3.]))
sg=lambda x:np.sign(np.nan_to_num(x));B=tf(nm,900);P,_,nd,_=parts_(nm,900);C=calm_(nm,14,250,900);y=year_(nm,900);y6=year_(nm,900,60);y12=year_(nm,900,120);d=sg(y);ag=(nd>=250)&(d!=0)&(sg(y6)==d)&(sg(y12)==d);c=CL(nm,900);H=rmax_(c,50);L=rmin_(c,50);q50=np.where(H>L,(B['c']-L)/np.maximum(H-L,1e-9)-.5,0);f8=np.clip(score_(nm,'raw.5',RN,900),-.5,.5)
star=ag&(abs(y)>=.8)&(C<1)&(f8*d>=.37);T=walk_(nm,edges(ag&(q50>=.4-1e-9)&(d>0),ag&(q50<=-.4+1e-9)&(d<0),16),('low',100,0.),900);s=star[T['i']]
M=data(nm)
def old(N_):
    A_=arrows(B,N_);i=A_[:,1].astype(int);D=A_[:,0].astype(np.int64);k0=B['i1'][i];ok=(k0<len(M['t']))&(nd[i]>=250);i,D,k0=i[ok],D[ok],k0[ok];sp=A_[ok,3];gone=A_[ok,5]>=0;x=M['o'][k0];W=walk(M['h'],M['l'],M['o'],M['c'],k0,D,sp,0.,96*40,np.array([1.,2.,3.]));risk=(x-sp)*D;v=np.isfinite(W[:,1])&(risk>0);r=np.full((len(i),3),np.nan)
    for q in range(3): h=W[:,2+q];z=W[:,0];r[:,q]=np.where(v,np.where((h>=0)&((z<0)|(h<z)),q+1.,np.where(z>=0,-1.,np.nan)),np.nan)
    return dict(i=i,d=D,t=M['t'][k0],r=r,c=np.where(v,(M['sp'][k0]+.07)/np.where(risk>0,risk,np.nan),np.nan),x=x,risk=risk,k0=k0,sp=sp),gone
if __name__=='__main__':
    a,ga=old(100);b,gb=old(644);print('candles',len(B['t']),np.datetime64(int(B['t'][0]),'s'),np.datetime64(int(B['t'][-1]),'s'),'first signal',np.datetime64(int(T['t'][0]),'s'));Y=(T['t'][-1]-T['t'][0])/31557600
    for n,Z,m in(('old Minor arrows',a,np.ones(len(a['i']),bool)),('old Major arrows',b,np.ones(len(b['i']),bool)),('new DOT',T,~s),('new STAR',T,s),('new DOT + STAR',T,s|~s)): print('%-18s %4.0f a year %s'%(n,m.sum()/Y,txt(Z,m)))
    print('deleted later: Minor %.0f%%, Major %.0f%%'%(100*ga.mean(),100*gb.mean()))
    for n,m in(('STAR buys',s&(T['d']>0)),('STAR sells',s&(T['d']<0)),('DOT buys',~s&(T['d']>0)),('DOT sells',~s&(T['d']<0))): print('%-18s %4.0f a year %s'%(n,m.sum()/Y,txt(T,m)))
    yr_=lambda Z:np.array([np.datetime64(int(x),'s') for x in Z['t']]).astype('datetime64[Y]').astype(int)+1970;ya=yr_(a);yt=yr_(T)
    for yy in range(2005,2027):
        g=lambda Z,m:'%4d %s'%(m.sum(),' '.join('%3.0f'%(100*(Z['r'][m&~np.isnan(Z['r'][:,q]),q]>0).mean()) if (m&~np.isnan(Z['r'][:,q])).sum()>0 else '  -' for q in range(3)))
        print(yy,'old Minor',g(a,ya==yy),'| DOT',g(T,(yt==yy)&~s),'| STAR',g(T,(yt==yy)&s))
