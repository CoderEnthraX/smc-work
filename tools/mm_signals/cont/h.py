import sys,os,io
B='/tmp/claude-0/s/626716654269/scratchpad/';sys.path[:0]=[B+'mm15',B+'eu',B+'fit',B+'mm14']
import m5
src=open('/home/user/smc-work/tools/mm_signals/tests15/m5.py').read()
# RX: 1 = a further extreme of the SAME Major swing side (or new same-side swing) ends the running trade; 2 = at the ARM of it; 3 = at the new WAIT; 4 = any Major swing incl. opposite
s=src.replace("AO=0):","AO=0,RX=0):",1)
s=s.replace("if X[i]:p=None;trig=None;lev=None;done=False","if X[i]:\n            p=None;trig=None;lev=None;done=False\n            if t and (RX==4 or RX==1 and t['d']==-d) :t['st']=4;t['x']=i;tr.append(t);t=None",1)
s=s.replace("            if ok:\n                trig=i;","            if ok:\n                if RX==2 and t and t['d']==g:t['st']=4;t['x']=i;tr.append(t);t=None\n                trig=i;",1)
s=s.replace("not (t and BLK):","not (t and BLK and not(RX==3 and t['d']==g)):",1)
s=s.replace("e=e);done=True","e=e);done=True;t=None if RX==3 else t",1)
s=s.replace("        hh,ll=q['H'][i],q['L'][i];TPf","        if RX==5 and X[i] and t and t['d']==-d:t['st']=4;t['x']=i;tr.append(t);t=None\n        hh,ll=q['H'][i],q['L'][i];TPf",1)
assert s.count('RX')==7
ns=m5.__dict__;ns['_S']=s;exec(compile(s,'m5x','exec'),ns)
os.chdir(B+'mm15')
from score7 import *
import score7
if not os.path.exists('prep7.pkl'):
    if not os.path.exists('prep5.pkl'):score7.load()
D=fix()
for RX in(0,2,3,5):
    bad={};n4={}
    for k in KS:
        r=type('R',(),{})();r.__dict__.update(D[k][0]);z,tr=m5.run(r,k,D[k][1],TICK=.01 if k[0]=='B' else .001,T='T3',B=1,AO=1,ARMB=1,TF=0,RX=RX);b=judge(k,z[:-1] if k in('1W','1M','3M') else z);n4[k]=sum(x['st']==4 for x in tr)
        if b:bad[k]=b
    print('RX',RX,13-len(bad),'of 13',bad,'ended early',n4,flush=True)

os.chdir('/tmp/claude-0/s/626716654269/scratchpad/eu');import f as F,types
I2=lambda x:str(x.tz_convert('Asia/Kolkata'))[5:16]
for k,ru,of in(('1m',None,None),('5m',None,None),('15m','15min',None),('30m','30min',None),('1h','1h',None),('2h','2h','1h'),('3h','3h','2h'),('4h','4h','1h')):
    r=F.E.D[k][0] if ru is None else F.agg(ru,of)
    try:q=m5.prep(r,k,'America/New_York')
    except Exception as e:print(k,'prep',repr(e));continue
    cut=np.searchsorted(r.t.asi8,pd.Timestamp('2026-12-29 10:13',tz='UTC').as_unit(r.t.unit).value)-1
    dur=r.t[-1]-r.t[-2]
    while r.t[cut]+dur>pd.Timestamp('2026-12-29 10:13',tz='UTC'):cut-=1
    for RX in(0,2,3,5):
        z,tr=m5.run(r,k,q,TICK=1e-5,PIP=10,T='T3',B=1,AO=1,ARMB=1,TF=0,RX=RX)
        g=lambda x:('RUN' if x['t'] else 'WAIT' if x['w'] else 'ARM' if x['arm'] else 'scan',[round(float((x['t'] or x['w'])[a]),5) for a in('d','en','sl','tp')] if x['t'] or x['w'] else x['arm'] and (int(x['arm'][0]),round(float(x['arm'][1]),5),I2(r.t[x['arm'][2]])))
        print(k,'RX',RX,'15:43 (last closed',I2(r.t[cut]),')',g(z[cut]),'| end',g(z[-2]),'early',sum(x['st']==4 for x in tr))
