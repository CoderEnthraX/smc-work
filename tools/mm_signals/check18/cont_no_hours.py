from eng4 import *
ALL=[[(0,1440)]]
import sys
Q=[((2,2,AB,mode,lim,0,age,K,both,1,CC,0,DA),0,PM) for AB in(0,1) for mode in(0,1,2) for lim in(12.5,20,30,50,100) for age in(0,1,2,3,5) for K in(1,3,5,7,8,10,15,20,30,50) for both in(0,1) for CC in(0,1) for DA in(0,1) for PM in(0,1)]
if __name__=='__main__':
    t=time.time();A,V=go5(ALL,Q,12);print(len(Q),'rules',round(time.time()-t),'s')
    I=np.argsort(-V[0])
    for m in I[:8]:print('%.2f'%V[0,m],Q[m],' '.join('%d:%s'%(n,np.round(A[n][0,m],2)) for n in A))
    for n in A:print(n,'best single chart fit',[round(float(A[n][0,:,j].max()),2) for j in range(A[n].shape[2])])
