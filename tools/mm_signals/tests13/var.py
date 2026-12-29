import sys;from t13 import *
import refv
sys.path.insert(0,'../fit')
import inspect
print(inspect.getsource(refv.states)[:200])
I=lambda ms:str(pd.Timestamp(ms,unit='ms',tz='UTC').tz_convert('Asia/Kolkata'))[2:16]
k=sys.argv[1]
d=dat(k,4500)
r=type('R',(),{})();r.o,r.h,r.l,r.c=(np.array(x) for x in(d.Ol,d.Hl,d.Ll,d.Cl));r.t=pd.to_datetime(np.array(d.Tl),unit='s',utc=True).as_unit('ns')
p=np.r_[r.c[0],r.c[:-1]];r.tr=np.maximum(r.h,p)-np.minimum(r.l,p)
print('=====',k,len(r.c))
for V in(0,1,2):
    L=[];S=refv.states(r,k,.001,V=V,log=L);z=S[-1]
    f=lambda q:q and ('BUY' if q[0]==1 else 'SELL',q[1],round(q[2],3),round(q[3],3),{0:'wait',1:'run',2:'TP',3:'SL',9:'closed'}[q[4]],I(q[5]))
    print('V',V,'now',f(z[0]),'| last',f(z[1]),'| early ends',len(L),[I(int(r.t[i].value//10**6)) for i,_ in L[-4:]])
