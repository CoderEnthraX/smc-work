# one engine: MAIN (v1.5 rules + RX2) + CONT in ONE slot
import e as E,f as F,c as C,numpy as np,math,collections,re
R=C.R
src=open('/home/user/smc-work/tools/mm_signals/tests15/ref15.py').read()
s=src.replace("RG=None,step=0):","RG=None,step=0,rx=1,co=None,blk=1,ZZ=None,TPP=50):",1)
s=s.replace("    for i in range(n):\n        was=","    ct=None;cl=[];n0=0\n    for i in range(n):\n        was=",1)
s=s.replace("            arm=((math.floor(q)+1","            if rx and trade and trade['d']==s:trade=None\n            arm=((math.floor(q)+1",1)
s=s.replace("        z=trade or order\n        if z:","        z=(trade or order) if not ct else None\n        idle=trade is None and ct is None and (blk==1 or order is None)\n        if ct:\n            g=ct['d'];w0,b0=(r.l[i],r.h[i]) if g==1 else(r.h[i],r.l[i])\n            if g*(w0-ct['sl'])<=1e-9:ct['res']='SL';cl.append(ct);ct=None\n            elif g*(b0-ct['tp'])>=-1e-9:ct['res']='TP';cl.append(ct);ct=None\n        if z:",1)
s=s.replace("not ended and not used and not trade and s*","not ended and not used and not trade and not ct and s*",1)
s=s.replace("        ready=arm is not None","        if co and idle and trade is None and i+1<n and ma.d and i-ma.e>=co[0]:\n            p=(r.l if s==1 else r.h)[ma.e];x=(r.l if s==1 else r.h)[i]\n            if s*(x-p)<=co[1]*(r.tr[max(0,i-13):i+1].mean() if co[2]=='atr' else pip*tick)+1e-9:\n                e=r.o[i+1];ct=dict(d=s,en=e,sl=x-s*stop*pip*tick,tp=e+s*TPP*pip*tick,i=i+1,t=r.ist[i+1],res='open');order=None\n        ready=arm is not None",1)
s=s.replace("ar=ar,aj=aj,xr=xr))\n    return out","ar=ar,aj=aj,xr=xr,ct=ct and dict(ct)))\n    return out,cl",1)
import types;ns={'__name__':'k'};exec(compile(s,'k15','exec'),ns);states=ns['states']
RG={}
def go(k,**o):
    r=E.D[k][0]
    if k not in RG:RG[k]=R.ranges(r,k,'America/New_York')
    return r,*states(r,k,tick=1e-5,pip=10,RG=RG[k],**o)
if __name__=='__main__':
    for k,ru,of in(('15m','15min',None),('30m','30min',None),('1h','1h',None),('2h','2h','1h'),('4h','4h','1h')):E.D[k]=(F.agg(ru,of),None)
    good=[]
    for blk in(1,2):
      for unit,tols in(('atr',(.1,.15,.2,.25,.3,.35,.4,.5,.6,.8)),('pip',(.2,.3,.4,.5,.6,.8,1,1.2,1.5,2,2.5))):
        for tol in tols:
          for age in list(range(1,13))+[15,20,30]:
            res=[]
            for k,w in(('1m','29 13:34'),('5m','29 18:30')):
                r,o,c=go(k,co=(age,tol,unit),blk=blk);ct=o[-1]['ct'];res.append(bool(ct) and ct['t']==w)
            r,o,c=go('15m',co=(age,tol,unit),blk=blk);j=list(r.ist).index('29 Dec 15:15');q=o[j];a15=q['arm'] and abs(q['arm'][1]-1.068)<1e-9 and not q['ct']
            r,o,c=go('4h',co=(age,tol,unit),blk=blk);j=list(r.ist).index('29 Dec 11:30');q=o[j];a4=q['z'] and q['z'][4]==1 and abs(q['z'][1]-1.07)<1e-9 and not q['ct']
            if all(res):print(blk,unit,tol,age,'1m 5m ok','15m',bool(a15),'4h',bool(a4))
            if all(res) and a15 and a4:good.append((blk,(age,tol,unit)))
    print('ALL FOUR',good)
    for blk,co in good:
        L=[]
        for k in('1m','5m','15m','30m','1h'):
            r,o,c=go(k,co=co,blk=blk);tp=sum(z['res']=='TP' for z in c);net=sum(z['d']*((z['tp'] if z['res']=='TP' else z['sl'])-z['en'])*1e4-1 for z in c)
            q=o[-1];L.append(f"{k}: {len(c)} tr {tp} TP net {net:.0f} now {'CONT '+str(q['ct']['d'])+' '+q['ct']['t'] if q['ct'] else 'MAIN %s %.4f'%(q['z'][4],q['z'][1]) if q['z'] else '-'}")
        print(blk,co,' | '.join(L))
