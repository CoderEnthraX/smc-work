from eng4 import *
from t5 import W
from why import runs,trades
from collections import Counter
sp=W('02:00','05:00','08:00','12:00')
Q=[((2,2,AB,mode,50,1,1,7,0,1,CC,0,0),1,0) for AB in(0,1) for mode in(0,1) for CC in(0,1)]
if __name__=='__main__':
    A,V=go5([sp],Q,48)
    for m,q in enumerate(Q):print('armed blocks',q[0][2],'slot',q[0][3],'MAIN own',q[0][10],'%.2f'%V[0,m],' '.join('%d:%s'%(n,np.round(A[n][0,m],2)) for n in A))
    for n,frm in((1,'2026-12-28 21:00'),(3,'2026-12-29 03:00'),(5,'2026-12-29 03:00')):
        for AB,mode in((1,0),(1,1),(0,1)):
            R=runs(n,sp,(2,2,AB,mode,50,1,1,7,0,1,0,0,0),1);C=Counter(t for r in R for t in set(trades(*r,frm)));print('==',n,'m armed blocks',AB,'slot',mode,'| '+' | '.join('%s %s..%s: %d'%(*k,v) for k,v in sorted(C.items(),key=lambda x:x[0][1]) if v>=8))
