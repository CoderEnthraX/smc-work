from eng3 import *
from s4 import hrs,spec
import sys,itertools
def score(SPS,Q,seeds=40,cap=None):
    """cap = highest timeframe (minutes) with CONT trades; None = all"""
    A=go(SPS,Q,seeds);F=go4(SPS,Q,seeds);N0=go([[]],Q,seeds,(15,60));F0=go4([[]],Q,seeds);out={}
    for cp in(None,5,15,60):
        v=0
        for n in A:
            x=A[n][0][:,:,JOINT[n]] if cp is None or n<=cp else np.broadcast_to(N0[n][0][:,:,JOINT[n]],A[n][0][:,:,JOINT[n]].shape)
            v=v+np.log(x+.01)
        v=v+np.log((F[:,:,1] if cp is None else np.broadcast_to(F0[:,:,1],F[:,:,1].shape))+.01);out[cp]=v
    return A,F,out
if __name__=='__main__':
    t=time.time();B={}
    for a1 in(17,18,19,20,21,22,23,0,1,2,3):
        for z1 in(4,5,6,7):
            for a2,z2 in((8,11),(8,12),(9,12),(7,12),(8,13),(8,16),(8,17)):B['%02d-%02d %02d-%02d'%(a1,z1,a2,z2)]=hrs((a1,z1),(a2,z2))
    for x in((2,12),(3,12),(1,12),(2,11),(3,11)):B['%02d-%02d'%x]=hrs(x)
    B['02-05 08-11 (London, New York)']=hrs((2,5),(8,11));B['all day']=hrs((0,24));B['20-00 02-05 08-12']=hrs((20,0),(2,5),(8,12));B['19-21 02-05 08-12']=hrs((19,21),(2,5),(8,12))
    Q=[(2,2,0,mode,50,0,1,K,both,1,CC,0,0) for mode in(0,1) for K in(6,7,8) for both in(0,1) for CC in(0,1)];S_=list(B.values());N_=list(B)
    A,F,O=score([spec(s) for s in S_],Q,24);print(len(S_)*len(Q),'rules',round(time.time()-t),'s')
    for cp,V in O.items():
        print('CONT on timeframes up to',cp or 'all')
        I=np.dstack(np.unravel_index(np.argsort(-V,axis=None),V.shape))[0]
        for w,m in I[:12]:q=Q[m];print('  %.2f'%V[w,m],N_[w],'slot',q[3],'K',q[7],'pause after MAIN',q[8],'MAIN on its own',q[10],'|',*[np.round(A[n][0][w,m],2) for n in A],'| 4h',np.round(F[w,m],2))
