"""arrows only: which measurement at the signal candle separates winners from losers? direction-signed (buy +, sell mirrored)"""
from ic import *
def events(nm,sec,N=100,bo=1.0):
    B=tf(nm,sec);A=arrows(B,N,bo);T=trades(nm,B,A);names,X,at,Ad=feats(nm,sec);i=A[:,1].astype(int);d=A[:,0];e=A[:,2].astype(int)
    sg=np.array([not n.startswith('u_') for n in names]);Z=X[i].astype('f8');Z[:,sg]*=d[:,None]
    # event geometry
    pb=A[:,7].astype(int);leg=np.abs(A[:,3]-A[:,8]);G={'g_risk':T['risk']/at[i],'g_riskp':T['risk']/T['x'],'g_bars':i-e,'g_over':(B['c'][i]-A[:,4])*d/at[i],'g_leg':leg/at[i],'g_legb':e-pb,'g_retr':(B['c'][i]-A[:,3])*d/np.maximum(leg,1e-9),
       'g_fail':A[:,6],'g_swr':(B['h'][e]-B['l'][e])/at[e],'g_swclv':np.where(B['h'][e]>B['l'][e],(2*B['c'][e]-B['h'][e]-B['l'][e])/np.maximum(B['h'][e]-B['l'][e],1e-9),0)*d,'g_swv':np.log(np.maximum(B['v'][e],1)/np.maximum(sma(B['v'],50)[e],1)),
       'g_swrsi':X[e,names.index('rsi14')]*d,'g_swrsi2':X[e,names.index('rsi2')]*d,'g_swdlt':X[e,names.index('dlt10')]*d,'g_speed':leg/at[i]/np.maximum(e-pb,1),'g_opp':np.where(d==1,rmax(B['h'],N)[i]-B['c'][i],B['c'][i]-rmin(B['l'],N)[i])/np.maximum(T['risk'],1e-9),'g_long':d}
    return names+list(G),np.column_stack([Z]+[np.asarray(G[k],float) for k in G]),A,T,B
if __name__=='__main__':
    sec,N=int(sys.argv[1]),int(sys.argv[2]);tg=float(sys.argv[3]);se=['11-12','13-14','21','22','23'];R={}
    E={nm:events(nm,sec,N) for nm in('OLD','NEW')};cnt={}
    for e,(nm,a,b) in ER.items():
        names,Z,A,T,B=E[nm];y=yr(T['t']);r=rr(T,tg,False);m=np.flatnonzero((y>=a)&(y<=b)&~np.isnan(r));f=r[m]-r[m].mean();bl=B['day'][A[m,1].astype(int)]//7;ob=np.flatnonzero(np.r_[True,bl[1:]!=bl[:-1]]);cnt[e]=(len(m),(r[m]>0).mean())
        for q,na in enumerate(names):
            x=Z[m,q];g=np.isfinite(x)
            if g.mean()<.5 or np.ptp(x[g])==0: continue
            w=np.zeros(len(x));w[g]=rankdata(x[g])/g.sum()-.5;w[g]-=w[g].mean();p=w*f;s=np.add.reduceat(p,ob);t=s.sum()/np.sqrt((s**2).sum())
            hi=g&(w>=np.quantile(w[g],2/3));lo=g&(w<=np.quantile(w[g],1/3));R.setdefault(na,{})[e]=(t,(f[hi].mean()+r[m].mean()),(f[lo].mean()+r[m].mean()))
    L=sorted(((sum(v[e][0] for e in se)/np.sqrt(5),na,v) for na,v in R.items() if len(v)==6),key=lambda x:-abs(x[0]))
    print(f'=== {sec}s N{N} target {tg}R: arrows / win per period',{e:(c,round(100*w,1)) for e,(c,w) in cnt.items()});print('   same direction in 2024-26: %d of the top 20; %d of the top 40'%(sum(z*v['24-26'][0]>0 for z,_,v in L[:20]),sum(z*v['24-26'][0]>0 for z,_,v in L[:40])))
    for z,na,v in L[:16]: print('  %-9s z %+4.1f | t '%(na,z)+' '.join('%+4.1f'%v[e][0] for e in ER)+' | R best / worst third: '+'  '.join('%+.2f/%+.2f'%(v[e][1:] if z>0 else v[e][:0:-1]) for e in ER))
