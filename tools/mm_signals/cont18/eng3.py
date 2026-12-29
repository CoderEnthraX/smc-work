# eng2 + the 4h picture of 29 Dec 15:45 (MAIN BUY 1.07 with TP 1.08883 = the order was placed at the close of the 17 Dec 11:30 candle and filled in the next one)
from eng2 import *
import eng2,pickle
_s=pickle.load(open('../mm18/states18.pkl','rb'))['E4h']
D240=pd.DataFrame(dict(open=_s['o'],high=_s['h'],low=_s['l'],close=_s['cl']),index=pd.to_datetime(_s['t'],unit='s',utc=True).tz_convert('Asia/Kolkata')).astype(float)
def load240(seed):
    import inspect
    b=engm.load(D240,seed,None,43200);return b
def major(h,l,first=119,N=360):          # Major swings with the short history (starts with 120 candles)
    n=len(h);sd=np.zeros(n,np.int64);se=np.zeros(n,np.int64);fr=np.zeros(n,np.int64);d=0;e=0
    for i in range(first,n):
        a=max(0,i-N+1);up=h[i]>=h[a:i+1].max();dn=l[i]<=l[a:i+1].min();nd=1 if up and not dn else -1 if dn and not up else d
        if nd!=d or(d==1 and h[i]>h[e]) or(d==-1 and l[i]<l[e]):d=nd;e=i;fr[i]=1
        sd[i]=-d;se[i]=e
    return sd,se,fr
def job4(a):
    seeds,SPS,Q=a;R=np.zeros((len(SPS),len(Q),2))
    for s in seeds:
        b=load240(s);p=b.p;N=len(b.c);sd,se,fr=major(b.h,b.l);ex=np.zeros(N);mx=np.zeros(N);ax=np.zeros(N);nx=np.zeros(N);ar=arrows(b.o,b.h,b.l,b.c,p[5],120,1);I=lambda x:b.idx.get_loc(T('2026-12-'+x));x,y,z=I('17 11:30'),I('17 19:30'),I('29 11:30')
        for w,sp in enumerate(SPS):
            al=allow(b,sp)
            for m,q in enumerate(Q):
                run2(b.o,b.h,b.l,b.c,sd,se,p[2],p[3],p[4],fr,119,N-1,q,al,ex,mx,ax,nx,ar);R[w,m]+=[mx[y]==2 and mx[z]==2,mx[y]==2 and mx[z]==2 and ex[z]==0]
    return R
def go4(SPS,Q,seeds=40):
    Q=[tuple(float(x) for x in q) for q in Q]
    with ProcessPoolExecutor(4) as p:return sum(p.map(job4,[(list(range(1+i,seeds+1,4)),SPS,Q) for i in range(4)]))/seeds
if __name__=='__main__':
    from s4 import hrs,spec
    B={'19-05 08-12 (v1.8 now)':hrs((19,5),(8,12)),'02-05 08-12':hrs((2,5),(8,12)),'03-05 08-12':hrs((3,5),(8,12)),'03-07 08-12':hrs((3,7),(8,12)),'02-07 08-12':hrs((2,7),(8,12)),'02-12':hrs((2,12)),'08-12':hrs((8,12)),'20-00 02-05 08-12':hrs((20,0),(2,5),(8,12)),'19-21 02-05 08-12':hrs((19,21),(2,5),(8,12)),'19-01 02-05 08-12':hrs((19,1),(2,5),(8,12)),'none':[]}
    Q=[(2,2,0,0,50,0,1,7,0,1,CC,0,0) for CC in(0,1)]
    t=time.time();A=go4([spec(s) for s in B.values()],Q,40)
    for w,nm in enumerate(B):print(nm.ljust(26),'CONT blocks MAIN: %.2f'%A[w,0,0],'| MAIN on its own: %.2f (and no CONT runs at the picture %.2f)'%tuple(A[w,1]))
    print(round(time.time()-t),'s')
