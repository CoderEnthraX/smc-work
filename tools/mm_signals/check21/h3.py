from show import *
r=agg(180);c=r.close.values;h=r.high.values;l=r.low.values
tr=np.r_[h[0]-l[0],np.maximum(h[1:],c[:-1])-np.minimum(l[1:],c[:-1])]
w=np.arange(1,15)/105
W=lambda x:np.array([np.nan if i<13 else (x[i-13:i+1]*w).sum() for i in range(len(x))])
wc=W(c);wt=W(tr);b=r.copy();b['wmaC']=wc;b['atr']=wt*1e4;b['low120']=r.low.rolling(120).min();b['bo_prev']=l+np.r_[np.nan,wt[:-1]];b['bo_own']=l+wt;b['up']=np.r_[0,np.sign(np.diff(wc))]
print(b['2026-10-28':'2026-11-02 20:00'].round(5).to_string())
