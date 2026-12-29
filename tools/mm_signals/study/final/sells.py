"""buys and sells apart, direction of the last year alone or of 3 lengths together: 57 other markets first, gold as test (daily closes)"""
import warnings;warnings.filterwarnings('ignore')
from law import *
PM={'GOLD','GOLD_micro','SILVER','SILVER-mini','PLAT','PALLAD'}
M=[m for m in allm() if m['n'] not in PM];G=calc('GOLD')
def cell(sel,h,ms,sd=0,era=None):
    T=[];Y=[]
    for m in ms:
        F=m['F'];d,k=sel(F);k=k&np.isfinite(F['m250'])&np.isfinite(F['u_v14_250'])&(F['sd']>0)&~np.isnan(m['y'][h])
        if sd: k=k&(d==sd)
        if era: k=k&(m['t']>=np.datetime64(era[0]))&(m['t']<np.datetime64(era[1]))
        T.append(m['t'][k]);Y.append((m['y'][h]*d)[k])
    T=np.concatenate(T);Y=np.concatenate(Y);return (len(Y),*mean_t(T,Y,14 if h<6 else 28)) if len(Y)>30 else (len(Y),np.nan,np.nan)
sg=lambda x:np.sign(np.nan_to_num(x))
def yr(F): d=sg(F['m250']);return d,d!=0
def v3(F): d=sg(F['m250']);return d,(sg(F['m60'])==d)&(sg(F['m120'])==d)&(d!=0)
def v3n(F): d=sg(F['m250']);return d,~((sg(F['m60'])==d)&(sg(F['m120'])==d))&(d!=0)
def av(F): x=(F['m20']+F['m60']+F['m120']+F['m250'])/4;return sg(x),np.isfinite(x)
def avs(F): x=(F['m20']+F['m60']+F['m120']+F['m250'])/4;return sg(x),np.abs(x)>=.5
def yrs(F): d=sg(F['m250']);return d,np.abs(F['m250'])>=.8
def st(F): d=sg(F['m250']);return d,(np.abs(F['m250'])>=.8)&(F['u_v14_250']<0)&(F['p20']*d>=.1)
def st0(F): d=sg(F['m250']);return d,(F['u_v14_250']<0)&(F['p20']*d>=.1)
def yrc(F): d=sg(F['m250']);return d,(F['u_v14_250']<0)&(d!=0)
def yrn(F): d=sg(F['m250']);return d,(F['u_v14_250']>=0)&(d!=0)
RL=(('1y sign',yr),('1y sign, 60 + 120 days agree',v3),('1y sign, 60 / 120 do not agree',v3n),('average of 20/60/120/250 days',av),('  same, at least .5',avs),('|1y| >= .8',yrs),('1y sign, calm',yrc),('1y sign, not calm',yrn),('calm + upper 40% of 20 days',st0),('STATE calm + 1y>=.8 + upper 40%',st))
ER=(('1900','1995'),('1995','2011'),('2011','2030'))
for who,ms in(('others',M),('gold',[G])):
    for lb,f in RL:
        s='%-7s %-34s'%(who,lb)
        for sd,n in((1,'buys'),(-1,'sells')):
            s+=' | %-5s'%n
            for h in(1,5): s+=' %dd %6d %+.3f (%+.1f)'%(h,*cell(f,h,ms,sd))
            s+=' eras '+' '.join('%+.3f'%cell(f,5,ms,sd,e)[1] for e in ER)
        print(s,flush=True)
