"""which measurements separate good and bad TREND signals in gold AND silver? (trend vote only, close in the upper half of 12h, pause 32 candles)"""
from other import *
def sig_ic(eras,tg,top=0.,stop=('low',100,0.),lo=0.,side=1):
    f,w=gen2(900,lo,lastq=0,top=top,side=side);O=run2(900,f,eras,stop,32);R={}
    for e,T in O.items():
        nm=eras[e][0];N,X,at,A=feats(nm,900);r=rr(T,tg,False);k=~np.isnan(r);i=T['i'][k];d=T['d'][k];y=r[k];y=(y-y.mean())/y.std()
        for j,n in enumerate(N):
            if n in('u_month','u_dom','u_dow'): continue
            x=X[i,j].astype(float)*(1 if n.startswith('u_') else d);g=np.isfinite(x)
            if g.sum()<50 or np.ptp(x[g])==0: continue
            q=np.argsort(np.argsort(x[g],kind='stable'),kind='stable').astype(float);q=(q-q.mean())/q.std();R.setdefault(n,{})[e]=(q*y[g]).mean()*np.sqrt(g.sum())
    return R
if __name__=='__main__':
    for tg in(1.,2.):
        G=sig_ic(ER,tg);V=sig_ic(EK['XAG'],tg);L=[]
        for n in G:
            if n in V and len(G[n])==6 and len(V[n])==4: L.append((sum(G[n].values())/6**.5,sum(V[n].values())/2.,n))
        L.sort(key=lambda v:-abs(v[0]+v[1]));a=np.array([v[:2] for v in L]);print(f'--- target {tg:g}R: correlation between gold z and silver z over {len(L)} measurements: {np.corrcoef(a.T)[0,1]:+.2f}')
        for z,s,n in L[:26]: print('  %-10s gold z %+4.1f (%s)  silver z %+4.1f (%s)'%(n,z,' '.join('%+.1f'%q for q in G[n].values()),s,' '.join('%+.1f'%q for q in V[n].values())))
