import sys,pickle,os
from score5 import *
import datetime as dt
def fix():
    f='prep7.pkl'
    if os.path.exists(f):return pickle.load(open(f,'rb'))
    D=load()
    for k in('1M','3M'):
        r=type('R',(),{})();r.__dict__.update({a:(b.copy() if hasattr(b,'copy') else b) for a,b in D[k][0].items()})
        j=[i for i in range(len(r.c)) if r.h[i]>2075.4 and r.c[i]<2075][:];j=[i for i in j if abs(r.h[i]-2081.783)<.2 or abs(r.h[i]-2081.78)<.2]
        print(k,[(i,str(r.t[i]),r.h[i]) for i in j])
        for i in j:r.h[i]=2067.0
        r.tr=np.r_[r.h[0]-r.l[0],np.maximum(r.h[1:],r.c[:-1])-np.minimum(r.l[1:],r.c[:-1])]
        D[k]=(r.__dict__,m5.prep(r,k,'America/New_York'))
    pickle.dump(D,open(f,'wb'));return D
if __name__=='__main__':
    if sys.argv[1]=='fix':fix();sys.exit()
    D=fix();res=[]
    grid=[dict(T=T,B=B,TF=TF,BC=BC) for T in('T1','T1i','T2','T3','T3b','T6','T7','T8') for B,TF in((0,0),(1,0),(0,1),(1,1)) for BC in(0,1,2)]
    part,parts=(int(v) for v in sys.argv[1:3])
    for o in grid[part::parts]:
        bad={}
        for k in KS:
            r=type('R',(),{})();r.__dict__.update(D[k][0]);z,_=m5.run(r,k,D[k][1],TICK=.01 if k[0]=='B' else .001,**o);b=judge(k,z[:-1] if k in('1W','1M','3M') else z)
            if b:bad[k]=b
        res.append((len(bad),o,bad))
    res.sort(key=lambda x:x[0]);pickle.dump(res,open('score7_%d.pkl'%part,'wb'))
