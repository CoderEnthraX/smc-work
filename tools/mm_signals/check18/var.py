from b import *
import pickle
src=open('ref18.py').read()
def sub(a,b):
    global src
    assert src.count(a)==1,(src.count(a),a);src=src.replace(a,b)
sub("elif x['kind']=='R' and now and side==d and d*(big_price(r,big)-x['sp'])<0:","elif x['kind']=='R' and now and side==d and HK['same'](setup,x,d,big_price(r,big)):")
sub("elif cancel and x['easy'] and won or now","elif cancel and x['easy'] and won or HK['wait'](x,c,H[i],L[i],r,i) or now")
sub("if slot is None and setup and not setup['used'] and","if slot is None and setup and not setup['used'] and HK['new'](setup,c,H,L,r,i,last,LT) and")
sub("last=dict(x,res=3 if stopped else 2);slot=None","last=dict(x,res=3 if stopped else 2,xb=i);LT.append(last);slot=None")
sub("    slot=None         # the only","    LT=[]\n    slot=None         # the only")
ns={'__name__':'refv','HK':None};exec(compile(src,'refv','exec'),ns)
beyond=lambda su,x,d,p:d*(p-x['sp'])<0
base=dict(same=beyond,wait=lambda *a:False,new=lambda *a:True)
num=lambda su,x,d,p:d*(p-x['sp'])<0 and abs(su['num']-x['en'])>1e-9
SX=pickle.load(open('states18.pkl','rb'));PX=pickle.load(open('eurpics.pkl','rb'))
RGC={}
def fr(t,o,h,l,c):
    return rr(pd.DataFrame(dict(o=o,h=h,l=l,c=c),index=pd.to_datetime(np.asarray(t,np.int64),unit='s',utc=True)))
CASES={}
for k,s in SX.items():
    n=len(s['t']);e=s['c'] if s['c']>=0 else n+s['c'];lo=max(0,e+1-5000);J=s['J0'];q=lambda x:np.asarray(x,float)[lo:e+1]
    CASES[k]=(s['tf'],fr(q(s['t']),q(s['o']),q(s['h']),q(s['l']),q(s['cl'])),s['want'],s['tick'],J,k[0]);RGC[id(CASES[k][1])]=(q(s['H']),q(s['L']))
def addb(nm,m,upto,want):CASES[nm]=(f'{m}m',rr(bars(m,upto).iloc[-5000:]),want,.01,None,'B')
sc=lambda la:(('scan',),la)
addb('new B1m',1,'2026-12-30 12:20',sc((1,47800,47640.38,48640.15,2)));addb('new B3m',3,'2026-12-30 12:21',sc(None))
def ev(tf,r,want,tick,J,m,hk,cont=None):
    ns['HK']=dict(base,**hk);tz='UTC' if m=='B' else 'America/New_York'
    key=id(r)
    if key not in RGC:RGC[key]=REF.ranges(r,tf,tz)
    pip=10 if m=='E' else 1
    s=ns['states'](r,tf,tick,pip,tz=tz,J0=J,RG=RGC[key],cont=cont)[-1];w,la=want;z=s['z'];tol={'B':25,'E':4e-5,'g':.4}.get(m,.4)
    if tf in('1W','1M','3M'):tol=6
    if w[0]=='scan':ok=z is None and s['arm'] is None
    elif w[0]=='arm':ok=s['arm'] is not None and abs(s['arm'][1]-w[2])<tol
    elif w[0] in('wait','any'):ok=z is not None and z[4]==0 and abs(z[1]-w[2])<tol
    else:ok=z is not None and z[4]==1 and all(abs(z[j]-w[j+1])<tol for j in range(1,len(w)-1))
    if ok and la:ok=s['last'] is not None and all(abs(s['last'][j]-la[j])<tol for j in(0,1,2,3))
    return ok,s
def score(nm,hk,show=False):
    bad=[]
    for k,(tf,r,w,t,J,m) in CASES.items():
        ok,s=ev(tf,r,w,t,J,m if m in 'BE' else 'g',hk)
        if not ok:bad.append((k,s['z'] and [round(float(x),4) for x in s['z'][:5]],s['arm'] and round(float(s['arm'][1]),4)) if show else k)
    print(nm.ljust(34),len(CASES)-len(bad),'of',len(CASES),bad,flush=True)
