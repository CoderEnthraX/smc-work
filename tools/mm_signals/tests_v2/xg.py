import sys
from run2 import *
J=[(60,x) for x in('2022-02-01','2023-05-01','2025-06-02')]+[(300,x) for x in('2022-03-01','2024-01-02','2025-10-01')]+[(900,x) for x in('2021-03-01','2022-09-01','2024-08-01')]+[(1800,x) for x in('2021-06-01','2023-01-02')]+[(3600,'2021-06-01')]
for sec,a in J[int(sys.argv[1])::4]:
    d,_=win(sec,a,9000);e=make2(d,{},None);s=set();run(e,each=lambda e,i:[s.add(x.b) for x in e.g['xg']]);print(sec,a,sorted(s),flush=True)
