# final rule: higher timeframe = last closed candle BEFORE the running one (as in the Pine), 30m -> 1D, stop leg / pull, grades
import sys,study as Y;from study import *
HT.update({1800:(86400,604800),180:(3600,14400),14400:(604800,604800)})
def lag(D,sec):
    g=group(HT[sec][0],D['t']);s=np.r_[0,np.flatnonzero(np.diff(g))+1];n=D['n'];first=np.repeat(s,np.diff(np.r_[s,n]));f0=D['H0'][0]
    # state at the first chart candle of the running higher candle = the state before it closes (single-candle case: the one before)
    D['H0'][0]=np.where(first>0,f0[np.maximum(first-1,0)],0);return D
for sec in map(int,sys.argv[1].split(',')):
    Ds=[lag(piece(sec,P),sec) for P in E.series(sec)];mo=months(Ds)
    for st in('leg','pull'):
        f=pd.concat([run(D,'wma',.5,st,sec) for D in Ds]);print('=====',sec//60,'min stop',st,'  all',line(f,mo))
        for a in(1,-1):
            for b in(1,0,-1):m=(f.h0==a)&(f.big==b);print('   HTF %+d daily %+d'%(a,b),line(f[m],mo))
        m=(f.h0==1)&(f.big==1);y=pd.to_datetime(f.t[m],unit='s').dt.year;r=(f.w2*3-1-f.cost)[m]
        if st=='leg':print('   A+ years R at 2R:',' '.join('%d:%+.1f(%d)'%(k%100,v.sum(),v.count()) for k,v in r.groupby(y)),'| buys',line(f[m&(f.d==1)]),'| sells',line(f[m&(f.d==-1)]))
