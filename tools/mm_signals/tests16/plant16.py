import sys,io,contextlib,mmrun
from c16 import *
import last16 as LL
A=[('major from candle 120','bar_index < iMaj - 1 ? 0 : f_zz','bar_index < iMin ? 0 : f_zz'),('swing before the fill','    bool fr = na(mt)  ','    if not na(mt) and eJ > 0\n        if mt.st == 0\n            mt := na\n    bool fr = na(mt)  '),
('expiry never','(iExp > 0 and','(false and'),('expiry 51','bar_index - mt.b >= iExp','bar_index - mt.b > iExp'),('target first off','else if iCan and mt.ck and tH','else if false'),('target first always','iCan and mt.ck and tH','iCan and tH'),
('same-side setup does not end it','mt.st == 1 and nA and mt.d == sB','false and nA and mt.d == sB'),('any setup ends it','nA and mt.d == sB and not mt.co','nA and not mt.co'),('swing ends no order','(eJ > 0 or (iExp','(false or (iExp'),
('arrow does not end the order','if mt.st == 0 and zN.d == mt.d','if false'),('any arrow ends the order','if mt.st == 0 and zN.d == mt.d','if mt.st == 0'),('arrow leaves the setup','        suX := true','        suX := false'),
('two orders per swing','dnJ := true','dnJ := false'),('TP frozen','mt.tp := f_tp(mt.d, wH, wL) ','mt.tp := mt.tp '),('step 1.9 atr','atS * 2,','atS * 1.9,'),('order number missing','nw.b := bar_index','nw.b := bar_index - 1'),
('cont: a day younger','bar_index - zJ.b >= iCoA','bar_index - zJ.b >= iCoA - 1'),('cont: distance','<= iCoD * atr +','<= iCoD * 1.2 * atr +'),('cont: entry at the close','time, open, coS, math.round_to_mintick(open','time, close, coS, math.round_to_mintick(close'),('cont: stop','coS := math.round_to_mintick(x - sB * iSl * pipA)','coS := math.round_to_mintick(zJ.p - sB * iSl * pipA)'),
('cont: ended by a setup','mt.d == sB and not mt.co','mt.d == sB'),('cont: also after an ended trade','if iCon and fr and na(mt)','if iCon and na(mt)')]
B2=[('forex pip','0.01 : 0.0001,','0.01 : 0.00001,'),('ARM lines without arrow','arm and zJ.ok)','arm)'),('row 3 forgets the arrow','not na(suT) and not suX              //','not na(suT)              //'),('row 3 by the last arrow','bool sm = zJ.d == -dZ and not na(suT) and not suX ','bool sm = mg.size() > 0 and zJ.d == -dZ '),
('plan SL dashed','wai ? line.style_dotted : line.style_dashed','line.style_dashed'),('band on a plan','and not wai and nz(t0)','and nz(t0)'),('range text from the open candle','(op ? wSP : wS)','wS'),('ARM lines from the last candle','arm ? suT : na','arm ? time : na'),('row 3 green','nxC := #FF5D73','nxC := inS ? #FF5D73 : iCb'),('plan TP of the open candle','f_trd(-zJ.d, suN, zJ.p, rHi, rLo, 0)','f_trd(-zJ.d, suN, zJ.p, math.max(rHi, high), math.min(rLo, low), 0)')]
if __name__=='__main__':
    p,q=int(sys.argv[1]),int(sys.argv[2]);W=[('c',)+x for x in A]+[('l',)+x for x in B2];CA={}
    DD=[('5m',300,'2024-11-01',5000),('1h',3600,'2023-01-03',4000),('4h',14400,'2022-03-01',3000),('1m',60,'2026-03-02',5000),('15m',900,'2022-03-01',9000)]
    for j in range(p,len(W),q):
        ty,nm,a,b=W[j];mmrun.EXTRA[:]=[(a,b)];hit=0;t0=time.time();f=io.StringIO();ct=nm.startswith('cont')
        kw=dict(ov=dict(iCon=True,iCoA=3,iCoD=1.0,iCoT=2000),rk=dict(cont=(3,1.0,2000))) if ct else {}
        if ty=='c':
            for k,cs,dt,n in DD:
                CS[k]=cs;d=CA.setdefault(k,C.gold(cs,dt,n));RG=CA.setdefault(k+'R',ref15.ranges(rr(d),k,'America/New_York'))
                with contextlib.redirect_stdout(f):bad,_,_=test(k,d,'  ',tick=.01,quiet=True,RG=RG,**kw)
                hit+=sum(bad.values())
                if hit:break
        else:
            n=0
            for k,cs,dt,sym in [('15m',900,'2022-01-03','eur'),('5m',300,'2024-06-01','eur'),('30m',1800,'2022-02-01','gold')]:
                CS[k]=cs;D=CA.setdefault(k+sym,C.gold(cs,dt,20000));D=LL.fx(D) if sym=='eur' else D;rnd=np.random.default_rng(5)
                for e in rnd.integers(4000,len(D.Tl),16):
                    er,kd=LL.one(k,D,int(e),1500,sym,.00001 if sym=='eur' else .01,rnd,None);n+=1;hit+=bool(er)
                    if hit>1 or time.time()-t0>14:break
                if hit>1:break
        print('PLANTED %-34s'%nm,'CAUGHT' if hit else 'NOT CAUGHT',hit,k,'%.0fs'%(time.time()-t0),flush=True)
