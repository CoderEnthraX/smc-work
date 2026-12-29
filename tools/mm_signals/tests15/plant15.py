import sys,io,contextlib,mmrun
from c15 import *
import last15 as LL
A=[('minor 121','ta.highest(high, iMin)','ta.highest(high, iMin + 1)'),('major 361','ta.highest(high, iMaj)','ta.highest(high, iMaj + 1)'),('step 1.9 atr','atS * 2,','atS * 1.9,'),('armed beyond the swing price','(close - zJ.fe) > 0','(close - zJ.p) > 0'),
('armed beyond BO','(close - zJ.fe) > 0','(close - zJ.bo) > 0'),('arrow does not end it','if gN and zN.d == sB and not na(suT)','if false'),('arrow: order stays','" arrow"\n                mt := na','" arrow"\n                mt := mt'),
('any arrow ends it','if gN and zN.d == sB and not na(suT)','if gN and not na(suT)'),('number from the close','f_nxt(zJ.p, sB, f_step())','f_nxt(close, sB, f_step())'),('order only when crossed','lv := sB * (close - suN) > -syminfo.mintick * 0.001 ? suN : na','lv := sB * (close - suN) > -syminfo.mintick * 0.001 and sB * (close[1] - suN) < 0 ? suN : na'),
('two orders per swing','dnJ := true','dnJ := false'),('TP frozen','mt.tp := f_tp(mt.d, wH, wL) ','mt.tp := mt.tp '),('SL after TP','mt.st := sH ? 3 : tH ? 2 : 1\n        else','mt.st := tH ? 2 : sH ? 3 : 1\n        else'),('window from the open','tC - math.round','time - math.round'),
('old order stays','cancelled: new Major swing"\n                mt := na','cancelled: new Major swing"\n                mt := mt'),('month from midnight','int(hN / 60), hN % 60, 0)','0, 0, 0)'),('new swing keeps the setup','        suT := na\n        suN := na\n','        suN := suN\n'),('own arrow never removed','if xg.last().sb == s1.sb','if false'),('own arrow missing','if not gN or zN.b != zJ.b','if false'),('two weeks from the open day','t14  = timestamp(xTz, yN, mN, dN','t14  = timestamp(xTz, year(time, xTz), month(time, xTz), dayofmonth(time, xTz)')]
B2=[('forex pip','0.01 : 0.0001,','0.01 : 0.00001,'),('ARM lines without arrow','arm and zJ.ok)','arm)'),('row 3 forgets the arrow','not na(suT) and not suX              //','not na(suT)              //'),('row 3 by the last arrow','bool sm = zJ.d == -dZ and not na(suT) and not suX ','bool sm = mg.size() > 0 and zJ.d == -dZ '),
('plan SL dashed','wai ? line.style_dotted : line.style_dashed','line.style_dashed'),('band on a plan','and not wai and nz(t0)','and nz(t0)'),('range text from the open candle','(op ? wSP : wS)','wS'),('ARM lines from the last candle','arm ? suT : na','arm ? time : na'),('row 3 green','nxC := #FF5D73','nxC := inS ? #FF5D73 : iCb'),('plan TP of the open candle','f_trd(-zJ.d, suN, zJ.p, rHi, rLo, 0)','f_trd(-zJ.d, suN, zJ.p, math.max(rHi, high), math.min(rLo, low), 0)')]
if __name__=='__main__':
    p,q=int(sys.argv[1]),int(sys.argv[2]);W=[('c',)+x for x in A]+[('l',)+x for x in B2];DD=[('5m',300,'2024-11-01',5000),('1h',3600,'2023-01-03',4000),('4h',14400,'2022-03-01',3000),('1m',60,'2026-03-02',5000)];CA={}
    for j in range(p,len(W),q):
        ty,nm,a,b=W[j];mmrun.EXTRA[:]=[(a,b)];hit=0;t0=time.time();f=io.StringIO()
        if ty=='c':
            if nm.startswith('own'):
                CS['15m']=900;d=C.gold(900,'2025-01-06',1500)
                with contextlib.redirect_stdout(f):bad,_,_=test('15m',d,'  ',tick=.01,quiet=True,ov={'iMin':200,'iMaj':60},rk={'A':200,'N':60})
                print('PLANTED %-34s'%nm,'CAUGHT' if sum(bad.values()) else 'NOT CAUGHT',{x:y for x,y in bad.items() if y},flush=True);continue
            for k,cs,dt,n in DD:
                CS[k]=cs;d=CA.setdefault(k,C.gold(cs,dt,n));RG=CA.setdefault(k+'R',ref15.ranges(rr(d),k,'America/New_York'))
                with contextlib.redirect_stdout(f):bad,_,_=test(k,d,'  ',tick=.01,quiet=True,RG=RG)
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
