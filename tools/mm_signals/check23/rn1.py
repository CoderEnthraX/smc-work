from new import *
import math
def nice(x):
    p=10**math.floor(math.log10(x));
    for k in(1,2,5,10):
        if k*p>=x-1e-12:return k*p
K=[(1,'29 13:32',1),(1,'29 18:42',1),(1,'30 01:14',1),(1,'30 14:03',1),(1,'30 18:39',1),(3,'29 21:00',-1),(5,'29 18:25',1),(5,'29 18:30',1),(5,'29 22:05',1),(15,'30 01:00',1),(30,'30 18:30',1),(60,'30 06:30',1),(60,'30 18:30',1),(120,'30 17:30',1),(240,'30 15:30',1)]
for n,t,s in (K if __name__=="__main__" else []):
    q=agg(n);i=q.index.get_indexer([pd.Timestamp('2026-12-'+t,tz='Asia/Kolkata')],method='nearest')[0]
    pc=q.close.shift();tr=pd.concat([q.high-q.low,(q.high-pc).abs(),(q.low-pc).abs()],axis=1).max(axis=1)
    f=lambda z:'  '.join('%6.1f'%((v-1.06)*1e4) for v in z)
    st=nice(2*tr.iloc[i-9:i+1].mean())
    print(n,t,'BUY' if s==1 else 'SELL','ATR10 %.2f step %.1f pips'%(tr.iloc[i-9:i+1].mean()*1e4,st*1e4))
    for j in range(i-6,i+2):
        r=q.iloc[j];b=[round((k*st-1.06)*1e4,1) for k in range(math.ceil(r.low/st-1e-9),math.floor(r.high/st+1e-9)+1)]
        print('   ',q.index[j].strftime('%d %H:%M'),f(r),'RN',b,'<<' if j==i else '')
