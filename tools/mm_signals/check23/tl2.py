from rn5 import *
from rn6 import G6
V=('sma',14,1,1.5)
def go(n,a,seed=1,**kw):
    q=dict(K=5,KC=5,RA=0,AB=1,part=100.,gate=G6(23,None));q.update(kw)
    r=load2(n,seed);i0=max(362,len(r.c)-BK[n]);run2(r,i0,**q);i1=tm(r,a);print(n,'m',kw)
    for x in r.T:
        if x.get('x',10**9)>=i1:e=x.get('x');print('  ',x['k'],'BUY ' if x['d']==1 else 'SELL',r.t[x['t']].strftime('%d %H:%M'),'%.1f sl %.1f tp %.1f'%tuple((v-106000)/10 for v in(x['en'],x['sl'],x['tp'])),'->',(r.t[e].strftime('%d %H:%M')+' '+x['r']) if e else 'open')
    p=None;o=[]
    for i in range(i1,len(r.c)):
        s=r.S[i];k=None if s is None else(s[0],int(s[1]),round(float(s[2]-106000)/10,1))
        if k!=p and (k is None or k[0] in 'AW'):o.append(r.t[i].strftime('%d %H:%M ')+str(k))
        p=k
    print('    ',o);return r
if __name__=='__main__':
    r=go(30,'29 00:00');go(30,'29 00:00',AB=0);go(5,'29 13:00');go(5,'29 13:00',2)
    print([(r.t[i].strftime('%d %H:%M'),r.l[i]-106000,r.h[i]-106000,r.c[i]-106000,ser(r,V)[i],r.sd[i],r.t[r.se[i]].strftime('%d %H:%M')) for i in range(tm(r,'30 00:00'),tm(r,'30 14:00'))])
