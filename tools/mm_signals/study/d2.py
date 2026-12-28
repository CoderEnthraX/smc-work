"""more design questions, gold: rest x strength of the trend vote; order of the signal in its trend; recent success; euro trend; hours; other timeframes"""
from d1 import *
from ejtest import EJ
def flat(O,extra=None):
    """all trades of a run in one table"""
    k=['i','d','t','risk','cost','stopi','x','at','hit','k0'];T={q:np.concatenate([O[e][q] for e in O]) for q in k};T['valid']=np.concatenate([O[e]['valid'] for e in O]);T['per']=np.concatenate([np.full(len(O[e]['i']),j) for j,e in enumerate(O)]);T['y']=np.concatenate([yr(O[e]['t']) for e in O]);return T
def cut(O,m):
    """keep the trades of the mask (dict period -> mask)"""
    return {e:{q:(v[m[e]] if isinstance(v,np.ndarray) and len(v)==len(m[e]) else v) for q,v in O[e].items()} for e in O}
if __name__=='__main__':
    w=sys.argv[1]
    if w=='vote':
        for lo,hi in((0,.6),(.6,1.),(1.,9.),(.6,9.)):
            for v0,v1,n in((.01,.49,'weak vote 1/6 - 2/6'),(.5,.99,'vote 3/6 - 5/6'),(1.,9.,'all six agree')):
                def g(c,lo=lo,hi=hi,v0=v0,v1=v1):
                    v=vote(c,*D6);a=np.abs(v);x=np.where((a>=v0)&(a<=v1),np.sign(v),0);p=rpos(c,50);r=rval(c);q=(r>=lo)&(r<hi);l=last(c,500);return q&(x==1)&(p>.25)&(l==1),q&(x==-1)&(p<-.25)&(l==-1)
                sc(f'rest {lo}-{hi} {n}',run2(900,g,ER))
    if w=='tfs':
        for sec,n in((3600,'1h'),(7200,'2h'),(14400,'4h'),(86400,'1D')):
            for lo in(0.,.6,1.): sc(f'{n} own candles rest>={lo}',run2(sec,S_(lo),ER,maxbars=1440*200))
            sc(f'{n} own candles against the trend',run2(sec,gen2(900,0.,9.,side=-1,lastq=0)[0],ER,maxbars=1440*200))
    if w=='order':
        for lo in(.6,1.):
            O=run2(900,S_(lo),ER)
            # number of the signal in its trend phase (same side in a row)
            m={k:{} for k in('1st','2nd-3rd','4th+')};gap={k:{} for k in('<1 day','1-5 days','>5 days / other side')}
            op={k:{} for k in('no trade open','a trade of the same side open')}
            for e in O:
                d=O[e]['d'];t=O[e]['t'];r=np.zeros(len(d),int);k=0
                for j in range(len(d)): k=k+1 if j and d[j]==d[j-1] else 1;r[j]=k
                m['1st'][e]=r==1;m['2nd-3rd'][e]=(r==2)|(r==3);m['4th+'][e]=r>=4
                dt_=np.r_[1e9,np.diff(t)]/86400.;sm=np.r_[False,d[1:]==d[:-1]]
                gap['<1 day'][e]=sm&(dt_<1);gap['1-5 days'][e]=sm&(dt_>=1)&(dt_<5);gap['>5 days / other side'][e]=~sm|(dt_>=5)
                # open = an earlier trade (target 1R) not finished yet
                q=3;endm=np.where(O[e]['hit'][:,q]>=0,O[e]['hit'][:,q],O[e]['stopi']);endm=np.where(endm<0,10**9,endm);o=np.array([any(endm[max(0,j-12):j]>O[e]['k0'][j]) for j in range(len(d))]);op['no trade open'][e]=~o;op['a trade of the same side open'][e]=o
            for a in(m,gap,op):
                for k in a: sc(f'rest>={lo} {k}',cut(O,a[k]))
    if w=='recent':
        for lo in(0.,.6):
            O=run2(900,S_(lo),ER)
            for tg in(1.,2.):
                for N in(5,10,20,40):
                    m={'good':{},'bad':{}}
                    for grp in(('11-12','13-14') if '11-12' in O else list(O)[:2],list(O)[2:]):
                        T=[(e,j,O[e]['k0'][j]) for e in grp for j in range(len(O[e]['i']))];R=np.concatenate([rr(O[e],tg) for e in grp]);q=int(np.flatnonzero(np.isclose(LV,tg))[0])
                        en=np.concatenate([np.where(O[e]['hit'][:,q]>=0,O[e]['hit'][:,q],np.where(O[e]['stopi']>=0,O[e]['stopi'],10**9)) for e in grp]);k0=np.array([x[2] for x in T]);res=np.zeros(len(T))
                        for j in range(len(T)):
                            z=np.flatnonzero((en[:j]<k0[j])&~np.isnan(R[:j]));res[j]=R[z[-N:]].mean() if len(z)>=N else np.nan
                        s=0
                        for e in grp: n=len(O[e]['i']);m['good'][e]=res[s:s+n]>0;m['bad'][e]=res[s:s+n]<=0;s+=n
                    for k in m: sc(f'rest>={lo} last {N} signals at {tg:g}R {k}',cut(O,m[k]))
    if w=='euro':
        # trend vote of the euro at the same time
        for lo in(0.,.6,1.):
            for nm,er in(('EUR:2007:2014',{k:ER[k] for k in list(ER)[:2]}),('EUR:2020:2022',{'21':('NEW',2021,2021),'22':('NEW',2022,2022)})):
                O=run2(900,S_(lo),er);E_=CL(nm,900);ve=vote(E_,*D6);m={k:{} for k in('euro trend the same way','euro mixed','euro trend against')}
                for e in O:
                    j=np.searchsorted(E_.B['t'],O[e]['t']-900,side='right')-1;x=ve[np.maximum(j,0)]*O[e]['d'];m['euro trend the same way'][e]=x>=.5;m['euro mixed'][e]=np.abs(x)<.5;m['euro trend against'][e]=x<=-.5
                for k in m: sc(f'{nm[4:]} rest>={lo} {k}',cut(O,m[k]))
    if w=='hours':
        for lo in(.6,1.):
            O=run2(900,S_(lo),ER)
            for a,b in((18,22),(22,2),(2,5),(5,8),(8,11),(11,14),(14,17)):
                m={}
                for e in O: h=((O[e]['t']+ny_off(O[e]['t']))%86400)//3600;m[e]=(h>=a)&(h<b) if a<b else (h>=a)|(h<b)
                sc(f'rest>={lo} New York {a}-{b} h',cut(O,m))
