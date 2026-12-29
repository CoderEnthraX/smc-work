from t1 import *
B={'02-05 08-12':hrs((2,5),(8,12)),'02-05 08-11':hrs((2,5),(8,11)),'03-05 08-12':hrs((3,5),(8,12)),'01-05 08-12':hrs((1,5),(8,12)),'00-05 08-12':hrs((0,5),(8,12)),'23-05 08-12':hrs((23,5),(8,12)),'22-05 08-12':hrs((22,5),(8,12)),'21-05 08-12':hrs((21,5),(8,12)),'20-05 08-12':hrs((20,5),(8,12)),'19-05 08-12':hrs((19,5),(8,12)),'18-05 08-12':hrs((18,5),(8,12)),'20-00 02-05 08-12':hrs((20,0),(2,5),(8,12)),'19-00 02-05 08-12':hrs((19,0),(2,5),(8,12)),'18-00 02-05 08-12':hrs((18,0),(2,5),(8,12)),'20-23 02-05 08-12':hrs((20,23),(2,5),(8,12))}
if __name__=='__main__':
    t=time.time();Q=[(2,2,0,mode,50,0,1,K,both,1,CC,0,0) for mode in(0,1) for K in range(0,16) for both in(0,1) for CC in(0,1)];S_=list(B.values())
    A,F,O=score([spec(s) for s in S_],Q,48);print(len(S_)*len(Q),'rules',round(time.time()-t),'s')
    for w,nm in enumerate(B):
        for cp in(None,60):
            V=O[cp];I=np.argsort(-V[w])[:2]
            for m in I:q=Q[m];print(nm.ljust(18),'all tf ' if cp is None else 'to 1h ','%.2f'%V[w,m],'slot',q[3],'K',q[7],'after MAIN',q[8],'MAIN own',q[10],'|',*[np.round(A[n][0][w,m],2) for n in A],'| 4h',np.round(F[w,m],2))
