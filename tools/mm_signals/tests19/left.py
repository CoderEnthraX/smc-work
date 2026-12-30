import sys,io,contextlib,mmrun
from side import *
if sys.argv[1]=='p':
    k,d,s=data(11);mmrun.EXTRA[:]=[('(wH - wL) * 0.125 +','(wH - wL) * 0.15 +')];b=test(k,d,'planted zone 15%',sym='btc')[0];print('zone 15%',b)
else:
    k,d,s=data(int(sys.argv[1]));c=Data(CS[k],*[x[-1100:] for x in(d.Tl,d.Ol,d.Hl,d.Ll,d.Cl)]);n=1100;vis=(c.TMl[-150],c.TMl[-1]);A=env(OLD,c,s,{'iCon':False},True,vis);B=env(NEW,c,s,{},True,vis);C=Counter()
    for i in range(n):
        A.step(i,n);B.step(i,n)
        if i<700:continue
        a,b=draw(A,True),draw(B,True)
        for z in a+b:
            if (z in a)!=(z in b):
                f=dict(eval(z[1]));C[(z[0],f.get('text'),'trade differs' if tr(A)!=tr(B) or F(A.g['suN'])!=F(B.g['suN']) else 'SAME TRADE')]+=1
        if a!=b:
            strip=lambda q:sorted((z[0],str({m:v for m,v in eval(z[1]) if m not in('x','y','x1','x2','y1','y2','style','textalign','text')})) for z in q if z[0]!='box');C['only position: %s'%(strip(a)==strip(b))]+=1
    print(k,s,dict(C))
