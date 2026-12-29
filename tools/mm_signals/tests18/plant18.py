# planted mistakes in the v1.8 changes: every one must be found by the tests
import sys,io,contextlib,time,mmrun
from own18 import *
import last18 as LL
A=[('day end off','if iCoD and nwDay and not na(mt)\n','if false and nwDay and not na(mt)\n'),('pause from the day candle','coE := bar_index - 1\n','coE := bar_index\n'),('order blocks a CONT','(na(mt) or mt.st == 0) and sB != 0','na(mt) and sB != 0'),('order stays','            coD := sB\n            mt  := na\n','            coD := sB\n'),
 ('hours: close minute','hour(time_close, "America','hour(time, "America'),('hours 1 wrong','input.session("0200-0500"','input.session("0300-0500"'),('half of the range','iCoH / 100 +','iCoH / 105 +'),('pause one shorter','bar_index - coE >= iCoP - 1','bar_index - coE >= iCoP - 2'),('star candle itself','zJ.b < bar_index and (na(coE)','(na(coE)'),
 ('stop from the star','coS := math.round_to_mintick((sB == 1 ? low : high)','coS := math.round_to_mintick((sB == 1 ? zJ.p : zJ.p)'),('entry at the close','Trd.new(coD, time, open, coS','Trd.new(coD, time, close, coS'),('new swing removes the setup','        swA := false\n','        swA := false\n        suU := true\n'),('setup used twice','                suU := true\n','                suU := suU\n')]
B=[('live: day end','if iCoD and nwDay and mt.co and mt.t < time\n            sN := 9','if false\n            sN := 9'),('live: range closed only','lvR ? math.max(nz(rHi, high), high) : rHi','rHi'),('live: stop','sHt := mt.d * ((mt.d == 1 ? low : high) - mt.sl) <= 0','sHt := false'),('live: fill','and mt.d * ((mt.d == 1 ? low : high) - mt.en) <= 0 and mt.d * (mt.tp - mt.en) > 0\n        sN','and false\n        sN'),
 ('live: target first','iCan and mt.ck and tHt ? 4 : 0','false ? 4 : 0'),('row 3: old star','zJ.ok and not f_old(zJ.b, nC + 1)) or','zJ.ok) or'),('row 3: plan','or (wai and m0.d == dZ)','or false'),('setup lines too long','not f_old(suB, nC + 1)      //','true      //'),('sign at 0','gn > 0 ? "+"','gn >= 0 ? "+"')]
if __name__=='__main__':
    W=[('c',)+x for x in A]+[('l',)+x for x in B];p,q=int(sys.argv[1]),int(sys.argv[2])
    for j in range(p,len(W),q):
        ty,nm,a,b=W[j];mmrun.EXTRA[:]=[(a,b)];t0=time.time();hit=n=0;f=io.StringIO()
        try:
            if ty=='c':
                for k,m in(('5m',2500),('15m',3000),('3m',3500)):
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
