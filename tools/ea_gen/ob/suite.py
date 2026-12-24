import sys, compare
from multiprocessing import Pool
N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
CFG = [
    ('5m default', 300, 0, {}),
    ('5m all three structures', 300, 0, dict(msInt=True, msInn=True)),
    ('5m internal + inner only', 300, 20000, dict(msMain=False, msInt=True, msInn=True)),
    ('5m no market structure', 300, 0, dict(msNone=True)),
    ('5m not after the break', 300, 0, dict(msInt=True, msAft=False)),
    ('5m discount 50 + oldest', 300, 0, dict(msInt=True, msInn=True, msDisc=True, msOld=True)),
    ('5m discount 70', 300, 40000, dict(msInt=True, msDisc=True, msPct=70.0)),
    ('5m strong only', 300, 0, dict(msInt=True, msInn=True, msStr=True)),
    ('5m sweep check off', 300, 0, dict(msInt=True, msSwp=False)),
    ('5m sweep check on 1 hour', 300, 0, dict(msInt=True, msSwTf='1 hour')),
    ('5m partials 30/30/20 + BE TP1', 300, 0, dict(msInt=True, msInn=True, tpP1=30.0, tpP2=30.0, tpP3=20.0, tpBe='After TP1', rkAmt=500.0)),
    ('5m final TP2 + 50% TP1 + BE TP1', 300, 0, dict(msInt=True, tpFin='TP2', tpP1=50.0, tpBe='After TP1', rkAmt=300.0)),
    ('5m final TP1', 300, 0, dict(msNone=True, tpFin='TP1')),
    ('5m FVG near entry', 300, 0, dict(msInt=True, obEnt='FVG near edge')),
    ('5m FVG 50% + FVG far stop + buffer', 300, 0, dict(msInt=True, obEnt='FVG 50%', obStp='FVG far edge', obBuf=0.5)),
    ('5m stop buffer 2 pips + min FVG', 300, 0, dict(msNone=True, obUnit='Pips', obBuf=2.0, obMinF=3.0)),
    ('5m % units', 300, 0, dict(msNone=True, obUnit='% of price', obBuf=0.02, obMinF=0.01)),
    ('5m kill zones London + NY', 300, 0, dict(msNone=True, kzTL=True, kzTN=True)),
    ('5m kill zones Asia + LC', 300, 0, dict(msInt=True, kzTA=True, kzTC=True)),
    ('5m max open 3', 300, 0, dict(msNone=True, rkMax=3)),
    ('5m expiry 30 + no swing + strict', 300, 0, dict(msInt=True, obExp=30, obSwing=False, obEq=False)),
    ('5m small risk (too small)', 300, 0, dict(msNone=True, rkAmt=2.0)),
    ('1m default (sweep on 5m)', 60, 1000000, {}),
    ('1m all, max 2, partials', 60, 1000000, dict(msInt=True, msInn=True, rkMax=2, tpP1=50.0, tpBe='After TP1', rkAmt=300.0)),
    ('15m all three (sweep on 1h)', 900, 0, dict(msInt=True, msInn=True)),
]
OFF = int(sys.argv[2]) if len(sys.argv) > 2 else 0
def job(c):
    name, cs, n0, cfg = c
    lim = {60: 2000000, 300: 400000, 900: 130000}[cs]
    return compare.cmp(name, cs, min(n0 + OFF * (1 if cs == 300 else 5 if cs == 60 else 1) // (1 if cs != 900 else 3), lim - N), N, cfg)
if __name__ == '__main__':
    with Pool(4) as p:
        res = p.map(job, CFG)
    print('ALL IDENTICAL' if all(res) else '%d of %d differ' % (len(res) - sum(res), len(res)))
