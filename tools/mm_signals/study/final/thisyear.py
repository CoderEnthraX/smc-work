"""the user's own chart this year (OANDA 15m, Feb - 22 Dec 2026): old arrows against the new signals, every signal counted; also by quarter"""
import io,contextlib,sys
with contextlib.redirect_stdout(io.StringIO()):
    from feed import *
from lib import arrows
nm='MIX';B=B2;M=data(nm)
def old(N_):
    A=arrows(B,N_);i=A[:,1].astype(int);d=A[:,0].astype(np.int64);k0=B['i1'][i];ok=k0<len(M['t']);i,d,k0=i[ok],d[ok],k0[ok];sp=A[ok,3];gone=A[ok,5]>=0;x=M['o'][k0];W=walk(M['h'],M['l'],M['o'],M['c'],k0,d,sp,0.,96*40,R3);risk=(x-sp)*d;v=np.isfinite(W[:,1])&(risk>0);r=np.full((len(i),3),np.nan)
    for q in range(3): h=W[:,2+q];s=W[:,0];r[:,q]=np.where(v,np.where((h>=0)&((s<0)|(h<s)),q+1.,np.where(s>=0,-1.,np.nan)),np.nan)
    return dict(i=i,d=d,t=M['t'][k0],r=r,c=np.where(v,(M['sp'][k0]+.07)/np.where(risk>0,risk,np.nan),np.nan)),gone
a,ga=old(100);b,gb=old(644);PRD=(('Feb - 22 Dec 2026',lo,u('2027-01-01')),('Feb - Apr',lo,u('2026-05-01')),('May - Jul',u('2026-05-01'),u('2026-08-01')),('Aug - Oct',u('2026-08-01'),u('2026-11-01')),('Nov - 22 Dec',u('2026-11-01'),u('2027-01-01')))
for lb,x,y_ in PRD:
    print(lb)
    for n,T,m in(('old Minor arrows',a,1),('old Major arrows',b,1),('new signals (all dots, no star)',T2,1)):
        g=(T['t']>=x)&(T['t']<y_);print('   %-32s'%n,txt(T,g),'' if T is T2 else 'deleted later %.0f%%'%(100*(ga if T is a else gb)[g].mean()))
    g=(T2['t']>=x)&(T2['t']<y_);print('      new buys ',txt(T2,g&(T2['d']>0)));print('      new sells',txt(T2,g&(T2['d']<0)))
