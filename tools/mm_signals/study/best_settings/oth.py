# same settings on other markets (15m candles; 15m,1h,4h charts). cost = that market's spread + commission
import sys,os,glob;os.environ['EXAM']='1';import numpy as np,pandas as pd;import eng2 as E
import lib
acc={}
def ser(name):
    def f(sec):
        p=lib.data('EJ_%s:2000:2100'%name);com=lib.EJS[name][2];t=p['t'];g=t//sec if sec<=3600 else (p['ny']-61200)//sec
        s=np.r_[0,np.flatnonzero(np.diff(g))+1];e=np.r_[s[1:],len(t)];k=1e3/np.median(p['c'])      # price scaled so .07 in the scorer becomes this market's commission
        o,h,l,c=[p[x]*k for x in 'ohlc'];sp=(p['sp']+com)*k-.07
        return [(t,o,h,l,sp,s,e,o[s],np.maximum.reduceat(h,s),np.minimum.reduceat(l,s),c[e-1])]
    return f
for nm in [n for n in lib.EJS if n!='XAUUSD' and os.path.exists('../acc/ej/%s.npz'%n)]:
    for sec in(900,3600,14400):
        E.series=ser(nm);G=E.grid(sec,NS=[20,30,60,120,360],AV=[14],BO=[1,2,3,4,5,6])[:,0,0].sum(2);acc.setdefault(sec,[]).append((nm,G))
m=lambda q:(q[2]/q[0]+q[5]/q[3]+q[8]/q[6])/3
for sec in acc:
    T=sum(g for _,g in acc[sec]);print('==',sec//60,'min',len(acc[sec]),'markets: 2R win / avg net R / n   for BO 1 2 3 4 5 6')
    for i,N in enumerate([20,30,60,120,360]):print('  N%d '%N+' | '.join('%.1f%% %+.3f %d'%(100*T[i,j,4]/T[i,j,3],m(T[i,j]),T[i,j,9]) for j in range(6)))
    print('  N120, BO3 better than BO1 in',sum(m(g[3,2])>m(g[3,0]) for _,g in acc[sec]),'of',len(acc[sec]),' N30 BO4>BO1',sum(m(g[1,3])>m(g[1,0]) for _,g in acc[sec]))
