"""quality score = how many of 6 simple facts are true in the direction of the last year. part d = daily closes: 57 other markets, gold; part 15 PERIOD = 15m trades"""
import sys,warnings;warnings.filterwarnings('ignore')
if sys.argv[1]=='d':
    import io,contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        from sells import cell,M,G,sg,ER
    import numpy as np
    def sc_(F):
        d=sg(F['m250']);q=np.mean([F[f'p{n}'] for n in(5,10,20,50,100,200)],0)
        return d,np.sum([sg(F['m60'])==d,sg(F['m120'])==d,np.abs(F['m250'])>=.8,F['u_v14_250']<0,F['p20']*d>=.1,q*d>=.36],0)
    for who,ms in(('others',M),('gold',[G])):
        for s in range(7):
            def f(F,s=s): d,z=sc_(F);return d,(z==s)&(d!=0)
            print('%-7s score %d'%(who,s),' '.join('| %2dd %6d %+.3f (%+.1f)'%(h,*cell(f,h,ms)) for h in(1,5,10)),'| 5d eras',' '.join('%+.3f'%cell(f,5,ms,0,e)[1] for e in ER),'| 5d buys %+.3f sells %+.3f'%(cell(f,5,ms,1)[1],cell(f,5,ms,-1)[1]),flush=True)
else:
    sys.argv=[sys.argv[0],sys.argv[2],'none']
    from base1 import *
    y60=year_(nm,900,60);y120=year_(nm,900,120);sg=lambda x:np.sign(np.nan_to_num(x))
    Fk=dict(m60=sg(y60)==d,m120=sg(y120)==d,y8=abs(y)>=.8,calm=C<1,p20=np.nan_to_num(P['r20'],nan=-9)*d>=.1,p8=f8*d>=.37)
    Z=np.sum([v for v in Fk.values()],0)
    T=walk_(nm,edges(ALLK&TR&(d>0),ALLK&TR&(d<0),16));z=Z[T['i']]
    for s in range(7): print('%-12s score %d per year %4.0f'%(lb,s,(z==s).sum()/((T['t'][-1]-T['t'][0])/31557600)),txt(T,z==s))
    for s in(3,4,5): print('%-12s score >= %d        '%(lb,s),txt(T,z>=s))
