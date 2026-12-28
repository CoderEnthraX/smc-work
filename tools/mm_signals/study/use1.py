"""what is the forecast worth in trades? every candle whose forecast is strong = a trade at the next open, stop = k x ATR, targets in R, costs in"""
from model import *
def ev(sec,R,q,katr,every=None,filt=None):
    out={}
    for e,(m,p,th) in R.items():
        nm=ER[e][0];B=tf(nm,sec);at=feats(nm,sec)[2];M=data(nm);h=th[q] if q>=0 else 0.
        s=np.where(p>h,1,np.where(p<-h,-1,0));ix=np.flatnonzero(s!=0)
        # one new trade only when at least 'every' candles passed since the last one in the same direction
        if every:
            k=[];last={1:-10**9,-1:-10**9}
            for i in ix:
                if i-last[s[i]]>=every: k.append(i);last[s[i]]=i
            ix=np.array(k,int)
        i=m[ix];d=s[ix].astype(np.int64);k0=B['i1'][i];ok=k0<len(M['t']);i,d,k0=i[ok],d[ok],k0[ok];x=M['o'][k0];risk=katr*at[i];st=x-d*risk
        W=walk(M['h'],M['l'],M['o'],M['c'],k0,d,st,0.,1440*30,LV);cost=(M['sp'][k0]+.07)/risk
        out[e]=dict(hit=W[:,2:],stopi=W[:,0],cost=cost,valid=np.isfinite(W[:,1]),d=d,t=M['t'][k0],k0=k0)
    return out
def show(O,tg=(1.,2.,3.)):
    s=''
    for t in tg:
        z=[];s+=' | %gR '%t
        for e,T in O.items():
            r=rr(T,t,False);g=~np.isnan(r);r=r[g];c=T['cost'][g];z.append((r-c).mean()/max(r.std(),1e-9)*np.sqrt(len(r)));s+=' %4.1f(%+.2f)'%(100*(r>0).mean(),(r-c).mean())
    return s
if __name__=='__main__':
    sec=int(sys.argv[1]);R=np.load(f'{S}/P_{sys.argv[2]}.npz',allow_pickle=True)['r'].item();ev_=int(sys.argv[3])
    print(sec,sys.argv[2],'win % (net R) per period',' '.join(ER),'; a new trade in the same direction at the earliest after',ev_,'candles')
    for katr in(2,4,7):
        for q,n in((-1,'all'),(1,'top20'),(2,'top10'),(3,'top5')):
            O=ev(sec,R,q,katr,ev_);print('  stop %d ATR %-5s trades %s'%(katr,n,'/'.join(str(int(T['valid'].sum())) for T in O.values())),show(O),flush=True)
