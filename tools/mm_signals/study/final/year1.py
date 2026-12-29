"""second fact chosen on other markets: the 1-year move in the signal direction (m250). borders from the other markets, test on gold: daily closes 1976-2024 and the 15m trades 2005-2026"""
import sys
from second import *
os.environ['EXAM']='1';os.environ['EXAM2']='1'
B=np.nanquantile(R['m250'],[0,.2,.4,.6,.8,1]);print('borders of the 1-year move (other markets, fifths):',' '.join('%.2f'%b for b in B),'| median place',np.median(R['place']))
w=sys.argv[1]
if w=='day':
    G=calc('GOLD');F=G['F'];q=np.mean([F[f'p{n}'] for n in(5,10,20,50,100,200)],0);d=np.sign(np.nan_to_num(q));k=(abs(q)>=.36)&(F['u_v14_250']<0)&np.isfinite(F['m250'])&(F['sd']>0);x=F['m250']*d;yr_=G['t'].astype('datetime64[Y]').astype(int)+1970
    def line(lb,s):
        o='%-34s days %5d'%(lb,s.sum())
        for h in(1,3,5,10):
            y=G['y'][h]*d;v=s&~np.isnan(y);o+=' | %2dd %.1f%% %+.3f (%+.1f)'%(h,100*(y[v]>0).mean(),*bt(y[v],G['t'][v],14 if h<6 else 28))
        e=[]
        for a,b in((1975,1982),(1983,1989),(1990,1996),(1997,2003),(2004,2010),(2011,2017),(2018,2024)): v=s&(yr_>=a)&(yr_<=b)&~np.isnan(G['y'][5]);e.append('%+.2f(%d)'%((G['y'][5]*d)[v].mean() if v.sum()>5 else np.nan,v.sum()))
        print(o,'| 5d by block',' '.join(e),flush=True)
    line('rule',k)
    for i in range(5): line('1-year move fifth %d (%.2f..%.2f)'%(i+1,B[i],B[i+1]),k&(x>=(B[i] if i else -99))&(x<(B[i+1] if i<4 else 99)))
    for th in(0,.5,.8,1.,1.25,1.5): line(f'1-year move >= {th}',k&(x>=th));line(f'1-year move <  {th}',k&(x<th))
    k2=(abs(q)>=.36)&(F['u_v14_250']>=0)&np.isfinite(F['m250'])&(F['sd']>0)
    for th in(.8,): line(f'NOT calm, 1-year move >= {th}',k2&(x>=th));line(f'NOT calm, 1-year move <  {th}',k2&(x<th))
