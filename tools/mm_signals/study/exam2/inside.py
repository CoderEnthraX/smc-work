"""inside the frozen candidate: hour, weekday, grade, holding time, stop size, one trade at a time, overnight costs"""
from tf17 import *
def full(sec=900,th=.37,cb=1.,st=('low',100,0.),cool=16):
    """all trades with exit times: minutes data where possible"""
    A=[]
    for nm in('OLD','EJ_XAUUSD:2018:2020','NEW'):
        f=score_(nm,'raw.5',RN,sec);C=calm_(nm,sec=sec);sg=edges((f>=th)&(C<cb),(f<=-th)&(C<cb),cool);i=np.flatnonzero(sg!=0);T=walk_(nm,sg,st,sec);c=CL(nm,sec);M=c.M;W=walk(M['h'],M['l'],M['o'],M['c'],T['k0'],T['d'],stops(c,T['i'],T['d'],T['x'],st),0.,1440*40 if nm in('OLD','NEW') else 96*40,R3)
        T['f']=abs(f[T['i']]);T['cm']=C[T['i']];T['ny']=M['ny'][T['k0']];n=len(M['t'])
        for q in range(3):
            e=np.where((W[:,2+q]>=0)&((W[:,0]<0)|(W[:,2+q]<W[:,0])),W[:,2+q],W[:,0]).astype(int);T[f'x{q}']=np.where(e>=0,M['t'][np.clip(e,0,n-1)],0);T[f'nx{q}']=np.where(e>=0,M['ny'][np.clip(e,0,n-1)],0)
        g=np.zeros(len(T['t']),bool)
        for e,(n2,a,b) in ALL.items():
            if n2==nm: g|=(T['t']>=a)&(T['t']<b)
        A.append({k:v[g] for k,v in T.items()})
    T={k:np.concatenate([a[k] for a in A]) for k in A[0]};o=np.argsort(T['t'],kind='stable');return {k:v[o] for k,v in T.items()}
def swap_(T,q):
    """overnight costs in R: buys 4% a year, sells 1% a year of the price, one charge per 17:00 New York, three on Wednesdays"""
    a=(T['ny']-61200)//86400;b=(T[f'nx{q}']-61200)//86400;w=np.zeros(len(a))
    for j in range(len(a)):
        for d in range(a[j],b[j]): w[j]+=3 if (d+4)%7==3 else 0 if (d+4)%7 in(5,6) else 1     # the rollover that ends trading day d ; Wednesday evening counts three
    return w*np.where(T['d']>0,.04,.01)/365*T['x']/T['risk']
def one_(T,q):
    k=[];fr=0
    for j in range(len(T['t'])):
        if T['t'][j]<fr or np.isnan(T['r'][j,q]): continue
        k.append(j);fr=T[f'x{q}'][j]
    m=np.zeros(len(T['t']),bool);m[k]=True;return m
if __name__=='__main__':
    T=full();h=(T['ny']%86400)/3600.;dw=(((T['ny']-61200)//86400)+4)%7
    print('all',txt(T));print('by New York hour');[print('   %02d-%02d'%(a,b),txt(T,(h>=a)&(h<b))) for a,b in((18,21),(21,24),(0,3),(3,6),(6,8),(8,10),(10,12),(12,14),(14,17))]
    print('by trading day (starts 17:00 the evening before)');[print('   %-10s'%n,txt(T,dw==q)) for q,n in enumerate(['Mon','Tue','Wed','Thu','Fri','Sat','Sun'],0) if (dw==q).sum()>5]
    for a,b in((.37,.39),(.39,.42),(.42,.45),(.45,.51)): print('   place %.2f-%.2f'%(a,b),txt(T,(T['f']>=a)&(T['f']<b)))
    for a,b in((0,.8),(.8,.9),(.9,1.)): print('   calm %.2f-%.2f'%(a,b),txt(T,(T['cm']>=a)&(T['cm']<b)))
    print('stop size in %% of the price: 10%% %.2f, median %.2f, 90%% %.2f'%tuple(np.nanquantile(100*T['risk']/T['x'],[.1,.5,.9])))
    for q in(0,1,2):
        k=~np.isnan(T['r'][:,q]);H=(T[f'x{q}']-T['t'])[k]/3600.;s=swap_(T,q)[k];x=(T['r'][:,q]-T['c'])[k];o=one_(T,q);print('%dR: hours open 25%% %.0f median %.0f 75%% %.0f | overnight cost mean %.3fR -> net %+.3f'%(q+1,*np.quantile(H,[.25,.5,.75]),s.mean(),(x-s).mean()),'| one trade at a time',txt(T,o)[:200])
