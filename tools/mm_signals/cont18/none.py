# which armed setup is alive at the moments of the EURUSD pictures (25 noisy versions of the candles)
from eng2 import *
from collections import Counter
SP=NYw((19,5),(8,12));q=tuple(float(x) for x in(2,2,0,0,50,0,1,7,0,1,0,0,0))
def f(n,moments,seeds=25):
    d=CH[n]();C={m:Counter() for m in moments}
    for sd_ in range(seeds):
        b=engm.load(d,sd_,FX.get(n),RGL[n]);p=b.p;N=len(b.c);I=lambda s:b.idx.get_loc(T('2026-12-29 '+s));al=allow(b,SP)
        ex=np.zeros(N);mx=np.zeros(N);ax=np.zeros(N);nx=np.zeros(N);ar=arrows(b.o,b.h,b.l,b.c,p[5],120,1)
        run2(b.o,b.h,b.l,b.c,p[0],p[1],p[2],p[3],p[4],p[6],400,N-1,q,al,ex,mx,ax,nx,ar)
        for m in moments:
            i=I(m);s=int(ex[i]);C[m][('CONT %+d from %s'%(np.sign(s),b.idx[abs(s)-1].strftime('%H:%M')) if s else '-', 'MAIN %d'%mx[i],'ARM %d star %s'%(ax[i],b.idx[int(nx[i])].strftime('%d %H:%M')) if ax[i] else 'no arm')]+=1
    for m in moments:print(n,'m, last closed candle',m,dict(C[m].most_common(4)))
f(5,['18:30','22:15','22:20','22:25','23:45']);f(3,['22:06','22:09']);f(15,['15:15','19:30','21:45']);f(60,['20:30','21:30']);f(1,['15:12','18:25'])
