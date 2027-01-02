"""Minor arrows + results + buy / sell volume of every chart candle (3 estimates + 1 price-only control). python3 bsig.py sec [XK | pair]
estimates: 0 = smaller candles by colour (green = buy, red = sell), 1 = smaller candles by the place of their close, 2 = the chart candle by the place of its close, 3 = control: 0 with every small candle counted as volume 1"""
import sys;sys.argv,A=[sys.argv[0]],sys.argv[1:];sys.path[:0]=['..'];import os,pickle,ev as X
from ev import *
from out4 import out4
sec=int(A[0]);mk=A[1] if len(A)>1 else ''
if mk and mk!='XK':os.environ['EXAM']='1';X.MK='EJ_%s:2000:2100'%mk
def ser():
    if mk and mk!='XK':return X.series(sec)
    r=[]
    for nm in(['XK:2004-06:2011-04','XK:2018-07:2020-12'] if mk else ['OLD','NEW']):
        b=lib.data(nm);d=dict(lib.tf(nm,sec));d['DD']=None;r.append(((b['t'],*(b[k].astype(float) for k in('o','h','l')),b['sp'].astype(float),d['i0'],d['i1'],d['o'],d['h'],d['l'],d['c']),d))
    return r
def split(o,h,l,c,v):
    p=np.r_[o[0],c[:-1]];g=np.where(c>o,1.,np.where(c<o,0.,np.where(c>p,1.,np.where(c<p,0.,.5))));r=h-l;return g*v,np.where(r>1e-9,(c-l)/np.maximum(r,1e-9),.5)*v,g
SR=ser();L=[];out={k:[] for k in('o','h','l','c','v','at','B0','B1','B2','B3','v3','ny')};off=0
for P,d in SR:
    nm=d['name'];m=lib.data(nm);k=1 if not X.MK else 1e3/np.median(m['c']);D=Y.piece(sec,P,d['DD']);o,h,l,c=P[7:];n=len(c);at=D['at'];tu,td=T.turn(c);nu,nd=E.nxt(tu),E.nxt(td);hr=(d['ny']%86400)/3600
    b0,b1,g=split(m['o'],m['h'],m['l'],m['c'],m['v']);ra=lambda x:np.add.reduceat(x.astype(float),d['i0']);r=h-l;v=ra(m['v'])
    for q,x in dict(o=o,h=h,l=l,c=c,v=v,at=at,B0=ra(b0),B1=ra(b1),B2=np.where(r>1e-9,(c-l)/np.maximum(r,1e-9),.5)*v,B3=ra(g),v3=(d['i1']-d['i0']).astype(float),ny=d['ny']).items():out[q].append(x)
    B_,F1,F2=E.events(h,l,E.roll(h,120,1),E.roll(l,120,-1))
    for bo in(1.,2.,3.):
        a=E.arrows(B_,F1,F2,h,l,c,at,bo,tu,td,nu,nd);i,q=a[:,0],a[:,1];dr=np.sign(a[:,2]);sl=np.where(dr==1,l[q],h[q]);ok=(q>460)&((c[i]-sl)*dr>0);i,q,dr,sl=i[ok],q[ok],dr[ok].astype(np.int64),sl[ok]
        R=out4(i,dr,sl,*P[1:5],P[6],60000 if sec<900 else 10**9);f=pd.DataFrame(dict(k=int(bo),i=i+off,q=q+off,t=D['t'][i],d=dr,w1=R[:,0],w2=R[:,1],w3=R[:,2],w4=R[:,3],cost=R[:,4],risk=R[:,5],big=D['big'][i]*dr,hr=hr[i]));L.append(f[(f.risk>0)&f.w4.notna()])
    off+=n
f=pd.concat(L,ignore_index=True)
for j,g in enumerate((.5,1,1.5,2)):f['r%d'%j]=f['w%d'%(j+1)]*(1+g)-1-f.cost
f['a']=f[['r0','r1','r2','r3']].mean(axis=1);o={k:np.nan_to_num(np.concatenate(x).astype(float)) for k,x in out.items()}
pickle.dump((f,o),open(SP+'st31/bs/s%d%s.pk'%(sec,mk),'wb'));print(sec,mk,len(o['c']),f.groupby('k').size().to_dict(),'2R %s'%f.groupby('k').w4.mean().round(3).to_dict(),'buy share',[round(float(o['B%d'%j].sum()/o['v' if j<3 else 'v3'].sum()),3) for j in range(4)],flush=True)
