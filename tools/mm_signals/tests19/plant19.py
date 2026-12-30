# planted mistakes in the v1.8 changes: every one must be found by the tests
import sys,io,contextlib,time,mmrun
from own19 import *
import last19 as LL
A=[('same entry ignored','not (iKeT and math.abs(suN','not (false and math.abs(suN'),('any entry stays','math.abs(suN - mt.en) < syminfo.mintick * 0.5','math.abs(suN - mt.en) < 999'),('zone off','swZ := not iZon or','swZ := true or'),('zone 15%','(wH - wL) * 0.125 +','(wH - wL) * 0.15 +'),('zone 10%','(wH - wL) * 0.125 +','(wH - wL) * 0.10 +'),
 ('zone wrong side','(sB == 1 ? wL : wH)) > (wH','(sB == 1 ? wH : wL)) > (wH'),('zone not used','not swA and swZ and','not swA and'),('CONT on','input.bool(false, "CONT trades','input.bool(true, "CONT trades')]
B=[('live: range closed only','lvR ? math.max(nz(rHi, high), high) : rHi','rHi'),('live: stop','sHt := mt.d * ((mt.d == 1 ? low : high) - mt.sl) <= 0','sHt := false'),('live: fill','and mt.d * ((mt.d == 1 ? low : high) - mt.en) <= 0 and mt.d * (mt.tp - mt.en) > 0\n        sN','and false\n        sN')]
if __name__=='__main__':
    W=[('c',)+x for x in A]+[('l',)+x for x in B];p,q=int(sys.argv[1]),int(sys.argv[2])
    for j in range(p,len(W),q):
        ty,nm,a,b=W[j];mmrun.EXTRA[:]=[(a,b)];t0=time.time();hit=n=0;f=io.StringIO()
        try:
            if ty=='c':
                for k,m in(('15m',6000),('5m',5000),('1m',6000)):
                    with contextlib.redirect_stdout(f):bad,_,_=test(k,eur(k,m),'  ',sym='eur',quiet=True)
                    hit+=sum(bad.values())
                    if hit:break
            else:
                for k,m,seed in(('1h',1500,3),('5m',3000,5)):
                    D=eur(k,m);r=rr(D);ST=REF.states(r,k,.00001,10,cont=REF.CONT);rnd=np.random.default_rng(seed);ny=np.asarray((r.t.tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=7)).normalize());N=len(D.Tl)
                    E=[e for e in range(700,N) if ST[e-1]['z'] and((ST[e-1]['z'][6] and ny[e]!=ny[e-1]) or ST[e-1]['z'][4]==0 or (ST[e]['z'] is None and ST[e-1]['z'][4]==1))]+[int(x) for x in rnd.integers(700,N,30)];rnd.shuffle(E)
                    for e in E[:45]:
                        er,_=LL.one(k,D,int(e),700,'eur',rnd);n+=1;hit+=bool(er)
                        if hit or time.time()-t0>40:break
                    if hit:break
        except Exception as x:hit=-1;print(type(x).__name__,str(x)[:150])
        print('PLANTED %-30s'%nm,'CAUGHT' if hit>0 else 'NOT CAUGHT' if hit==0 else 'ERROR',hit,'%.0fs'%(time.time()-t0),flush=True)
