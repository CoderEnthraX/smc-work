from plant18 import *
import cmp as C
def cont():
    ov=dict(iCo1='1500-1900',iCo2='1500-1900',iCoP=2);return sum(sum(test(k,eur(k,n),'  ',sym='eur',ov=ov,rk=dict(cont=dict(hours=((15*60,19*60),),gap=2)),quiet=True)[0].values()) for k,n in(('5m',4000),('1h',1500)))
def early():
    D=C.gold(14400,'2024-01-03',30000);CS['4h']=14400;r=rr(D);ST=REF.states(r,'4h',.001,1);E=[e for e in range(800,len(D.Tl)) if ST[e-1]['z'] and ST[e-1]['z'][4]==0 and ST[e]['z'] is None and ST[e-1]['easy']][:12];rnd=np.random.default_rng(2);return sum(bool(LL.one('4h',D,e,800,'gold',rnd)[0]) for e in E for _ in range(2))
def zero():
    D=eur('1h',1500);r=rr(D);ST=REF.states(r,'1h',.00001,10,cont=REF.CONT);rnd=np.random.default_rng(2);b=n=0
    for e in range(700,len(D.Tl)):
        z=ST[e-1]['z']
        if z and z[4]==1 and D.Ll[e]<z[1]<D.Hl[e] and n<12:n+=1;b+=bool(LL.one('1h',D,e,700,'eur',rnd,cx=z[1])[0])
    return b
import sys,contextlib,io
nm,f=[('pause from the day candle',cont),('live: target first',early),('sign at 0',zero)][int(sys.argv[1])];a,b=[x[1:] for x in A+B if x[0]==nm][0];g=io.StringIO()
with contextlib.redirect_stdout(g):
    ok=f();mmrun.EXTRA[:]=[(a,b)];bad=f()
print(nm,'| real file wrong',ok,'| planted wrong',bad)
