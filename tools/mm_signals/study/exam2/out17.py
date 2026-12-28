"""result of a buy and of a sell at EVERY candle of the 17 periods: 1R / 2R / 3R before the stop, for stops c100 (100-candle low / high), a8, a4 (ATR); entry = next minute's open. saved once"""
from exam import *
from ic15 import ALL
def one(stn,st):
    R=[];C=[]
    for e,(nm,a,b) in ALL.items():
        c=CL(nm,900);m=np.flatnonzero((c.B['t']>=a)&(c.B['t']<b));k0=np.minimum(c.B['i1'][m],len(c.M['t'])-1);x=c.M['o'][k0];mb=1440*40 if nm in('OLD','NEW') else 96*40;rr_=np.full((len(m),2,3),np.nan,'f4');cc=np.full((len(m),2),np.nan,'f4')
        for s,d in enumerate((1,-1)):
            dd=np.full(len(m),d,np.int64);sp=stops(c,m,dd,x,st);W=walk(c.M['h'],c.M['l'],c.M['o'],c.M['c'],k0,dd,sp,0.,mb,np.array([1.,2.,3.]));risk=(x-sp)*d;ok=np.isfinite(W[:,1])&(risk>0)&(c.B['i1'][m]<len(c.M['t']))
            for q in range(3):
                h=W[:,2+q];z=W[:,0];r=np.where((h>=0)&((z<0)|(h<z)),q+1.,np.where(z>=0,-1.,np.nan));rr_[:,s,q]=np.where(ok,r,np.nan)
            cc[:,s]=np.where(ok,(c.M['sp'][k0]+comm(nm))/np.where(risk>0,risk,np.nan),np.nan)
        R.append(rr_);C.append(cc)
    np.savez(f'm17/out_{stn}.npz',r=np.concatenate(R),c=np.concatenate(C))
if __name__=='__main__':
    n=sys.argv[1];one(n,{'c100':('low',100,0.),'a8':('atr',8.),'a4':('atr',4.),'c50':('low',50,0.)}[n]);z=np.load(f'm17/out_{n}.npz');print(n,z['r'].shape,'buy at every candle: win %',np.round(100*np.nanmean(z['r'][:,0]>0,0),1),'net R',np.round(np.nanmean(z['r'][:,0]-z['c'][:,0:1],0),3),'sell',np.round(np.nanmean(z['r'][:,1]-z['c'][:,1:2],0),3))
