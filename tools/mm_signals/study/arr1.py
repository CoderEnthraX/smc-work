"""arrows split by the forecast (models of the other periods): strong agree / agree / against"""
from use1 import *
def table(sec,tag,N,bo=1.0,stopk=None,tg=(1.,2.,3.)):
    R=np.load(f'{S}/P_{tag}.npz',allow_pickle=True)['r'].item();G={}
    for e,(m,p,th) in R.items():
        nm=ER[e][0];B=tf(nm,sec);at=feats(nm,sec)[2];M=data(nm);A=arrows(B,N,bo);i=A[:,1].astype(int);w=(i>=m[0])&(i<=m[-1]);A=A[w];i=i[w];f=p[i-m[0]]*A[:,0]
        T=trades(nm,B,A) if stopk is None else trades(nm,B,A,stop=M['o'][np.minimum(B['i1'][i],len(M['o'])-1)]-A[:,0]*stopk*at[i])
        for g,k in (('all arrows',f>-9),('strong agree',f>=th[1]),('agree',(f>=0)),('against',f<0),('strong against',f<-th[1])): G.setdefault(g,{})[e]=({x:(v[k] if hasattr(v,'__len__') else v) for x,v in T.items()},(A[k,5]<0).mean() if k.any() else np.nan)
    for g,v in G.items():
        s='';al={t:[] for t in tg}
        for t in tg:
            s+=' | %gR'%t
            for e,(T,kp) in v.items():
                r=rr(T,t,False);ok=~np.isnan(r);s+=' %4.1f(%+.2f)'%(100*(r[ok]>0).mean(),(r-T['cost'])[ok].mean()) if ok.sum()>4 else '   -    ';al[t].append((r-T['cost'])[ok])
        z=np.concatenate(al[tg[1]]);print('  %-14s n %-26s stays %s'%(g,'/'.join(str(len(T['d'])) for T,_ in v.values()),'/'.join('%2.0f'%(100*k) for _,k in v.values())),s,'| 2R total %+.3f t %+.1f'%(z.mean(),z.mean()/z.std()*np.sqrt(len(z))),flush=True)
if __name__=='__main__':
    sec,tag=int(sys.argv[1]),sys.argv[2]
    for N in[int(x) for x in sys.argv[3].split(',')]:
        for sk in(None,4.):
            print(sec,'arrows of',N,'candles, stop',('the swing' if sk is None else '%g ATR'%sk),'- periods',' '.join(ER));table(sec,tag,N,1.0,sk)
