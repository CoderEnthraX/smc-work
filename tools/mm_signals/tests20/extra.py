import sys,mmrun
from own20 import *
if sys.argv[1]=='age':
    mmrun.EXTRA[:]=[('f_old(suB, bar_index + 1)\n    if cOn','f_old(suB, bar_index)\n    if cOn')]
    for k,m in(('3m',7000),('5m',7000),('30m',3000),('1h',1500)):
        for ov,rk in(({},{}),(dict(iExp=20),dict(expiry=20)),(dict(iExp=8),dict(expiry=8))):print(k,ov,sum(test(k,eur(k,m),' ',sym='eur',quiet=True,ov=ov,rk=rk)[0].values()) and 'CAUGHT')
else:
    import side20 as Q
    src=open('side20.py').read().replace("{'iCon':False}","{}");open('side20b.py','w').write(src);import side20b as Q
    for j in(0,1,2):k,d,s=Q.data(j);Q.go(k,d,s,False,False)
