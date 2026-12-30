# the file's own Pine at the 32 known EURUSD moments (user's candles, several small feed noises)
import sys,os;sys.path.insert(0,'../c20')
os.chdir('../c21');sys.path.insert(0,'.')
import s1;import a3b;ST=s1.ST;agg=s1.agg;NB=s1.NB
sys.path[:]=[p for p in sys.path if 'mm1' not in p and p not in('.','../c20')];[sys.modules.pop(x,None) for x in('mmrun','cmp','t1','ref20','ref17','eng')]
os.chdir('../mm22');sys.path.insert(0,'.')
from own22 import *
print(MM.SRC[-9:])
def go(n,seed):
    q=agg(a3b.patched(seed),n).iloc[-NB[n]:];k={1:'1m',3:'3m',5:'5m',15:'15m',30:'30m',60:'1h',120:'2h',180:'3h',240:'4h'}[n];CS[k]=60*n
    ex=[] if len(q)>420 else [('ta.highest(high, iMaj)','ta.highest(high, math.min(iMaj, bar_index + 1))'),('ta.lowest(low, iMaj)','ta.lowest(low, math.min(iMaj, bar_index + 1))'),('bar_index < iMaj - 1 ? 0 : f_zz','bar_index < 200 ? 0 : f_zz')]
    d=Data(60*n,q.index.tz_convert('UTC').as_unit('s').asi8,*[q[x].values for x in('open','high','low','close')]);e=mkenv(d,{'iCoX':float(os.environ['LIM'])},'eur',tick=.00001,vis=(d.TMl[-150],d.TMl[-1]),extra=ex);H={}
    def f(en,i):
        g=en.g;t=lambda m:None if isna(m) else(m.d,m.en,m.sl,m.tp,m.st,m.co);arm=isna(g['mt']) and not g['suU'] and i+1-g['suB']<=50;H[i]=(t(g['mt']),t(g['ml']),(g['suD'],g['suN']) if arm else None)
    run(e,each=f);v=[];ix=q.index
    for m,t,kd,s,en in ST:
        if m!=n:continue
        i=int(ix.searchsorted(pd.Timestamp('2026-12-'+t,tz='Asia/Kolkata'),'right'))-1;tr,la,ar=H[i];E=1.06+en*1e-5
        if kd[0]=='L':
            w=tr if tr and tr[4]==1 else la;v.append(bool(w) and w[5]==(kd[1]=='C') and w[0]==s and abs(w[1]-E)<=(7e-5 if w[5] else 1.5e-5))
        elif kd=='-':v.append(tr is None and ar is None)
        elif kd=='A':w=ar if ar else (tr[:2] if tr and tr[4]==0 else None);v.append(bool(w) and w[0]==s and abs(w[1]-E)<1.5e-5)
        else:v.append(bool(tr) and tr[4]==1 and tr[5]==(kd=='C') and tr[0]==s and abs(tr[1]-E)<=(7e-5 if kd=='C' else 1.5e-5))
    return np.array(v,float)
if __name__=='__main__':
    for n in map(int,sys.argv[1].split(',')):
        a=np.mean([go(n,s) for s in range(1,5)],0);print(n,'min',a.tolist(),'sum %.2f of %d'%(a.sum(),len(a)),flush=True)
