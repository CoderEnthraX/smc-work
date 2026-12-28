from all import *; from base import rma; from eng import wma
pc=np.r_[c[0],c[:-1]]; tr=np.maximum(h,pc)-np.minimum(l,pc); S=pd.Series
n=len(c)-1; print('last bars TR',np.round(tr[-16:],2),'last closed close',c[-2])
# at 01:02:29 the live bar had only ~0.6 range (0.11%), at 01:06 2.535 (0.12%), closed bars at 01:43: need the 01:15 bar too
for nm,f in (('rma14',lambda x:rma(x,14)),('sma14',lambda x:S(x).rolling(14).mean().values),('wma14',lambda x:wma(x,14)),('ema14',lambda x:S(x).ewm(span=14,adjust=False).mean().values)):
    a=f(tr); x1=tr.copy(); x1[-1]=0.65; x2=tr.copy(); x2[-1]=2.535
    print(nm,'last closed bar',round(a[-2]/c[-2]*100,4),' live 01:02 (0.11 shown)',round(f(x1)[-1]/3588*100,4),' live 01:06 (0.12 shown)',round(f(x2)[-1]/3588.46*100,4))
# lengths that fit both
for nm,f in (('rma',rma),('sma',lambda x,k:S(x).rolling(k).mean().values),('wma',wma),('ema',lambda x,k:S(x).ewm(span=k,adjust=False).mean().values)):
    ok=[]
    for k in range(2,60):
        x1=tr.copy(); x1[-1]=0.65; x2=tr.copy(); x2[-1]=2.535
        if round(f(x1,k)[-1]/3588*100,2)==0.11 and round(f(x2,k)[-1]/3588.46*100,2)==0.12: ok.append(k)
    print(nm,'lengths that fit 0.11 -> 0.12:',ok)
