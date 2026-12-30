from eng import *
x=m1()
def ctx(n,t,b=22,a=2):
    r=prep(agg(x,n),n);k=r.t.searchsorted(pd.Timestamp('2026-12-'+t,tz='Asia/Kolkata'));print('== TF',n,'trigger',t)
    for i in range(k-b,k+a+1):
        atr=r.tr[i-13:i+1].mean();print('>' if i==k else ' ',r.t[i].strftime('%d %H:%M'),*[int(v[i]-106000) for v in(r.o,r.h,r.l,r.c)],'M%+d a%d'%(r.sd[i],i-r.se[i]),'m%+d a%d'%(r.md[i],i-r.me[i]),'pos %d atr %d'%(100*(r.c[i]-r.L[i])/(r.H[i]-r.L[i]),atr),'star %d'%((r.l if r.sd[i]==1 else r.h)[r.se[i]]-106000))
for n,t in((1,'29 13:32'),(5,'29 18:25'),(3,'29 20:57'),(3,'29 21:00'),(5,'29 22:05'),(1,'30 01:14'),(15,'30 01:00'),(60,'30 06:30')):ctx(n,t)
