import sys;A=sys.argv[1:];sys.argv=['x','','']
exec(open('r2.py').read().split('for b in sys')[0])
import trade4
kw=eval('dict(%s)'%A[1])
for k in A[0].split(','):
    r=RR[k];z=R();n=len(r.c);a=max(0,n-3000)
    for q in vars(r):setattr(z,q,getattr(r,q)[a:])
    l,p,t,la=trade4.run(z,k,**kw);print('==',k,A[1])
    for q in l[-5:]:print('   ',sh(q))
    print('  waiting',sh(p),'active',bool(t))
