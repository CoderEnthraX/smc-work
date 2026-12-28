"""neighbours of the frozen candidate: border, calm border, calm windows, pause, late entry, day start; and other timeframes"""
from acy import *
from acm import walk_,wt
def show(lb,b,s_,st='c100',cool=16): return ev(lb,b,s_,st,cool)
if __name__=='__main__':
    w=sys.argv[1];f=on17(lambda q:score_(q,'raw.5',RN));C_=on17(calm_)
    if w=='border':
        for t in(.28,.31,.34,.36,.37,.38,.40,.42,.44,.46): show(f'border {t} calm<1',(f>=t)&(C_<1),(f<=-t)&(C_<1))
    if w=='calm':
        for cb in(.7,.8,.85,.9,.95,1.,1.05,1.1,1.2,1.5): show(f'border .37 calm<{cb}',(f>=.37)&(C_<cb),(f<=-.37)&(C_<cb))
        for n,m in((5,120),(5,250),(10,120),(10,250),(20,120),(20,250),(40,250),(14,60),(14,120)):
            q=on17(lambda a:calm_(a,n,m));show(f'border .37 calm {n}d/{m}d<1',(f>=.37)&(q<1),(f<=-.37)&(q<1))
    if w=='pause':
        for co in(1,4,8,16,32,64,96,192): show(f'border .37 calm<1 pause {co} candles',(f>=.37)&(C_<1),(f<=-.37)&(C_<1),cool=co)
        b=(f>=.37)&(C_<1);s_=(f<=-.37)&(C_<1);e=edges(b,s_,16);R,C=out('c100')
        for dl in(0,1,2,4,8,16,32):
            i=np.flatnonzero(e!=0);s=(e[i]<0).astype(int);j=np.minimum(i+dl,len(e)-1);k=per[i]==per[j];r=R[j,s][k];c=C[j,s][k];print('   entered %2d candles late: '%dl+' '.join('%.1f%% %+.2f'%(100*np.nanmean(np.where(np.isnan(r[:,g]),np.nan,r[:,g]>0)),np.nanmean(r[:,g]-c)) for g in(0,1,2)),flush=True)
