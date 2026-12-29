from score import *
from base import log
R.__dict__.update(D30=1,AGE='swing',RX2=0)
r,st,c=go('E15m');log(r,st[:c+1],'2026-12-15')
i=704;p=c-704
for j in range(p-20,p+14):print(j-p,ist(r.t[j]),*(round(float(x[j]),5) for x in(r.o,r.h,r.l,r.c)),'swing age',j-st[j]['maj'][1],'2A %.5f'%(2*r.tr[j-9:j+1].mean()),st[j]['z'] and st[j]['z'][:5],st[j]['arm'])
