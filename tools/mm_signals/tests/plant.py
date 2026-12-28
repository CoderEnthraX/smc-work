import sys, io, contextlib, mmrun
import cmp as C, last as LA
from mmrun import *
PL=[('ATR of the swing candle, not the one before',[('- nd * iBo * atrP','- nd * iBo * atr')]),
('RMA instead of the weighted ATR',[('ta.wma(ta.tr(true), iAtr)','ta.rma(ta.tr(true), iAtr)')]),
('Minor window one candle longer',[('ta.highest(high, iMin)','ta.highest(high, iMin + 1)')]),
('Major window one candle shorter',[('x.t < time - winMs and','x.t <= time - winMs and')]),
('signal allowed on the swing candle',[('bool gN = eN == 0 and f_go(zN)','bool gN = f_go(zN)')]),
('average check left out',[('z.d == 1 and avDn and','z.d == 1 and')]),
('arrow not removed when the swing breaks',[('        Sig s1 = sg.pop()','        Sig s1 = sg.last()')]),
('stop 2 steps instead of 3',[('d * iSl * syminfo.mintick','d * (iSl - 1) * syminfo.mintick')]),
('target from the wrong end',[('wL + (wH - wL) * iTp / 100','wH - (wH - wL) * iTp / 100')]),
('trade kept after its swing broke',[('        mg.pop()\n        mt := na','        mg.pop()')]),
('bars counted with the open candle',[('str.tostring(nC - s.b)','str.tostring(bar_index - s.b)')]),
('day high from the open day',[('    pdH := dHi','    pdH := high')]),
('range with the live price',[('(clC - wLo) / rng','(close - wLo) / rng')]),
('texts not moved apart',[('    f_gap(al, gap)\n','')]),
('open candle left out of the range',[('f_top(qH, high, 1)','f_top(qH, low, 1)')]),
('target hit not seen on the open candle',[('m0.hit or (op and','m0.hit or (false and')])]
if __name__=='__main__':
    p=int(sys.argv[1])
    for k,(nm,ex) in enumerate(PL):
        if k%4!=p: continue
        mmrun.EXTRA[:]=ex; out=io.StringIO(); w=0; e2=0
        O.OEnv.ta_rma=lambda s,site,x,n: s._rma(s.tas(site),x,n)
        try:
            with contextlib.redirect_stdout(out): C.check(C.gold(900,'2024-05-01',4000),{},False)
            w=int(out.getvalue().split('wrong candles')[1].split()[0]); bo='BO diff 0.0e+00' not in out.getvalue()
        except Exception as x: w=-1; bo=repr(x)[:80]
        A,D=user_candles(); rnd=np.random.default_rng(5); n=0
        for e in rnd.integers(5200,len(D.Tl),22):
            try: er=LA.check1(D,int(e),5000,0.001,rnd)[0]
            except Exception as x: er=[repr(x)]
            n+=bool(er)
        print('%-45s'%nm,'CAUGHT' if (w!=0 or bo or n) else 'MISSED','| wrong candles',w,'BO',bo,'| wrong moments',n,'of 22',flush=True)
