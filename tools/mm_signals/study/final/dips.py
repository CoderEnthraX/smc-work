"""is there a second kind of day: strong 1-year trend, price in the middle / low part of its short ranges (a dip)? other markets first, gold as test. direction = the 1-year move"""
import sys,warnings;warnings.filterwarnings('ignore')
from law import *
PM={'GOLD','GOLD_micro','SILVER','SILVER-mini','PLAT','PALLAD'}
M=[m for m in allm() if m['n'] not in PM];G=calc('GOLD')
def cell(sel,h,ms):
    T=[];Y=[]
    for m in ms:
        F=m['F'];d=np.sign(np.nan_to_num(F['m250']));k=sel(F,d)&np.isfinite(F['m250'])&np.isfinite(F['u_v14_250'])&(F['sd']>0)&~np.isnan(m['y'][h]);T.append(m['t'][k]);Y.append((m['y'][h]*d)[k])
    T=np.concatenate(T);Y=np.concatenate(Y);return len(Y),*mean_t(T,Y,14 if h<6 else 28)
B10=((-9,-.3),(-.3,-.1),(-.1,.1),(.1,.3),(.3,.44),(.44,9))
for h in(5,10):
    print('--- next %d days, move in the direction of the 1-year trend; columns: place in the last 20 days (0%%-20-40-60-80-94-100%%)'%h)
    for y0,y1 in((.8,1.5),(1.5,99)):
        for lb,cs in(('calm',lambda F:F['u_v14_250']<0),('not calm',lambda F:F['u_v14_250']>=0)):
            for who,ms in(('others',M),('gold',[G])):
                s='%-7s 1y %.1f..%-4s %-8s'%(who,y0,y1,lb)
                for a,b in B10: s+=' | %6d %+.3f (%+.1f)'%cell(lambda F,d:(F['m250']*d>=y0)&(F['m250']*d<y1)&cs(F)&(F['p20']*d>=a)&(F['p20']*d<b),h,ms)
                print(s,flush=True)
