"""what would dot3 / star have shown in the last months (FxPro to 2 Oct 2026, then the user's OANDA file)"""
import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from recent import *
P,a_,nd,_=parts_(nm);d=np.sign(np.nan_to_num(y));y60=year_(nm,900,60);y120=year_(nm,900,120);sg=lambda x:np.sign(np.nan_to_num(x));c=CL(nm,900);cl=B['c'];H=rmax_(c,50);L=rmin_(c,50);q50=np.where(H>L,(cl-L)/np.maximum(H-L,1e-9)-.5,0)*d
AG=(d!=0)&(sg(y60)==d)&(sg(y120)==d);ST=AG&(abs(y)>=.8)&(C<1)&(np.nan_to_num(P['r20'],nan=-9)*d>=.1);tr=q50>=.4
T=walk_(nm,edges(AG&tr&(d>0),AG&tr&(d<0),16));g=T['t']>=u(sys.argv[1] if len(sys.argv)>1 else '2026-06-01')
print('dots since then',g.sum(),txt(T,g));print('  buys',txt(T,g&(T['d']>0)));print('  sells',txt(T,g&(T['d']<0)))
for j in np.flatnonzero(g):
    i=T['i'][j];print(ist(B['t'][i]+900),'BUY ' if T['d'][j]>0 else 'SELL','STAR' if ST[i] else 'dot ','60d %+.2f 120d %+.2f 1y %+.2f calm %.2f place20 %3.0f%% entry %.2f stop %.2f risk %.1f | 1R %s 2R %s 3R %s'%(y60[i],y120[i],y[i],C[i],100*(P['r20'][i]+.5),T['x'][j],T['x'][j]-T['d'][j]*T['risk'][j],T['risk'][j],out(T,j,0),out(T,j,1),out(T,j,2)))
day=B['day'];s=np.flatnonzero(np.r_[day[1:]!=day[:-1],True]);print('state at the day ends')
for i in s[-90::3]: print(ist(B['t'][i]),'close %.0f 60d %+.2f 120d %+.2f 1y %+.2f calm %.2f place20 %3.0f%%'%(B['c'][i],y60[i],y120[i],y[i],C[i],100*(P['r20'][i]+.5)))
