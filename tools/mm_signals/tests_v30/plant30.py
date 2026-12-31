import sys,io,contextlib,run2
P=[('dip size','zF.p - fEx) >= nFx * fAt','zF.p - fEx) >= 0.9 * nFx * fAt','f'),('turn side','(zF.d == 1 ? avTu : avTd)','(zF.d == 1 ? avUp : avDn)','f'),('two arrows per high','                fDn := true\n','','f'),('ATR of the wrong candle','            fAt := atrP\n','            fAt := atr\n','f'),('stop side','fd == 1 ? slF1 : slF2','fd == 1 ? slF2 : slF1','f'),('stop length','slF1 = ta.lowest(low, nFs)','slF1 = ta.lowest(low, nFs - 10)','f'),('dip kept from the swing before','            fEx := na\n','','f'),('hollow for neutral','tNw == -fd ? (fd == 1 ? "△"','tNw != fd ? (fd == 1 ? "△"','h'),('pale for all','tNw == 0 ? 55 : 0','55','h'),('against filter','(tNw != -fd or nAg)','(tNw == fd or nAg)','a'),('order filter side','tNw == -(rn ? suD : sB)','tNw == (rn ? suD : sB)','m'),('waiting order stays','mt.st == 0 and nMt and tNw == -mt.d','false','m'),('Best on 1h','tfS <= 1800 ? 3.0','tfS <= 3600 ? 3.0','o'),('switch 1 does nothing','    if nFo\n        int eF','    if true\n        int eF','p')]
for k in map(int,sys.argv[1].split(',')):
    nm,a,b,m=P[k];run2.XT[:]=[(a,b)];f=io.StringIO()
    with contextlib.redirect_stdout(f):
        if m in 'fah':
            import fol;hit=fol.go(2,0) if m=='f' else fol.go(4,0) if m=='h' else fol.go(4,2)-1
        elif m=='m':
            import mtf;mtf.go(4);t=f.getvalue();hit=int('WRONG 0' not in t)+int('missing 0' not in t)
        else:
            sys.argv=['x','3'];exec(open('offx.py').read(),{'__name__':'o'});hit=f.getvalue().count('(0,')<9
    print('PLANTED %-32s'%nm,'CAUGHT' if hit else 'NOT CAUGHT',int(hit),flush=True)
