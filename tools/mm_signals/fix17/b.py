from base import *
r=bars('1h','2h','2026-12-29 14:00');H,L=ref16.ranges(r,'2h','Etc/UTC');st=ref16.states(r,'2h',.01,1,tz='Etc/UTC',RG=(H,L))
for i in range(len(r.c)):
    if pd.Timestamp('2026-11-21 08:00',tz='UTC')<=r.t[i]<=pd.Timestamp('2026-12-03 10:00',tz='UTC'):
        tp=L[i]+(H[i]-L[i])*.625
        print(ist(r.t[i]),r.o[i],r.h[i],r.l[i],r.c[i],'2A %.0f'%(2*r.tr[i-9:i+1].mean()),'TP %.2f'%tp,'<<<<' if abs(tp-71891)<1.5 else '')
