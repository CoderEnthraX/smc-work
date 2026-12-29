"""ALIGNED + CALM rule from the candles alone (any market). no fitted number except the borders.
place in a range = (close - low) / (high - low) - 0.5 ; ranges: today so far, yesterday, this week so far, last 10 / 20 / 50 / 100 / 200 closed days (days start 17:00 New York)
calm = average true range of the last 14 closed days (in % of the close) / the same average over the last 250 days"""
import os
os.environ.setdefault('EXAM','1')
from other import *
from feats import daily,_run,lag
from functools import lru_cache
RN=('day','yday','week','r10','r20','r50','r100','r200')
@lru_cache(None)
def parts_(nm,sec=900,sh=61200,wk0=int(os.environ.get('WK0','3'))):   # wk0 3 = the week starts Sunday 17:00 New York; 4 = Monday 17:00 (the slip in the version used up to and in the second exam)
    B=tf(nm,sec);c=B['c'];D,ix=daily(B);dh,dl=_run(B['h'],B['l'],B['day']);wk=(B['day']-wk0)//7;wh,wl=_run(B['h'],B['l'],wk);P={}
    f=lambda H,L:np.where(H-L>0,(c-L)/np.where(H-L>0,H-L,1.)-.5,0.)       # a day without any range counts as 0
    P['day']=f(dh,dl);P['yday']=f(lag(D['h'],1)[ix],lag(D['l'],1)[ix]);P['week']=f(wh,wl)
    for n in(5,10,20,50,100,200): P[f'r{n}']=f(lag(rmax(D['h'],n),1)[ix],lag(rmin(D['l'],n),1)[ix]) if len(D['h'])>n else np.full(len(c),np.nan)
    tr=trange(D['h'],D['l'],D['c']);pc=100*tr/D['c'];a={n:lag(sma(pc,n),1)[ix] if len(pc)>n else np.full(len(c),np.nan) for n in(5,10,14,20,40,60,120,250)};nd=ix     # nd = number of closed days before
    return P,a,nd,B
def score_(nm,kind='raw1',names=RN,sec=900):
    P,a,nd,B=parts_(nm,sec);X=np.stack([P[n] for n in names]);w=1.
    if kind=='raw.5': X=np.clip(X,-.5,.5)
    elif kind=='raw1': X=np.clip(X,-1,1)
    elif kind=='vote': X=np.where(X>.25,1.,np.where(X<-.25,-1.,0.))
    elif kind=='rms': s=np.array([RMS[n] for n in names])[:,None];X=np.clip(X/s,-2.5,2.5)
    return X.mean(0)
RMS={'day':.289,'yday':.72,'week':.292,'r5':.36,'r10':.341,'r20':.320,'r50':.304,'r100':.294,'r200':.293}
def calm_(nm,n=14,m=250,sec=900):
    P,a,nd,B=parts_(nm,sec);r=a[n]/a[m]
    if m==250: r=np.where(nd<250,a[n]/a[120],r)
    return r
if __name__=='__main__':
    # same as the matrix used so far?
    from x17 import *
    from ic15 import ALL
    for n,q in(('day','dpos'),('yday','pdpos'),('week','wpos'),('r10','drng10'),('r20','drng20'),('r50','drng50'),('r100','drng100'),('r200','drng200')):
        v=np.concatenate([parts_(ALL[e][0])[0][n][z['m'][per==i]] for i,e in enumerate(E)]);x=np.asarray(X[:,N.index(q)]);k=~np.isnan(x)&~np.isnan(v);print('%-5s biggest difference %.2e on %d candles, rms %.3f'%(n,abs(v-x)[k].max(),k.sum(),np.sqrt((x[k&ok]**2).mean())))
