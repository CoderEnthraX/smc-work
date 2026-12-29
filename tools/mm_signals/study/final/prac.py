"""practical tables. prac.py tgt PERIOD | arr PERIOD"""
import sys
from yr15 import *
from lib import arrows
LVS=np.array([.25,.5,.75,1.,1.5,2.,3.,4.,5.])
def full(nm,sig,st=('low',100,0.),sec=900):
    c=CL(nm,sec);T=walk_(nm,sig,st,sec);M=c.M;mb=1440*40 if nm in('OLD','NEW') else 96*40;W=walk(M['h'],M['l'],M['o'],M['c'],T['k0'],T['d'],T['x']-T['d']*T['risk'],0.,mb,LVS);return T,W
def win(T,W,g,q):
    h=W[:,2+q];s=W[:,0];w=(h>=0)&((s<0)|(h<s));v=g&np.isfinite(W[:,1])&(T['risk']>0)&(w|(s>=0));r=np.where(w,LVS[q],-1.)-T['c'];return v,w,r
if __name__=='__main__':
    lb=sys.argv[2].replace('_',' ');nm,a,b=PER[lb];y=year_(nm)
    if sys.argv[1]=='tgt':
        for nme,th,q in(('dot .37 / 1y .8',.37,.8),('star .42 / 1y 1.25',.42,1.25)):
            T,W=full(nm,sig_(nm,'raw.5',RN,th,1.,1));g=(T['t']>=u(a))&(T['t']<u(b))&(y[T['i']]*T['d']>=q);s='%-12s %-18s n %4d'%(lb,nme,g.sum())
            for z,l in enumerate(LVS): v,w,r=win(T,W,g,z);s+=' | %gR %.0f%% %+.2f'%(l,100*w[v].mean(),r[v].mean())
            print(s,flush=True)
    if sys.argv[1]=='arr':
        P=parts_(nm)[0];nd=parts_(nm)[2];C=calm_(nm);B=tf(nm,900);p5=np.mean([np.clip(P[k],-.5,.5) for k in('r10','r20','r50','r100','r200')],0)
        for N_,an in((100,'Minor'),(644,'Major')):
            A=arrows(B,N_);i=A[:,1].astype(int);d=A[:,0].astype(np.int64);sg=np.zeros(len(B['c']),np.int8);M=data(nm);k0=B['i1'][i];ok=k0<len(M['t']);i,d,k0=i[ok],d[ok],k0[ok];sp=A[ok,3];x=M['o'][k0];mb=1440*40 if nm in('OLD','NEW') else 96*40
            W=walk(M['h'],M['l'],M['o'],M['c'],k0,d,sp,0.,mb,R3);risk=(x-sp)*d;v=np.isfinite(W[:,1])&(risk>0);r=np.full((len(i),3),np.nan)
            for q in range(3): h=W[:,2+q];s=W[:,0];r[:,q]=np.where(v,np.where((h>=0)&((s<0)|(h<s)),q+1.,np.where(s>=0,-1.,np.nan)),np.nan)
            T=dict(i=i,d=d,t=M['t'][k0],r=r,c=np.where(v,(M['sp'][k0]+(.07 if nm[:3]=='XK:' else comm(nm)))/np.where(risk>0,risk,np.nan),np.nan));g=(T['t']>=u(a))&(T['t']<u(b))&(nd[i]>=250);print('%-12s %s arrows all          '%(lb,an),txt(T,g))
            for th in(0.,.15,.3):
                for q in(.8,): print('%-12s %s with state place5 >= %.2f calm 1y >= %.1f'%(lb,an,th,q),txt(T,g&(p5[i]*d>=th)&(C[i]<1)&(y[i]*d>=q)))
            print('%-12s %s with 1y >= .8 only'%(lb,an),txt(T,g&(y[i]*d>=.8)));print('%-12s %s against 1y (<= -.8)'%(lb,an),txt(T,g&(y[i]*d<=-.8)),flush=True)
