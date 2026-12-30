# luck check: same rule family, but the gate fires on random candles as often as 'near'
import s1
from s1 import *
class RG:
    def __init__(s,k):s.k=k
    def __call__(s,r,i,d):
        nm='rg%d'%s.k
        if not hasattr(r,nm):
            nr=np.abs(np.where(r.sd==1,r.l-r.l[r.se],r.h[r.se]-r.h))<=6;p=nr.mean();g=np.random.default_rng(s.k);setattr(r,nm,np.roll(nr,int(g.integers(30,len(nr)-30))))
        return bool(getattr(r,nm)[i])
OPT=s1.OPT;OPT[:]=[('real',dict(K=10,KC=6,RA=0,AB=0,npip=.6))]+[('null%d'%k,dict(K=10,KC=6,RA=0,AB=0,gate=RG(k))) for k in range(300)]
if __name__=='__main__':
    M=table(seeds=2,top=1).sum(1);print('real',M[0],'random gates: mean %.1f max %.1f'%(M[1:].mean(),M[1:].max()))
