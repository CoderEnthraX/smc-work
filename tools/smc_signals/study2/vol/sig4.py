"""signals + results + cumulated volume for the volume grid. python3 sig.py sec [market]"""
import sys;sys.argv,A=[sys.argv[0]],sys.argv[1:];sys.path[:0]=['..','/home/user/smc-work/tools/smc_signals/study2']
import os,ev as X
from ev import *
import numba as nb
@nb.njit(cache=True)
def out4(I,D,ST,O,H,L,S,en,mx):
    G=(.5,1.,1.5,2.);R=np.full((len(I),6),np.nan)
    for q in range(len(I)):
        p=en[I[q]];s=D[q]
        if p>=len(O):continue
        ent=O[p];r=s*(ent-ST[q])
        if r<=0:continue
        R[q,4]=(S[p]+.07)/r;R[q,5]=r;k=0
        for j in range(p,min(len(O),p+mx)):
            if (L[j]<=ST[q] if s==1 else H[j]>=ST[q]):
                for z in range(k,4):R[q,z]=0
                break
            while k<4 and (H[j]>=ent+G[k]*r if s==1 else L[j]<=ent-G[k]*r):R[q,k]=1;k+=1
            if k==4:break
    return R
sec=int(A[0]);mk=A[1] if len(A)>1 else ''
if mk:os.environ['EXAM']='1';X.MK='EJ_%s:2000:2100'%mk if mk!='OANDA' else None
if mk=='OANDA':
    def ser(sec):
        b=lib.data('OANDA');d=lib.tf('OANDA',sec);d['DD']=None;return [((b['t'],*(b[k].astype(float) for k in('o','h','l')),b['sp'].astype(float),d['i0'],d['i1'],d['o'],d['h'],d['l'],d['c']),d)]
    S=ser(sec)
else:S=X.series(sec)
L=[];V=[];off=0
for P,d in S:
    D=Y.piece(sec,P,d['DD']);o,h,l,c=P[7:];n=len(c);at=D['at'];TR,EV,CP,FP,HI,LO,_=D['S'];tu,td=T.turn(c);nu,nd=E.nxt(tu),E.nxt(td);hr=(d['ny']%86400)/3600
    def add(k,i,dr,sl):
        ok=(i>250)&((c[i]-sl)*dr>0);i,dr,sl=i[ok],dr[ok].astype(np.int64),sl[ok];R=out4(i,dr,sl,*P[1:5],P[6],60000 if sec<900 else 10**9)
        f=pd.DataFrame(dict(k=k,i=i+off,t=D['t'][i],d=dr,w1=R[:,0],w2=R[:,1],w3=R[:,2],w4=R[:,3],cost=R[:,4],risk=R[:,5],big=D['big'][i]*dr,h0=D['H0'][0][i]*dr,hr=hr[i]));L.append(f[(f.risk>0)&f.w4.notna()])
    for N,nm in((120,'Minor'),(360,'Major')):
        B_,F1,F2=E.events(h,l,E.roll(h,N,1),E.roll(l,N,-1))
        for bo in((1.,2.,3.) if N==120 else (1.,3.)):A=E.arrows(B_,F1,F2,h,l,c,at,bo,tu,td,nu,nd);i,q=A[:,0],A[:,1];dr=np.sign(A[:,2]);add('%s BO%d'%(nm,bo),i,dr,np.where(dr==1,l[q],h[q]))
    A,SL=T.pulls(TR,EV,CP,FP,HI,LO,h,l,c,.5,tu,td);add('Pullback',A[:,0],A[:,1],SL-A[:,1]*.1*at[A[:,0]])
    V.append(d['v'].astype(float));off+=n
f=pd.concat(L,ignore_index=True);cv=np.r_[0.,np.cumsum(np.concatenate(V))]
f.to_pickle(SP+'st31/rt/rg%d%s.pkl'%(sec,mk));np.save(SP+'st31/rt/rg%d%s.npy'%(sec,mk),cv);print(sec,mk,f.groupby('k').size().to_dict(),flush=True)
