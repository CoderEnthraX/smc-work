# joint search: zigzag(100) + BO (swing +- WMA-ATR14 of the candle before the swing) + many simple "confirmation" conditions
from all import *; from eng import wma; from base import S23,rma,ema
j=at('2026-12-23T20:45'); l[j]=max(l[j],3567.94)
sig=[(s,i) for s,i in S23]+[(-1,i24),(1,i25)]; N=100
pc=np.r_[c[0],c[:-1]]; tr=np.maximum(h,pc)-np.minimum(l,pc); a=wma(tr,14); S=pd.Series
H=S(h).rolling(N).max().values;L=S(l).rolling(N).min().values; u=h==H; w=l==L
i0=at('2026-11-16T04:30')
def go(up,dn,bo,mode):
    dr=0;e=0;sg=None;P=[]
    for i in range(N,len(c)):
        nd=1 if u[i] and not w[i] else -1 if w[i] and not u[i] else dr
        if nd!=dr:
            if dr:P.append((-dr,sg))
            dr=nd;e=i;sg=None
        elif dr==1 and h[i]>h[e] or dr==-1 and l[i]<l[e]: e=i;sg=None
        elif dr and sg is None:
            s=-dr; q=up[i] if s>0 else dn[i]
            if mode=='flip': q=q and not (up[i-1] if s>0 else dn[i-1])
            if q and bo: q=s*(c[i]-(l[e]+a[e-1] if s>0 else h[e]-a[e-1]))>0
            if q: sg=i
    P.append((-dr,sg)); v=[x for x in P if x[1] and x[1]>=i0]
    return sum(x in v for x in sig),len([x for x in v if x not in sig]),P
C={}
for n in range(5,31):
    m=S(c).rolling(n).mean().values; C['close>SMA%d'%n]=(c>m,c<m)
    m=ema(c,n); C['close>EMA%d'%n]=(c>m,c<m); d_=np.diff(m,prepend=m[0]); 
    m=wma(c,n); C['close>WMA%d'%n]=(c>m,c<m); d_=np.diff(m,prepend=m[0]); C['WMA%d rising'%n]=(d_>0,d_<0)
    m=rma(c,n); C['close>RMA%d'%n]=(c>m,c<m)
    k=int(round(np.sqrt(n))); hm=wma(2*wma(c,max(1,n//2))-np.nan_to_num(wma(c,n)),max(1,k)); d_=np.diff(hm,prepend=hm[0]); C['HMA%d rising'%n]=(d_>0,d_<0)
    dm=(S(h).rolling(n).max().values+S(l).rolling(n).min().values)/2; C['close>mid%d'%n]=(c>dm,c<dm)
    C['mom%d'%n]=(c>np.r_[np.full(n,np.nan),c[:-n]],c<np.r_[np.full(n,np.nan),c[:-n]])
    m=S((h+l+c)/3).rolling(n).mean().values; C['close>SMA hlc3 %d'%n]=(c>m,c<m)
    m=S((h+l)/2).rolling(n).mean().values; C['close>SMA hl2 %d'%n]=(c>m,c<m)
for n in range(1,8):
    C['close>high of last %d'%n]=(c>S(h).shift(1).rolling(n).max().values,c<S(l).shift(1).rolling(n).min().values)
C['none']=(np.ones(len(c),bool),)*2
for bo in (True,False):
    for mode in ('state','flip'):
        r=[(go(x,y,bo,mode)[:2],k) for k,(x,y) in C.items()]; r.sort(key=lambda z:(-z[0][0]+z[0][1]))
        print('BO' if bo else 'no BO',mode,r[:9])
