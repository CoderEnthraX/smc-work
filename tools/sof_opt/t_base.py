import sys, fast as F, replay as RP, ana as A
cs=int(sys.argv[1])
r=F.load(cs,'base'); B=F.Book(r)
P=dict(RP.DEF); s=B.sig(P); tr=B.trades(s)
days=(r['T'][-1]-r['T'][0])/86400*5/7
print('defaults: signals',len(s),'per trading day %.2f'%(len(s)/days))
for R in A.RS: print(A.line(A.st(tr,R),R))
