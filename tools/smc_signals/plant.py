import subprocess,sys,os
from multiprocessing.pool import ThreadPool
import sep21 as X;src=open(X.NEW,encoding='utf-8').read()
M=[('sgH := nz(g5)','sgH := nz(g1)'),('[close[60], close[120], close[250]]','[close[60], close[120], close[240]]'),('[close[60], close[120], close[250]]','[close[59], close[120], close[250]]'),
('bk or na(sgX) or xt != sgX','bk or na(sgX)'),('* td < 0\n                    sgQ := y','* td > 0\n                    sgQ := y'),('(y - sgZ) * td <= 0','(close - sgZ) * td <= 0'),
('sgTu = sgU and not sgU[1]','sgTu = sgU'),('td * 0.1 * sgAt','td * 0.2 * sgAt'),('evChoUp or evChoDn ? "CHOCH" : "BOS"','evBosUp or evBosDn ? "CHOCH" : "BOS"'),('for j = q.h to 2','for j = 0 to 2'),
('low <= q.sl : high >= q.sl','low < q.sl - 1 : high > q.sl + 1'),('q.en := open','q.en := q.ca'),('sgP and not sgD and','sgP and'),('ta.wma(close, 14)','ta.wma(close, 13)'),('q.te := time\n','q.te := na\n'),('(sgB == td ? 1 : 0)\n                string nm','(sgB == -td ? 1 : 0)\n                string nm')]
for z,(a,b) in enumerate(M):assert src.count(a)==1,(z,src.count(a));open('/tmp/claude-0/s/626716654269/scratchpad/st31/p%d.txt'%z,'w',encoding='utf-8').write(src.replace(a,b))
def t(z):
    for j in(X.J[1],X.J[0],X.J[2],X.J[9]):
        j=(*j[:2],min(j[2],5000),*j[3:])
        r=subprocess.run([sys.executable,'-c','import sep21 as X;r=X.one((*%r,"p%d.txt"));print("BAD" if r[7]=="BAD" or r[-3]=="BAD" else "ok")'%(j,z)],capture_output=True,text=True)
        if 'BAD' in r.stdout or r.returncode:return z,'caught' if not r.returncode else 'caught (stopped)',j[0]
    return z,'MISSED',M[z]
with ThreadPool(2) as p:
    for r in p.imap(t,range(len(M))):print(*r,flush=True)
