import sys, numpy as np, fast as F, replay as RP, ana as A, outcome as OC
for cs in [int(x) for x in sys.argv[1].split(',')]:
    r=F.load(cs,'base'); B=F.Book(r)
    P=dict(RP.DEF); s=B.sig(P)
    yrs=(r['T'][-1]-r['T'][0])/86400/365.25
    print('\n== chart %d s: defaults signals %d (%.1f a year)'%(cs,len(s),len(s)/yrs))
    if not s: continue
    for bf in (1.0,):
        tr=B.trades(s,bf); tr['year']=B.year[tr['I']]
        print('   median risk %.2f  cost %.3fR'%(np.median(tr['rk']),tr['costR'].mean()))
        for R in A.RS: print('  ',A.line(A.st(tr,R),R))
