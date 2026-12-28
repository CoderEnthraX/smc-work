from all import *; from eng import run,wma
print(len(c),'bars, last',t[-1],' nan',np.isnan(c).sum())
for n in (100,110,120):
    P,last,A=run(h,l,c,n); v=[(('BUY','SELL')[s<0],str(t[g])[5:16],'swing',str(t[e])[5:16]) for s,e,g in P+[(-last[0],last[1],last[2])] if g and t[g]>np.datetime64('2026-12-18')]
    print(n,v)
P,last,A=run(h,l,c,100); print('shown then removed since 18 Dec:',[(('BUY','SELL')[a[0]<0],str(t[a[1]])[5:16],'removed',str(t[a[3]])[5:16]) for a in A if a[3]>0 and t[a[1]]>np.datetime64('2026-12-18')])
pc=np.r_[c[0],c[:-1]]; tr=np.maximum(h,pc)-np.minimum(l,pc)
from base import rma
a=rma(tr,14); print('ATR14 % at the last bars',np.round(a[-4:]/c[-4:]*100,4),'ATR14 at signals',[round(a[i],3) for i in (i23,i24,i25)],'at pivots',[round(a[i],3) for i in (e23,e24,e25)])
m=wma(c,14); print('WMA14',[np.round(m[i-2:i+1],3) for i in (i23,i24,i25)]); print('mean of 14 closes before',[round(c[i-14:i].mean(),3) for i in (i23,i24,i25)])
print('range % :',(c[-2]-3567.93)/(3662.565-3567.93)*100,(c[-1]-3567.93)/(3662.565-3567.93)*100)
