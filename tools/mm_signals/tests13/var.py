import sys;from t13 import *
import refv
sys.path.insert(0,'../fit')
import inspect
print(inspect.getsource(refv.states)[:200])
I=lambda ms:str(pd.Timestamp(ms,unit='ms',tz='UTC').tz_convert('Asia/Kolkata'))[2:16]
k=sys.argv[1]
TICK=.001;d=dat(k,4500) if k[0]!='B' else None
r=type('R',(),{})();
if d:r.o,r.h,r.l,r.c=(np.array(x) for x in(d.Ol,d.Hl,d.Ll,d.Cl));r.t=pd.to_datetime(np.array(d.Tl),unit='s',utc=True).as_unit('ns')
else:
    sys.path.insert(0,'../btc');import os;os.chdir('../btc');from sim import load;os.chdir('../btc')
    k=k[1:];a=load(k);TICK=.01;r.t=pd.to_datetime(a[:,0],unit='s',utc=True).as_unit('ns');r.o,r.h,r.l,r.c=a[:,1:].T

p=np.r_[r.c[0],r.c[:-1]];r.tr=np.maximum(r.h,p)-np.minimum(r.l,p)
print('=====',k,len(r.c))
for S,X,WC in((4,1,0),(4,1,1)):
    ev=[];Z=refv.states(r,k,TICK,S=S,X=X,ev=ev,WC=WC,tz='UTC' if TICK==.01 else 'America/New_York');z=Z[-1]
    f=lambda q:q and ('BUY' if q[0]==1 else 'SELL',q[1],round(q[2],3),round(q[3],3),{0:'wait',1:'run',2:'TP',3:'SL'}[q[4]],I(q[5]))
    print(k,'S',S,'X',X,'WC',WC,'now',f(z[0]),'| last',f(z[1]),'| R%',round((r.c[-1]-z[3])/(z[2]-z[3])*100,1),'')
