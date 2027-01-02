import sys,io,contextlib,run2
P=[('volume of the candle itself','vSp  = vS1[1]','vSp  = vS1',0,2),('close on the wrong side','(d == 1 ? high - close : close - low) <=','(d == 1 ? close - low : high - close) <=',0,0),('big trend not asked','pSt and tNw == d and','pSt and',0,0),('surge window moved','vSq  = vS3[pVn]','vSq  = vS3',0,0),('early rule with Best BO','f_zz(zE, high >= hiN, low <= loN, iBo)','f_zz(zE, high >= hiN, low <= loN, boB)',0,0),
('both without the trend','d != 0 and tNw == d','d != 0',7,1),('both with early arrows','f_zz(zB, high >= hiN, low <= loN, boB)','f_zz(zB, high >= hiN, low <= loN, iBo)',7,1),('swing with two candles','if s.qn == 2','if s.qn == 1',7,1),('leg from the wrong side','ux := xD == 1 ? xHi : xLo','ux := xD == 1 ? xLo : xHi',7,1),('one candle more','bar_index - nz(pUb, -9999) <= pBn','bar_index - nz(pUb, -9999) <= 3 * pBn + 9',7,1),('signal again and again','uP and not uG and','uP and',7,1),
('MACD cross wrong way','pMa ? mcU and not mcU[1]','pMa ? not mcU and mcU[1]',0,4),('MACD state, not cross','pMa ? mcU and not mcU[1] and bar_index > 0','pMa ? mcU',0,4),('signs follow the MACD','f_go(zE, avTu, avTd)','f_go(zE, arU, arD)',0,3)]
import sig31 as G
for k in map(int,sys.argv[1].split(',')):
    nm,a,b,j,p=P[k]
    if nm.startswith('leg'):a=a.replace('ux :=','ux =');b=b.replace('ux :=','ux =')
    run2.XT[:]=[(a,b)];f=io.StringIO()
    with contextlib.redirect_stdout(f):
        try:hit=G.both([0,2]) if p==1 else G.go(j,p)
        except Exception as x:hit='error '+repr(x)[:80]
    if nm.startswith('MACD state') or nm.startswith('MACD'):hit=hit or ('extra 1' not in f.getvalue())
    print('PLANTED %-32s'%nm,'CAUGHT' if hit else 'NOT CAUGHT',hit,flush=True)
