# print the trigger candles around a swing: T1 = first close beyond BO, T2 = arrow, T3 = first close beyond the far end of the swing candle
import sys;from t13 import *
sys.path.insert(0,'../fit')
from trade2 import wstart
from day90 import w90
def get(k):
    if k[0]=='B':
        sys.path.insert(0,'../btc');import os;w=os.getcwd();os.chdir('../btc');from sim import load;os.chdir('../btc');a=load(k[1:]);os.chdir(w)
        r=type('R',(),{})();r.t=pd.to_datetime(a[:,0],unit='s',utc=True).as_unit('ns');r.o,r.h,r.l,r.c=a[:,1:].T
    else:
        d=dat(k,4500);r=type('R',(),{})();r.o,r.h,r.l,r.c=(np.array(x) for x in(d.Ol,d.Hl,d.Ll,d.Cl));r.t=pd.to_datetime(np.array(d.Tl),unit='s',utc=True).as_unit('ns')
    p=np.r_[r.c[0],r.c[:-1]];r.tr=np.maximum(r.h,p)-np.minimum(r.l,p);return r
if __name__=='__main__':
    k=sys.argv[1];r=get(k);side=int(sys.argv[2]);lvl=float(sys.argv[3]);n=int(sys.argv[4]);n0=pd.Timestamp(sys.argv[5],tz='UTC') if len(sys.argv)>5 else r.t[0]
    s=pd.Series(r.tr).rolling(10).mean().values;W=np.arange(1,15)/105.
    ar=r.l if side==1 else r.h;i0=np.searchsorted(r.t,n0);e=i0+int(np.argmin(np.abs(ar[i0:]-lvl)))
    b=ar[e]+side*(r.tr[e-14:e]*W).sum();far=r.h[e] if side==1 else r.l[e]
    print(k,'swing',r.t[e],'%.3f'%ar[e],'BO %.2f'%b,'far end of swing candle %.2f'%far)
    f1=f2=f3=0
    for i in range(e-1,min(len(r.c),e+n)):
        a=r.c[i];sl=side*(a-r.c[i-14:i].mean())>0;t1=side*(a-b)>0;t3=side*(a-far)>0
        m=''
        if i>=e and t1 and not f1:f1=1;m+=' T1'
        if i>=e and t1 and sl and not f2:f2=1;m+=' T2arrow'
        if i>e and t3 and not f3:f3=1;m+=' T3'
        print(str(r.t[i].tz_convert('Asia/Kolkata'))[5:16],'o%.2f h%.2f l%.2f c%.2f'%(r.o[i],r.h[i],r.l[i],a),'2atr %.2f'%(2*s[i]),m)
