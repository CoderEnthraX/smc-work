from lib import *
z=np.load('ej/XAUUSD.npz');t=z['t'];c=z['c']/100.;ok=(t<1420070400)|(t>=1609459200)    # only up to 2014 and from 2021
for nm in('OLD','NEW'):
    B=tf(nm,900);
    ms=sorted({str(np.datetime64(int(x),'s'))[:7] for x in B['t'] if (x<1420070400 and x>1337000000) or (1609459200<=x<1646438400)})
    for m in ms[::1 if nm=='NEW' else 1]:
        a=np.datetime64(m+'-01','s').astype('int64');b=(np.datetime64(m,'M')+1).astype('datetime64[s]').astype('int64');k=np.flatnonzero((t>=a+86400*3)&(t<b-86400*3)&ok)
        if len(k)<200: continue
        best=[]
        for off in(0,1,2,3,4):
            u=t[k]-off*3600;j=np.searchsorted(B['t'],u);j=np.minimum(j,len(B['t'])-1);q=B['t'][j]==u;e=np.abs(B['c'][j][q]-c[k][q]);best.append((np.median(e) if q.sum()>100 else 9,off,q.mean()))
        best.sort();print(nm,m,'offset UTC+%d'%best[0][1],'median difference of the close %.3f'%best[0][0],'(next best %.2f at +%d)'%(best[1][0],best[1][1]),'candles found %.3f'%best[0][2],'level',round(float(np.median(c[k])),1))
