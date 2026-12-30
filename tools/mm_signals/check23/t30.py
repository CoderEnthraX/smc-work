from tl2 import *
for n,a in((30,'16 12:00'),(60,'16 12:00'),(15,'16 20:00')):
  for tol in(25,27,28):
    r=load2(n,1);i0=max(362,len(r.c)-BK[n]) if n>15 else 362;q=dict(K=5,KC=5,RA=0,AB=1,part=100.,gate=G6(tol,None),cap=250);run2(r,i0,**q);a_=tm(r,a);print(n,tol)
    for x in r.T:
        if x.get('x',10**9)>=a_:e=x.get('x');print('  ',x['k'],'BUY ' if x['d']==1 else 'SELL',r.t[x['t']].strftime('%d %H:%M'),'%.1f sl %.1f tp %.1f'%tuple((v-106000)/10 for v in(x['en'],x['sl'],x['tp'])),'->',(r.t[e].strftime('%d %H:%M')+' '+x['r']) if e else 'open')
