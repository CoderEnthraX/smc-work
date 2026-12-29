import sys
from c15 import *
def go(k,cs,dt,n):
    CS[k]=cs;d=C.gold(cs,dt,n);env=mkenv(d,{},'gold',tick=.01);g=env.g;R=[0,0,[]];P=[None]
    def ea(en,i):
        if len(g['mg']) and (g['mg'][-1].b,g['mg'][-1].sb)!=P[0]:
            P[0]=(g['mg'][-1].b,g['mg'][-1].sb)
            if g['mg'][-1].b==i:
                R[0]+=1
                if not len(g['sg']) or g['sg'][-1].sb!=g['mg'][-1].sb:R[1]+=1;R[2].append(i)
    run(env,each=ea);print(k,dt,n,'candles: Major signals',R[0],'of them without an arrow on the chart',R[1],R[2][:6],'| all arrows',g['nAll'],flush=True)
W=[('15m',900,'2021-01-04',15000),('5m',300,'2024-01-04',15000),('1h',3600,'2021-01-04',15000),('1m',60,'2025-10-06',15000),('30m',1800,'2021-01-04',15000),('4h',14400,'2021-01-04',8000),('3m',180,'2024-06-04',15000),('15m',900,'2024-01-04',15000)]
for j in range(int(sys.argv[1]),len(W),4):go(*W[j])
