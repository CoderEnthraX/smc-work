from eng4 import *
from s4 import hrs,spec
B={'02-05 08-12':hrs((2,5),(8,12)),'02-05 08-11':hrs((2,5),(8,11)),'03-05 08-12':hrs((3,5),(8,12)),'03-04 08-12':hrs((3,4),(8,12)),'03-12':hrs((3,12)),'02-12':hrs((2,12)),'08-12':hrs((8,12)),'01-05 08-12':hrs((1,5),(8,12)),'00-05 08-12':hrs((0,5),(8,12)),'23-05 08-12':hrs((23,5),(8,12)),'22-05 08-12':hrs((22,5),(8,12)),'20-05 08-12':hrs((20,5),(8,12)),'19-05 08-12':hrs((19,5),(8,12)),'20-00 02-05 08-12':hrs((20,0),(2,5),(8,12)),'19-04 08-12':hrs((19,4),(8,12)),'all day':hrs((0,24)),'08-17':hrs((8,17)),'03-17':hrs((3,17))}
Q=[((2,2,0,mode,50,0,1,K,both,1,CC,0,0),DE,PM) for mode in(0,1) for K in(0,1,3,5,6,7,8,10) for both in(0,1) for CC in(0,1) for DE in(0,1,2,3) for PM in(0,1)]
if __name__=='__main__':
    t=time.time();A,V=go5([spec(s) for s in B.values()],Q,16);N_=list(B);print(len(B)*len(Q),'rules',round(time.time()-t),'s')
    f=lambda w,m:'%.2f %s slot %d K %d afterMAIN %d MAINown %d | day end %d pause only after SL %d |'%(V[w,m],N_[w],Q[m][0][3],Q[m][0][7],Q[m][0][8],Q[m][0][10],Q[m][1],Q[m][2])+' '.join('%d:%.2f'%(n,A[n][w,m,0]) for n in A)
    I=np.dstack(np.unravel_index(np.argsort(-V,axis=None),V.shape))[0]
    for w,m in I[:16]:print(f(w,m))
    print('best per day-end rule')
    for de in range(4):
        ms=[m for m,q in enumerate(Q) if q[1]==de];X=V[:,ms];w,k=np.unravel_index(X.argmax(),X.shape);print(' ',f(w,ms[k]))
    print('best per hour set')
    for w in range(len(N_)):print(' ',f(w,int(V[w].argmax())))
