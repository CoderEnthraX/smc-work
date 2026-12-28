"""do the alignment + calm facts improve the arrows of the delivered indicator (v1.0)? every arrow counted, stop = its swing"""
from acm import *
from ic15 import ALL
LG=('r20','r50','r100','r200');MD=('week','r10','r20','r50')
def arr(N_,sec=900):
    A=[]
    for nm in('OLD','EJ_XAUUSD:2018:2020','NEW'):
        B=tf(nm,sec);a=arrows(B,N_);i=a[:,1].astype(int);d=a[:,0].astype(int);M=data(nm);k0=B['i1'][i];g=k0<len(M['t']);i=i[g];d=d[g];k0=k0[g];x=M['o'][k0];sp=a[g,3];W=walk(M['h'],M['l'],M['o'],M['c'],k0,d.astype(np.int64),sp,0.,1440*40 if nm in('OLD','NEW') else 96*40,R3);risk=(x-sp)*d;v=np.isfinite(W[:,1])&(risk>0);r=np.full((len(i),3),np.nan)
        for q in range(3): h=W[:,2+q];s=W[:,0];r[:,q]=np.where(v,np.where((h>=0)&((s<0)|(h<s)),q+1.,np.where(s>=0,-1.,np.nan)),np.nan)
        T=dict(i=i,d=d,t=M['t'][k0],r=r,c=np.where(v,(M['sp'][k0]+comm(nm))/np.where(risk>0,risk,np.nan),np.nan))
        T['all']=score_(nm,'raw.5',RN,sec)[i]*d;T['lg']=score_(nm,'raw.5',LG,sec)[i]*d;T['md']=score_(nm,'raw.5',MD,sec)[i]*d;T['calm']=calm_(nm,sec=sec)[i];g=np.zeros(len(i),bool)
        for e,(n2,p,q) in ALL.items():
            if n2==nm: g|=(T['t']>=p)&(T['t']<q)
        A.append({k:u[g] for k,u in T.items()})
    return {k:np.concatenate([a[k] for a in A]) for k in A[0]}
if __name__=='__main__':
    for nm,N_ in(('Minor arrows (100 candles)',100),('Major arrows (7 days = 644 candles)',644)):
        T=arr(N_);print(nm);print('   %-46s'%'all',txt(T))
        for q in('all','lg','md'):
            lb={'all':'8 ranges','lg':'20-200 days','md':'week-50 days'}[q]
            for a,b in((-.6,-.2),(-.2,0.),(0.,.15),(.15,.3),(.3,.6)):
                m=(T[q]>=a)&(T[q]<b);print('   %-46s'%f'{lb}: place with the arrow {a} .. {b}',txt(T,m),'|| calm',txt(T,m&(T['calm']<1)),flush=True)
