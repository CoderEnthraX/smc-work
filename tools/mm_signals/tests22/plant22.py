# planted mistakes in the v1.8 changes: every one must be found by the tests
import sys,io,contextlib,time,mmrun
from own22 import *
import last22 as LL
A=[('pause one short','bar_index - coE >= iCoP - 1','bar_index - coE >= iCoP - 2'),('pause only after CONT','            coE := bar_index\n','            if mt.co\n                coE := bar_index\n'),('armed setup ignored','na(mt) and not sAl and','na(mt) and'),('setup not used up','cOn and not na(mt) ? mt.st == 1 : false','false'),
 ('near 2.5 -> 2.4','iCoN * pipA','2.4 * pipA'),('candle before not checked','and sB * (close[1] - cN) > syminfo.mintick * 0.001','and true'),('stop cap off','iCoX == 0 or coD','true or coD'),('stop cap without the 3 pips','coD * (open - coS)','coD * (open - coS) - iSl * pipA'),('number in front of the close','float cN = sB * math.floor(sB * close / f_step() + 0.000001)','float cN = sB * math.ceil(sB * close / f_step() - 0.000001)'),
 ('step of the candle before','sB * close / f_step() + 0.000001) * f_step()','sB * close / stC + 0.000001) * stC'),('stop from the close (v1.11)','coD * (open - coS)','coD * (close[1] - coS)'),('wrong wick','float cW = sB == 1 ? low : high','float cW = sB == 1 ? high : low'),('only below 1h','bool cOn = iCon and fxP ','bool cOn = iCon and fxP and tfS < 3600 '),
 ('arrow: old rule','z.d == -1 and avTu and','z.d == -1 and avUp and'),('arrow: old rule SELL','z.d == 1 and avTd and','z.d == 1 and avDn and'),('order age 49','i - b > iExp','i - b > iExp - 1'),('order age 51','i - b > iExp','i - b > iExp + 1'),('age after the fill','        if mt.st == 0 and f_old(mt.b, bar_index)  ','        if mt.st == 0 and f_old(mt.b, bar_index) and mt.d * ((mt.d == 1 ? low : high) - mt.en) > 0  ')]
B=[('live: range closed only','lvR ? math.max(nz(rHi, high), high) : rHi','rHi'),('live: stop','sHt := mt.d * ((mt.d == 1 ? low : high) - mt.sl) <= 0','sHt := false'),('live: fill','and mt.d * ((mt.d == 1 ? low : high) - mt.en) <= 0 and mt.d * (mt.tp - mt.en) > 0 and not f_old(mt.b, bar_index)\n        sN','and false\n        sN'),('live: retest text','"Retest @ " + f_px(m0.en)','"Breakout @ " + f_px(m0.en)'),('live: ARM lines','mg.size() > 0 or tfS < 5000000','mg.size() > 0')]
if __name__=='__main__':
    W=[('c',)+x for x in A]+[('l',)+x for x in B];p,q=int(sys.argv[1]),int(sys.argv[2])
    for j in range(p,len(W),q):
        ty,nm,a,b=W[j];mmrun.EXTRA[:]=[(a,b)];t0=time.time();hit=n=0;f=io.StringIO()
        try:
            if ty=='c':
                for k,m in(('15m',6000),('5m',7000),('1h',1500),('1m',7000),('3m',7000)):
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
