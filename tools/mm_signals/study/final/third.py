"""other markets only: after the 1-year move, does a third fact help? then the same split on gold daily closes"""
import sys
from second import *
G=calc('GOLD');F=G['F'];q=np.mean([F[f'p{n}'] for n in(5,10,20,50,100,200)],0);dG=np.sign(np.nan_to_num(q));kG=(abs(q)>=.36)&(F['u_v14_250']<0)&np.isfinite(F['m250'])&(F['sd']>0)
FG={f:(F[f]*(1 if f[:2]=='u_' else dG)) for f in F if f!='sd'};FG['place']=abs(q);yg=G['y'][5]*dG;yr_=G['t'].astype('datetime64[Y]').astype(int)+1970
def split(lb,mo,mg):
    """within the mask: top / bottom third of every fact on the other markets and on gold (borders from the other markets)"""
    print('==',lb,'other markets days',mo.sum(),'5 days %+.3f (%+.1f)'%mean_t(T[mo],Y[5][mo]),'| gold days',mg.sum(),'%+.3f (%+.1f)'%bt(yg[mg&~np.isnan(yg)],G['t'][mg&~np.isnan(yg)],14));o=[]
    for f in R:
        if f=='sd': continue
        x=R[f];b=np.nanquantile(x[mo],[1/3,2/3]);lo=mo&(x<=b[0]);hi=mo&(x>=b[1]);a,ta=mean_t(T[lo],Y[5][lo]);c,tc=mean_t(T[hi],Y[5][hi]);se=np.sqrt((a/max(abs(ta),.01))**2+(c/max(abs(tc),.01))**2);z=FG[f];gl=mg&(z<=b[0])&~np.isnan(yg);gh=mg&(z>=b[1])&~np.isnan(yg)
        o.append((abs(c-a)/se,'  %-10s others: low third %+.3f high third %+.3f (diff t %+.1f) | gold: low %+.3f (%d) high %+.3f (%d)  1 day low %+.3f high %+.3f'%(f,a,c,(c-a)/se,yg[gl].mean() if gl.sum() else np.nan,gl.sum(),yg[gh].mean() if gh.sum() else np.nan,gh.sum(),np.nanmean((G['y'][1]*dG)[gl]),np.nanmean((G['y'][1]*dG)[gh]))))
    for _,s in sorted(o,reverse=True)[:9]: print(s)
E_=R['m250']
split('aligned + calm',np.ones(len(T),bool),kG)
split('aligned + calm + 1-year >= 0.8',E_>=.8,kG&(FG['m250']>=.8))
split('aligned + calm + 1-year >= 0.8 + place >= .42',(E_>=.8)&(R['place']>=.42),kG&(FG['m250']>=.8)&(FG['place']>=.42))
