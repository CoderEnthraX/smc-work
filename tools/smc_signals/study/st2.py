# A: features of the chart pullback signal.  B: higher timeframe pulled back >= x, trigger on the chart (turn / arrows / chart CHOCH / chart CHOCH or BOS)
import sys,study as Y;from study import *
@nb.njit(cache=True)
def runx(HI,LO,g,h,l):
    a=HI.copy();b=LO.copy();mh=-1e18;ml=1e18
    for i in range(len(h)):
        if i==0 or g[i]!=g[i-1]:mh=h[i];ml=l[i]
        else:mh=max(mh,h[i]);ml=min(ml,l[i])
        a[i]=max(HI[i],mh);b[i]=min(LO[i],ml)
    return a,b
def hpull(D,q,conf,pct,stop,sec):
    t,O,H,L,S,st,en,o,h,l,c=D['P'];X=D['H%d'%q];n=len(c);g=group(HT[sec][q],D['t'])
    first=np.r_[g[1:]!=g[:-1],True];EV=np.where(first,X[1],0);HI,LO=X[4],X[5]
    # at the last chart candle of a higher candle X already is the closed state; inside, extend by the forming candle
    a,b=runx(HI,LO,g,h,l);a=np.where(first,HI,a);b=np.where(first,LO,b)
    cu,cd=D['c_'+conf];A,SL=pulls(X[0].astype(np.int8),EV.astype(np.int8),X[2],X[3],a,b,h,l,c,pct,cu,cd);ok=(A[:,0]>300)&((c[A[:,0]]-SL)*A[:,1]>0);A=A[ok];SL=SL[ok]
    R=outcome(A[:,0],A[:,1],stops(D,A,SL,stop),O,H,L,S,en,60000 if sec<900 else 10**9);i,d=A[:,0],A[:,1]
    f=pd.DataFrame(dict(i=i,t=D['t'][i],d=d,w1=R[:,0],w2=R[:,1],w3=R[:,2],cost=R[:,3],risk=R[:,4]/D['at'][i],kind=A[:,3],s=D['S'][0][i]*d,h1=D['H1'][0][i]*d,big=D['big'][i]*d));return f[f.risk>0]
def prep(D):
    TR,EV=D['S'][:2];D['c_cho']=(EV==2,EV==-2);D['c_ev']=(EV>0,EV<0)
    return D
if __name__=='__main__':
    sec=int(sys.argv[1]);Ds=[prep(piece(sec,P)) for P in E.series(sec)];mo=months(Ds);print('=====',sec//60,'min')
    f=pd.concat([run(D,'wma',.5,'pull',sec) for D in Ds])
    for nm,m in(('all',f.i>=0),('kind CHOCH',f.kind==2),('kind BOS',f.kind==1),('1st BOS',(f.kind==1)&(f.nb==1)),('3rd+ BOS',f.nb>=3),('H0',f.h0==1),('H0+H1',(f.h0==1)&(f.h1==1)),('H0+deep in H0',(f.h0==1)&(f.z0>=.5)),('H0+not deep',(f.h0==1)&(f.z0<.5)),('H0-,H1-',(f.h0==-1)&(f.h1==-1)),('dep>.7',f.dep>.7),('dep<.7',f.dep<=.7),('big',f.big==1),('big-',f.big==-1),('H0+H1+big',(f.h0==1)&(f.h1==1)&(f.big==1)),('H0 big deep',(f.h0==1)&(f.big==1)&(f.z0>=.5))):print('%-14s'%nm,line(f[m],mo))
    for p in(.382,.618,.786):f=pd.concat([run(D,'wma',p,'pull',sec) for D in Ds]);print('pct',p,'H0    ',line(f[f.h0==1],mo))
    for cf in('wma','mm20_1','mm50_1','mm120_1','cho','ev'):
        for st in('pull','w50'):
            f=pd.concat([hpull(D,0,cf,.5,st,sec) for D in Ds]);print('HTF-pull %-7s %-4s all '%(cf,st),line(f,mo))
            if st=='pull':print('%25s big '%'',line(f[f.big==1],mo));print('%25s H1  '%'',line(f[f.h1==1],mo));print('%25s H1- '%'',line(f[f.h1==-1],mo));print('%25s chart same '%'',line(f[f.s==1],mo))
