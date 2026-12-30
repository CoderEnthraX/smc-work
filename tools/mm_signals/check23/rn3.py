from new import *
from rn1 import nice
import sys,math
def show(n,a,b,s):
    q=agg(n);pc=q.close.shift();q['tr']=pd.concat([q.high-q.low,(q.high-pc).abs(),(q.low-pc).abs()],axis=1).max(axis=1);q['a']=q.tr.rolling(10).mean()
    print('---',n,'m','BUY' if s==1 else 'SELL')
    x=q['2026-12-'+a:'2026-12-'+b]
    for t,r in x.iterrows():
        st=nice(2*r.a);f=lambda v:(v-1.06)*1e4;c=r.close;k=math.floor(s*c/st+1e-6)*st*s;w=r.low if s==1 else r.high;g=s*(w-k)*1e4
        p=pc[t];print(t.strftime('%d %H:%M'),'%6.1f %6.1f %6.1f %6.1f'%tuple(map(f,(r.open,r.high,r.low,c))),'st %3.0f RN %6.1f gap %5.1f gap/ATR %.2f'%(st*1e4,f(k),g,g/r.a/1e4),'prev ok' if s*(p-k)>1e-9 else '      -','GATE' if g<=3 else '')
for a in [(1,'29 13:20','29 13:33',1),(1,'29 18:25','29 18:43',1),(1,'30 00:56','30 01:15',1),(1,'30 12:59','30 13:03',1),(1,'30 13:45','30 14:04',1),(1,'30 18:30','30 18:40',1),(3,'29 20:20','29 21:03',-1),(3,'30 13:21','30 14:06',1),(5,'29 17:55','29 18:40',1),(5,'29 21:15','29 22:10',1),(15,'29 21:00','30 01:15',1),(30,'30 13:00','30 19:00',1),(60,'29 20:30','30 07:30',1),(60,'30 12:30','30 19:30',1),(120,'29 21:30','30 19:30',1),(180,'29 19:30','30 19:30',1),(240,'29 15:30','30 19:30',1)]:show(*a)
