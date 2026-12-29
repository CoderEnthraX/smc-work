# London 02-05 + New York 08-12 (NY time) + a CONT ends with the trading day: which other options fit best? 48 noisy versions
from eng4 import *
from t5 import W
SPN={'02-05 08-12':W('02:00','05:00','08:00','12:00')}
Q=[((2,2,AB,mode,lim,fon,age,K,both,1,CC,0,DA),DE,PM) for AB in(0,1) for mode in(0,1,2) for lim in(50,) for fon in(0,1) for age in(0,1,2) for K in(5,6,7,8,9) for both in(0,1) for CC in(0,1) for DA in(0,1) for DE in(1,2) for PM in(0,1)]
if __name__=='__main__':
    t=time.time();A,V=go5(list(SPN.values()),Q,24);print(len(Q),'rules',round(time.time()-t),'s');nm=('armed blocks','slot','limit','open/close','star age','K','pause after MAIN','MAIN own','armed used up','DE','PM');q_=lambda q:(q[0][2],q[0][3],q[0][4],q[0][5],q[0][6],q[0][7],q[0][8],q[0][10],q[0][12],q[1],q[2])
    I=np.argsort(-V[0])
    for m in I[:14]:print('%.2f'%V[0,m],dict(zip(nm,q_(Q[m]))),' '.join('%d:%s'%(n,np.round(A[n][0,m],2)) for n in A))
    print('best score per value of each option')
    for k,x in enumerate(nm):
        vals=sorted({q_(q)[k] for q in Q});print('  ',x.ljust(16),' '.join('%s: %.2f'%(v,max(V[0,m] for m,q in enumerate(Q) if q_(q)[k]==v)) for v in vals))
