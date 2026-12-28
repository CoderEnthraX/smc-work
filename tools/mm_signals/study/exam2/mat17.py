"""one matrix of all candles of the 17 known gold periods (15m), saved for fast reading"""
from ic15 import *
if __name__=='__main__':
    X=[];I=[];T=[];Y={k:[] for k in('s','m','l')};OK=[];NM=[];E=list(ALL);H={'s':(8,16),'m':(16,32,64),'l':(96,192)}
    for i,e in enumerate(E):
        nm,a,b=ALL[e];N,x,at,A=feats(nm,900);B=tf(nm,900);m=np.flatnonzero((B['t']>=a)&(B['t']<b));X.append(x[m].astype('f4'));I.append(np.full(len(m),i));T.append(B['t'][m]);NM.append(m)
        for k,Ks in H.items(): Y[k].append(label(B,at,m,Ks))
        OK.append(m+1+192<len(at))
    np.save('m17/X.npy',np.concatenate(X));np.savez('m17/z.npz',p=np.concatenate(I),t=np.concatenate(T),m=np.concatenate(NM),ok=np.concatenate(OK),N=np.array(N),E=np.array(E),**{'y'+k:np.concatenate(v) for k,v in Y.items()});print(sum(len(q) for q in I),'candles',len(N),'measurements')
