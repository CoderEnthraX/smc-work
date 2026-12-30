from tl2 import *
for sd in(1,2,3):
    r=load2(15,sd);i0=362;q=dict(K=5,KC=5,RA=0,AB=1,part=100.,gate=G6(25,None),cap=250);run2(r,i0,**q);a=tm(r,'12 00:00')
    print(sd)
    for x in r.T:
        if x.get('x',10**9)>=a:e=x.get('x');print('  ',x['k'],'BUY ' if x['d']==1 else 'SELL',r.t[x['t']].strftime('%d %H:%M'),'%.1f sl %.1f tp %.1f'%tuple((v-106000)/10 for v in(x['en'],x['sl'],x['tp'])),'->',(r.t[e].strftime('%d %H:%M')+' '+x['r']) if e else 'open')
a10=pd.Series(r.tr).rolling(10).mean()*.2
for i in range(tm(r,'16 20:00'),tm(r,'17 08:00')):print(r.t[i].strftime('%d %H:%M'),'O%.1f H%.1f L%.1f C%.1f'%tuple((v-106000)/10 for v in(r.o[i],r.h[i],r.l[i],r.c[i])),'2xATR %.1f'%a10[i],'star',r.t[r.se[i]].strftime('%d %H:%M'),r.sd[i],r.S[i] and (r.S[i][0],round((r.S[i][2]-106000)/10,1)))
