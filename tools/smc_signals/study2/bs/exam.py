"""the one setting for all charts of every method (pool*.pk), checked on data never used for the choice: gold 2004-06..2011-04 + 2018-07..2020-12 and 11 currency pairs (15m candles; 15m chart: candle shape only). python3 exam.py group-number"""
from scan import *;from pool import GN,SE
PR='AUDJPY AUDUSD EURCHF EURGBP EURJPY EURUSD GBPJPY GBPUSD USDCAD USDCHF USDJPY'.split()
if __name__=='__main__':
    for z in sys.argv[1]:
        gn=GN[int(z)];O=pickle.load(open(P+'pool%s.pk'%z,'rb'));R={k:{} for k in O}
        for mk in ['XK']+PR:
            for s in SE[1:]:
                f,o=load('%d%s'%(s,mk));g=groups(f,s)[gn];a=g.a.values
                for k,r in O.items():
                    _,sp,w,p,_=r['B'];q=np.nan_to_num(raw(k,w,g,o,2 if s==900 and sp<2 else sp)[p[0],p[1]],nan=-1e9)>=M[k][2][p[2]]-1e-6
                    R[k][mk,s]=(a[q].sum(),q.sum(),a[~q].sum(),(~q).sum(),g.w4.values[q].sum(),g.w4.values[~q].sum(),(a**2).sum())
        pickle.dump(R,open(P+'ex%s.pk'%z,'wb'))
        print('=====',gn,'gold other years | pairs: marked / rest in R (average of 4 targets), win at 2R, pairs better, charts better')
        def ag(k,it):
            x=np.sum([R[k][i] for i in it],0);n,m=max(x[1],1),max(x[3],1);return x[0]/n,x[2]/m,100*x[4]/n,100*x[5]/m,int(x[1]),(x[0]/n-x[2]/m)/np.sqrt(x[6]/(n+m))/np.sqrt(1/n+1/m)
        for k in sorted(R,key=lambda k:-O[k]['B'][0]):
            G=ag(k,[('XK',s) for s in SE[1:]]);F=ag(k,[(p,s) for p in PR for s in SE[1:]]);d=lambda it:(lambda y:y[0]>y[1])(ag(k,it))
            print('%2d %-36s gold %+.3f/%+.3f %2.0f/%2.0f%% n%4d t%+.1f [%s] | pairs %+.3f/%+.3f %2.0f/%2.0f%% n%5d t%+.1f pairs %d/11 charts %d/6'%(k,M[k][0][:36],*G,' '.join('%+.2f'%(lambda y:y[0]-y[1])(ag(k,[('XK',s)])) for s in SE[1:]),*F,sum(d([(p,s) for s in SE[1:]]) for p in PR),sum(d([(p,s) for p in PR]) for s in SE[1:])))
