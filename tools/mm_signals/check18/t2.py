from var import *
_old=score
import sys
def sc2(nm,hk):
    bad=[]
    for k,(tf,r,w,t,J,m) in CASES.items():
        if k=='3M':continue
        ok,s=ev(tf,r,w,t,J,m if m in 'BE' else 'g',hk)
        if not ok and k.startswith('new') and s['z'] is None and hk.get('noarm'):ok=s['last'] is not None
        if not ok:bad.append(k)
    print(nm.ljust(44),19-len(bad),'of 19',bad,flush=True)
pos=lambda p,H,L,d:(p-L)/(H-L) if d==1 else (H-p)/(H-L)
P=sys.argv[1]
if P=='0':
    for z in(0,.05,.1,.125,.13,.135,.15):sc2('A star at range extreme (at star) <= %.3f'%z,dict(same=num,noarm=1,new=lambda s,c,H,L,r,i,la,LT:pos(s['sp'],H[s['star']],L[s['star']],s['d'])<=z+1e-9))
    sc2('A2 same, seen at the order',dict(same=num,noarm=1,new=lambda s,c,H,L,r,i,la,LT:pos(s['sp'],H[i],L[i],s['d'])<=1e-9))
if P=='1':
    for q in(1,2,3,4,5,8,10,11,12):sc2('B close away > %d R'%q,dict(same=num,noarm=1,wait=lambda x,c,H,L,r,i:x['d']*(c-x['en'])>q*abs(x['en']-x['sl'])))
if P=='2':
    for q in(.015,.02,.03,.05,.055,.06,.08):sc2('D number-star < %.3f of range'%q,dict(same=num,noarm=1,new=lambda s,c,H,L,r,i,la,LT:abs(s['num']-s['sp'])>=q*(H[i]-L[i])))
    for q in(.2,.3,.4,.5):
        nice=ns['nice'];sc2('E number-star < %.1f step'%q,dict(same=num,noarm=1,new=lambda s,c,H,L,r,i,la,LT:abs(s['num']-s['sp'])>=q*nice(2*r.tr[s['bar']-9:s['bar']+1].mean())))
    for q in(8,15,20,25,30,40):sc2('F reward/risk > %d'%q,dict(same=num,noarm=1,new=lambda s,c,H,L,r,i,la,LT:((H[i]-L[i])*.625-0)/abs(s['num']-s['sp'])<=q))
if P=='3':
    E=[('5m 23:50',('wait',1,1.0635,1.06281,1.06667)),('15m 19:55',('run',1,1.068,1.06586)),('15m 15:45',('arm',1,1.068)),('4h 15:45',('run',1,1.07,1.06598,1.08883))]
    V={'v1.8':{},'same-side never':dict(same=lambda *a:False),'other number only':dict(same=num),'A':dict(same=num,new=lambda s,c,H,L,r,i,la,LT:pos(s['sp'],H[s['star']],L[s['star']],s['d'])<=.125),'B5':dict(same=num,wait=lambda x,c,H,L,r,i:x['d']*(c-x['en'])>5*abs(x['en']-x['sl'])),'D3':dict(same=num,new=lambda s,c,H,L,r,i,la,LT:abs(s['num']-s['sp'])>=.03*(H[i]-L[i]))}
    for nm,w in E:
        k,t,v,now=PX[nm];e=len(t)-1;v=np.asarray(v);a=max(0,e-5000);r=fr(t[a:e],v[a:e,0],v[a:e,1],v[a:e,2],v[a:e,3])
        for vn,hk in V.items():
            for cn,ct in(('CONT v1.8',REF.CONT),('CONT all hours no day end',dict(REF.CONT,hours=((0,0),),dayend=False)),('no CONT',None)):
                ok,s=ev(k,r,(w,None),1e-5,119 if k=='4h' else None,'E',hk,ct);print(nm,vn,cn,ok,s['z'] and [round(float(x),5) for x in s['z'][:5]]+[s['z'][6]],s['arm'] and round(float(s['arm'][1]),5),flush=True)
