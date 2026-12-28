from lib import *
import datetime as dt
z=np.load('ej/XAUUSD.npz');t=z['t'];c=z['c']/100.
for nm,ws in(('OLD',('2012-10-29','2013-03-11','2013-03-18','2013-03-25','2013-10-28','2014-03-10','2014-03-17','2014-03-24','2014-10-27')),('NEW',('2021-03-15','2021-03-22','2021-11-01','2021-10-25'))):
    B=tf(nm,900)
    for w in ws:
        a=int(np.datetime64(w,'s').astype('int64'));k=np.flatnonzero((t>=a+3600*4)&(t<a+86400*4+3600*18));best=[]
        for off in(1,2,3,4):
            u=t[k]-off*3600;j=np.minimum(np.searchsorted(B['t'],u),len(B['t'])-1);q=B['t'][j]==u;e=np.abs(B['c'][j][q]-c[k][q]);best.append((float(np.median(e)),off))
        best.sort();print(nm,'week from',w,'UTC+%d'%best[0][1],'diff %.3f next %.2f'%(best[0][0],best[1][0]))
