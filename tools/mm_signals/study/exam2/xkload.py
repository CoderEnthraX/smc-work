"""gold 15m candles 2004-06 .. 2025-09 (github BaseMax/XAUUSD-LSTM) -> npz. Prints only counts for the years before May 2011 (second hidden exam), no prices"""
import numpy as np
T=[];P=[]
for i,x in enumerate(open('/home/user/basemax/xauusd-lstm/XAU_15m_data.csv')):
    if i==0: continue
    q=x.strip().split(';')
    if len(q)<6: print('short line',i,q);continue
    T.append(q[0].replace('.','-').replace(' ','T'));P.append([float(z) for z in q[1:6]])
t=np.array(T,'datetime64[s]').astype('int64');P=np.array(P)
o=np.argsort(t,kind='stable');print('rows',len(t),'sorted already',bool((np.diff(t)>0).all()),'time goes back or repeats',int((np.diff(t)<=0).sum()))
t=t[o];P=P[o];k=np.r_[True,np.diff(t)>0];t=t[k];P=P[k]
bad=(P[:,1]<P[:,[0,3]].max(1)-1e-9)|(P[:,2]>P[:,[0,3]].min(1)+1e-9);print('broken candles',int(bad.sum()),'not on a 15 minute mark',int((t%900!=0).sum()))
np.savez('ej/XK.npz',t=t,o=P[:,0],h=P[:,1],l=P[:,2],c=P[:,3],v=P[:,4])
y=t.astype('datetime64[s]').astype('datetime64[Y]').astype(int)+1970
print('candles per year',' '.join(f'{a}:{(y==a).sum()}' for a in np.unique(y)))
w=((t//86400)+3)%7
for a,b in((2004,2006),(2007,2008),(2009,2011),(2012,2014),(2015,2020),(2021,2025)):
    q=(y>=a)&(y<=b);h=(t[q]%86400)//3600;print(a,b,'candles by weekday Mon..Sun',np.bincount(w[q],minlength=7),'by hour',np.bincount(h,minlength=24))
g=np.diff(t)/900.
for a in np.unique(y):
    q=(y[:-1]==a);print(a,'holes inside the week: >1 candle',int(((g>1)&(g<150)&q).sum()),' > 2 h',int(((g>8)&(g<150)&q).sum()),' > 12 h',int(((g>48)&(g<150)&q).sum()),' > 4 days',int(((g>384)&q).sum()),end=' | ')
print()
