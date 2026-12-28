"""the rule on other signal timeframes: the same borders, stop = low / high of the last 25 hours, pause 4 hours"""
from acm import *
from ic15 import ALL
def one(sec,th,cb,E_=None):
    A=[]
    for nm in ('OLD','EJ_XAUUSD:2018:2020','NEW'):
        if sec<900 and nm[:2]=='EJ': continue
        f=score_(nm,'raw.5',RN,sec);C=calm_(nm,sec=sec);sg=edges((f>=th)&(C<cb),(f<=-th)&(C<cb),max(1,int(14400/sec)));T=walk_(nm,sg,('low',max(2,int(round(90000/sec))),0.),sec);t=T['t'];g=np.zeros(len(t),bool)
        for e,(n2,a,b) in ALL.items():
            if n2==nm: g|=(t>=a)&(t<b)
        A.append({k:v[g] for k,v in T.items()})
    T={k:np.concatenate([a[k] for a in A]) for k in A[0]};o=np.argsort(T['t']);return {k:v[o] for k,v in T.items()}
if __name__=='__main__':
    for sec in [int(x) for x in sys.argv[1].split(',')]:
        for th in(.37,.42):
            T=one(sec,th,1.);print('%4dm border %.2f calm<1 %s | sells only %s'%(sec//60,th,txt(T),txt(T,T['d']<0)),flush=True)
