import sys,types,pickle,os,numpy as np,pandas as pd
S='/tmp/claude-0/s/626716654269/scratchpad'
sys.path[:0]=[S+'/fix17'];from base import bars,ist
import ref17 as R
sys.path.insert(0,S+'/mm15')
P,E,r1,G1=pickle.load(open(S+'/fix17/states.pkl','rb'))
o_=os.getcwd();os.chdir(S+'/mm15');src=open('score5.py').read();ns={}
i=src.index("WANT={");j=src.index("if __name__");exec(src[i:j],ns);os.chdir(o_);judge=ns['judge'];ns['WANT'].update({'E15m':(('arm',1,1.068),None),'E4h':(('run',1,1.07,1.06598,1.08883),None),'B1W':(('scan',),(-1,120000,123231.10,107602.28,3)),'B2h':(('scan',),(1,60000,55105.97,71891.0,3)),'B3m':(('run',1,48000,47646.43,49337.63),None)});ns['TOL'].update(E15m=2e-5,E4h=2e-5,B1W=.02)
T={}
for k,(r,g) in P.items():
    r=types.SimpleNamespace(**r);b=k[0]=='B';kk=k[1:] if b else k
    T[k]=(r,kk,.01 if b else .001,1,'Etc/UTC' if b else 'America/New_York',g if kk in('1D','1W','1M','3M') else None,119 if k=='1M' else 1 if k=='3M' else None,-2 if kk in('1W','1M','3M') else -1)
for k,(r,c) in E.items():T['E'+k]=(types.SimpleNamespace(**r),k,1e-5,10,'America/New_York',None,119 if k=='4h' else None,c)
T['B1W']=(types.SimpleNamespace(**r1),'1W',.01,1,'Etc/UTC',G1,None,-2)
T['B2h']=(bars('1h','2h','2026-12-29 14:00'),'2h',.01,1,'Etc/UTC',None,None,-1)
T['B3m']=(bars('1m','3min','2026-12-29 14:24'),'3m',.01,1,'Etc/UTC',None,None,-1)
f=lambda z:dict(d=z[0],en=z[1],sl=z[2],tp=z[3],st=z[4],o=z[5]) if z else None
RGC={}
def go(k,**kw):
    r,kk,tick,pip,tz,g,J0,c=T[k]
    if g is None:
        q=(k,R.D30)
        if q not in RGC:RGC[q]=R.ranges(r,kk,tz)
        g=RGC[q]
    return r,R.states(r,kk,tick,pip,tz=tz,RG=g,J0=J0,**kw),c
def score(show=1,**kw):
    bad={};info={}
    for k in T:
        r,st,c=go(k,**kw);x=st[c];z=x['z']
        q=dict(w=f(z) if z and z[4]==0 else None,t=f(z) if z and z[4]==1 else None,last=f(x['last']),arm=x['arm'])
        if k=='E15m' :
            b=[] if q['arm'] and q['arm'][0]==1 and abs(q['arm'][1]-1.068)<1e-7 and not z else ['now %s arm %s'%(z,q['arm'])]
        else:b=judge(k,[q])
        if b:bad[k]=b
        n=c%len(st);info[k]=(n-x['maj'][1],n-z[6-1] if z else None)
    return bad,info
if __name__=='__main__':
    for name,o in (('v1.6',dict(D30=0,AGE='born',RX2=1)),('30 days',dict(D30=1,AGE='born',RX2=1)),('30d + age from swing',dict(D30=1,AGE='swing',RX2=1)),('30d + swing, no RX2',dict(D30=1,AGE='swing',RX2=0)),('30d + age from arm, no RX2',dict(D30=1,AGE='arm',RX2=0))):
        R.__dict__.update(o);bad,info=score();print(name,'|',len(T)-len(bad),'of',len(T),bad,flush=True)
    print(info)
