from eng import *
x=m1()
def tab(n,a,b):
    y=agg(x,n);r=prep(y,n);t0=pd.Timestamp(a,tz='Asia/Kolkata');t1=pd.Timestamp(b,tz='Asia/Kolkata')
    print('TF',n,'cols: time O H L C (pips*10 over 1.06) star side/age pos%');
    for i in range(len(r.c)):
        if t0<=r.t[i]<=t1:print(r.t[i].strftime('%d %H:%M'),*[int(v[i]-106000) for v in(r.o,r.h,r.l,r.c)],'s%+d a%d'%(r.sd[i],i-r.se[i]),'pos %d'%(100*(r.c[i]-r.L[i])/(r.H[i]-r.L[i])),'R %d-%d'%(r.L[i]-106000,r.H[i]-106000))
tab(60,'2026-12-29 17:00','2026-12-30 14:00');tab(120,'2026-12-29 17:00','2026-12-30 14:00');tab(240,'2026-12-29 11:00','2026-12-30 14:00');tab(30,'2026-12-29 20:00','2026-12-30 14:00')
