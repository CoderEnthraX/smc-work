"""the same rule, unchanged borders (measured on gold), on other markets"""
from ac import *
import sys
R3=np.array([1.,2.,3.])
MKT={'XAG':'XAG:2010:2018','EUR':'EUR:2007:2022'};MKT.update({k:f'EJ_{k}:2000:2100' for k in EJS if k!='XAUUSD'})
def walk_(nm,sig,st=('low',100,0.),sec=900,mb=None):
    c=CL(nm,sec);i=np.flatnonzero(sig!=0);k0=c.B['i1'][i];g=k0<len(c.M['t']);i=i[g];k0=k0[g];d=sig[i].astype(np.int64);x=c.M['o'][k0];sp=stops(c,i,d,x,st);mb=mb or (1440*40 if nm in('OLD','NEW') or nm.split(':')[0] in MK else 96*40)
    W=walk(c.M['h'],c.M['l'],c.M['o'],c.M['c'],k0,d,sp,0.,mb,R3);risk=(x-sp)*d;v=np.isfinite(W[:,1])&(risk>0);r=np.full((len(i),3),np.nan)
    for q in range(3): h=W[:,2+q];s=W[:,0];r[:,q]=np.where(v,np.where((h>=0)&((s<0)|(h<s)),q+1.,np.where(s>=0,-1.,np.nan)),np.nan)
    cm=(.07 if nm[:3]=='XK:' else comm(nm));return dict(i=i,d=d,t=c.M['t'][k0],r=r,c=np.where(v,(c.M['sp'][k0]+cm)/np.where(risk>0,risk,np.nan),np.nan),k0=k0,risk=risk,x=x)
def wt(x,t,L=604800):
    if len(x)<5: return np.nan
    w=t//L;o=np.argsort(w,kind='stable');x=x[o];w=w[o];b=np.add.reduceat(x,np.flatnonzero(np.r_[True,w[1:]!=w[:-1]]));return b.sum()/max(np.sqrt((b**2).sum()),1e-9)
def txt(T,m=None,net=True):
    k0=np.ones(len(T['i']),bool) if m is None else m;a='n%5d'%k0.sum()
    for q in range(3):
        k=k0&~np.isnan(T['r'][:,q]);x=(T['r'][:,q]-(T['c'] if net else 0))[k];a+=' | %4.1f%% %+.2fR (%+.1f)'%(100*(T['r'][k,q]>0).mean(),x.mean(),wt(x,T['t'][k])) if k.sum()>4 else ' | -'
    return a
def sig_(nm,kind,rn,th,calm=1.,mode=1,cool=16,warm=250):
    f=score_(nm,kind,rn);C=calm_(nm);nd=parts_(nm)[2];g=(nd>=warm)&((C<calm) if mode==1 else (C>=calm) if mode==-1 else True);return edges((f>=th)&g,(f<=-th)&g,cool)
if __name__=='__main__':
    for m in sys.argv[1:]:
        nm=MKT[m];d=data(nm);f=score_(nm,'raw.5',RN);print(m,str(np.datetime64(int(d['t'][0]),'s'))[:10],str(np.datetime64(int(d['t'][-1]),'s'))[:10],'candles',len(f),'share above the 5%% border %.1f%%'%(100*(abs(f)>=.369).mean()))
        for lb,th in(('dot  .369',.369),('star .422',.422)):
            for q,mo in((' calm',1),(' not calm',-1)):
                T=walk_(nm,sig_(nm,'raw.5',RN,th,1.,mo));print('   %s%-9s'%(lb,q),txt(T),' before costs 1R %+.2f 2R %+.2f'%tuple(np.nanmean(T['r'],0)[:2]),flush=True)
