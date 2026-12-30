from s1 import *
x=a3b.patched()
def pr(n,a,b,r):
    for i in range(tm(r,a),tm(r,b)+1):
        e=r.se[i];s=r.sd[i];print(n,r.t[i].strftime('%d %H:%M'),*['%6.1f'%((v[i]-106000)/10) for v in(r.o,r.h,r.l,r.c)],'side',s,'star',r.t[e].strftime('%d %H:%M'),'%.1f'%((r.l if s==1 else r.h)[e]/10-10600),'gap %.1f'%(abs((r.l[i]-r.l[e]) if s==1 else r.h[e]-r.h[i])/10),'atr %.1f'%(r.at[i]/10),r.S.get(i))
for n in TF:
    r=load2(n,None)
    for K,KC in((10,5),(10,6)):
        run2(r,max(362,len(r.c)-BK[n]),K=K,KC=KC,RA=0,AB=0,npip=.6)
        print(n,K,KC,' | '.join('%s%+d %s %d/%d>%s'%(x['k'],x['d'],r.t[x['t']].strftime('%d %H:%M'),x['en']-106000,x['sl']-106000,(r.t[x['x']].strftime('%d %H:%M')+x['r'] if 'x' in x else 'open')) for x in r.T if r.t[x.get('x',-1)]>=pd.Timestamp('2026-12-29 10:00',tz='Asia/Kolkata')))
    if n==1:pr(n,'29 13:22','29 13:36',r)
    if n==3:pr(n,'29 20:36','29 21:09',r)
    if n==5:pr(n,'29 13:20','29 13:45',r);pr(n,'29 17:55','29 18:35',r);pr(n,'29 21:20','29 22:15',r)
    if n==15:pr(n,'29 21:15','30 01:30',r)
