"""the star on smaller scales: move of L days, calm (short / L), price at the edge of its ranges up to L. 57 other markets first, then gold daily. star days themselves left out in the second half"""
import io,contextlib,warnings;warnings.filterwarnings('ignore')
with contextlib.redirect_stdout(io.StringIO()):
    from sells import cell,M,G,sg,ER
import numpy as np
def star(F):
    d=sg(F['m250']);q=np.mean([F[f'p{n}'] for n in(5,10,20,50,100,200)],0);return d,(sg(F['m60'])==d)&(sg(F['m120'])==d)&(np.abs(F['m250'])>=.8)&(F['u_v14_250']<0)&(F['p20']*d>=.1)&(q*d>=.36)&(d!=0)
SC={'250 days':('m250',(5,10,20,50,100,200),'u_v14_250',('m60','m120')),'120 days':('m120',(3,5,10,20,50,100),'u_v14_120',('m20','m60')),'60 days':('m60',(3,5,10,20,50),'u_v14_60',('m20',)),'60 days, 5-day calm':('m60',(3,5,10,20,50),'u_v5_60',('m20',)),'20 days':('m20',(3,5,10,20),'u_v5_20',('m5',))}
def mk(L,yr=0,no=False):
    mv,ps,cl,sm=SC[L]
    def f(F):
        d=sg(F[mv]);q=np.mean([F[f'p{n}'] for n in ps],0);k=np.all([sg(F[x])==d for x in sm],0)&(np.abs(F[mv])>=.8)&(F[cl]<0)&(q*d>=.36)&(d!=0)
        if yr: k=k&(sg(F['m250'])==d*yr)
        if no: k=k&~star(F)[1]
        return d,k
    return f
for who,ms in(('others',M),('gold',[G])):
    for L in SC:
        for tag,yr,no in(('all',0,False),('with the year, no star days',1,True),('against the year',-1,False)):
            f=mk(L,yr,no);print('%-7s %-20s %-28s'%(who,L,tag),' '.join('| %2dd %6d %+.3f (%+.1f)'%(h,*cell(f,h,ms)) for h in(1,3,5,10)),'| 5d eras',' '.join('%+.3f'%cell(f,5,ms,0,e)[1] for e in ER),flush=True)
