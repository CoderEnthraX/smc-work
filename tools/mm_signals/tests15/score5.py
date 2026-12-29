import sys,pickle,os,itertools
from trg import *;import m5
I=lambda x:str(x.tz_convert('Asia/Kolkata'))[5:16]
KS=['15m','30m','1h','2h','3h','4h','1D','1W','1M','3M','B30m','B1h','B4h']
def load():
    f='prep5.pkl'
    if os.path.exists(f):return pickle.load(open(f,'rb'))
    D={}
    for k in KS:
        r=get(k);kk=k[1:] if k[0]=='B' else k;D[k]=(r.__dict__,m5.prep(r,kk,'UTC' if k[0]=='B' else 'America/New_York'));print(k,len(r.c),flush=True)
    pickle.dump(D,open(f,'wb'));return D
# expected: now ('run'|'wait'|'scan'|'arm', side, entry, sl, tp), last trade (side, entry, sl, tp, result) or None = not known
WANT={
'15m':(('run',1,3580,3567.927,3667.158),None),'30m':(('run',1,3600,3567.927,3667.158),None),'1h':(('run',1,3600,3567.927,3746.958),None),
'2h':(('scan',),(1,3600,3502.987,3906.565,3)),'3h':(('run',1,3600,3426.802,3877.996),None),'4h':(('run',1,3600,3426.802,3877.996),None),
'1D':(('scan',),(-1,4400,4550.153,4093.447,3)),'1W':(('wait',-1,5000,5602.228,3745.0),(-1,4500,4550.153,4133.878,3)),
'1M':(('wait',-1,4000,5602.228,3833.352),(-1,2000,2075.285,1836.101,2)),'3M':(('any',-1,4000,5602.228,None),(-1,2000,2075.285,1795.171,2)),
'B30m':(('run',1,45000,40810.63,53700.94),None),'B1h':(('run',-1,50000,50681.36,45536.75),None),'B4h':(('run',1,50000,40810.63,62459.62),None)}
TOL={'1D':25,'1W':25,'1M':25,'3M':25,'B30m':40,'B1h':40,'B4h':40}
def judge(k,o):
    w,l=WANT[k];z=o[-1];tol=TOL.get(k,.02);bad=[]
    near=lambda a,b:b is None or abs(a-b)<=tol
    q=z['t'] or z['w'];st='run' if z['t'] else 'wait' if z['w'] else 'arm' if z['arm'] else 'scan'
    if w[0]=='scan':
        if st!='scan':bad.append('now '+st+str(q and (q['d'],q['en']) or z['arm']))
    elif w[0]=='any':
        if st not in('wait','arm') or (q and (q['d'],q['en'])!=(w[1],w[2])) or (st=='arm' and z['arm'][:2]!=(w[1],w[2])):bad.append('now '+st+str(q and (q['d'],q['en']) or z['arm']))
    elif st!=w[0] or q['d']!=w[1] or abs(q['en']-w[2])>1e-6:bad.append('now '+st+str(q and (q['d'],round(q['en'],3)) or z['arm']))
    elif not(near(q['sl'],w[3]) and near(q['tp'],w[4])):bad.append('sl/tp %.3f %.3f'%(q['sl'],q['tp']))
    if l:
        y=z['last']
        if not y or y['d']!=l[0] or abs(y['en']-l[1])>1e-6 or y['st']!=l[4] or not near(y['sl'],l[2]) or not near(y['tp'],l[3]):bad.append('last '+str(y and (y['d'],y['en'],round(y['sl'],3),round(y['tp'],3),y['st'])))
    return bad
if __name__=='__main__':
    D=load();res=[]
    grid=[]
    for T in('T0','T1','T1i','T2','T3'):
        for LV,WS in(('swing','state'),('swing','cross'),('cross','-')):
            for ST in('trig','swing','prev')+(('cross',) if LV=='cross' else ()):
                for B,TF in((0,0),(1,0),(0,1),(1,1)):grid.append(dict(T=T,LV=LV,WS=WS,ST=ST,B=B,TF=TF))
    part,parts=(int(v) for v in sys.argv[1:3]) if len(sys.argv)>2 else (0,1)
    for o in grid[part::parts]:
        bad={}
        for k in KS:
            r=type('R',(),{})();r.__dict__.update(D[k][0]);z,_=m5.run(r,k,D[k][1],TICK=.01 if k[0]=='B' else .001,**o);b=judge(k,z)
            if b:bad[k]=b
        res.append((len(bad),o,bad))
    res.sort(key=lambda x:x[0]);pickle.dump(res,open('score5_%d.pkl'%part,'wb'))
    for n,o,b in res[:0]:print(13-n,'of 13',' '.join(str(v) for v in o.values()),'|',{k:v for k,v in b.items()} if n<=5 else list(b))
