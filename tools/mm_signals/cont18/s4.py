# which New York hours are decided by the pictures? flips of single hours from several good sets (new MAIN rule), 60 noisy versions
from eng2 import *
import sys
hrs=lambda *w:frozenset(h for a,z in w for h in (range(a,z) if a<z else list(range(a,24))+list(range(0,z))))
spec=lambda s:[(((h+5)%24)*60,((h+5)%24)*60+60) for h in sorted(s)]
B={'20-00 02-05 08-12':hrs((20,0),(2,5),(8,12)),'20-05 08-12':hrs((20,5),(8,12)),'19-07 08-12':hrs((19,7),(8,12)),'02-05 08-12':hrs((2,5),(8,12))}
Q=[(2,0,0,mode,50,0,1,7,0,1,0,0,0) for mode in(0,1)]
if __name__=='__main__':
    t=time.time();S_=[];
    for s in B.values():
        S_.append(s)
        for h in range(24):S_.append(s^{h})
    S_=list(dict.fromkeys(S_));A=go([spec(s) for s in S_],Q,60);V=total(A);print(len(S_)*len(Q),'rules',round(time.time()-t),'s')
    for nm,s in B.items():
        w0=S_.index(s)
        for m,q in enumerate(Q):
            print(nm,'slot',q[3],'score %.2f'%V[w0,m],*[np.round(A[n][0][w0,m],2) for n in A])
            print('    flip:',' '.join('%02d%s%+.1f'%(h,'on ' if h in s else 'off',V[S_.index(s^{h}),m]-V[w0,m]) for h in range(24)))
