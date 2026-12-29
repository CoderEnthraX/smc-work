# ref17 + options: PS = what a new Major swing does to an armed setup (0 = resets it (v1.7), 1 = only an opposite swing resets it, 2 = nothing, only the next ARM replaces it)
#                  WS = what takes a waiting order away (0 = every new Major swing (v1.7), 1 = an opposite swing, 2 = the next ARM of any side, 3 = the next ARM of the same side)
#                  RA = an ARM that comes while a trade runs: 1 = is kept and can make its order later (v1.7), 0 = is lost
import sys;sys.path.insert(0,'/tmp/claude-0/s/626716654269/scratchpad/fix17')
from ref17 import *
import ref17 as _R
PS=0;WS=0;RA=1;SLX=0
def states(r,k,tick=.001,pip=1,A=120,N=360,tz='America/New_York',M=62.5,stop=3,cancel=1,expiry=50,RG=None,step=0,cont=None,J0=None):
    n=len(r.c);H,L=RG if RG is not None else ranges(r,k,tz);rnd=lambda x:math.floor(x/tick+.5)*tick
    w=np.arange(1,15)/105.;wt=lambda j:(r.tr[j-13:j+1]*w).sum() if j>=13 else float('nan')
    mi=Zig(A,A-1);ma=Zig(N,N-1 if J0 is None else J0);out=[];last=None
    su=None      # the armed setup: dict(d, num, bar, star, sp, dead, used)
    done=False   # the newest swing had its ARM
    slot=None
    for i in range(n):
        d0=ma.d;mi.step(r,i);new=ma.step(r,i);c=r.c[i];ar=0;aj=0;hi,lo=r.h[i],r.l[i]
        for z in(mi,ma):
            if z.d and not z.arrow and i>=14 and z.e>13:
                s=-z.d;bo=(r.h if z.d==1 else r.l)[z.e]+s*wt(z.e-1);sl=c-r.c[i-14:i].mean()
                if s*(c-bo)>0 and s*sl*14/105>tick*1e-4:
                    z.arrow=True
                    if z is mi:ar=s
                    else:aj=s
        side=-ma.d;opp=new and ma.d!=d0
        plan=lambda s:rnd(L[i]+(H[i]-L[i])*M/100 if s==1 else H[i]-(H[i]-L[i])*M/100)
        if new:
            done=False
            if PS==0 or PS==1 and opp:su=None
        swing=(r.l if side==1 else r.h)[ma.e] if side else None
        fresh=False
        if side and not done and i>ma.e and side*(c-(r.h if side==1 else r.l)[ma.e])>0:
            done=True;st=step or nice(2*r.tr[i-9:i+1].mean());q=round(swing/st,9)
            if RA or not(slot and slot['kind']=='R'):
                su=dict(d=side,num=(math.floor(q)+1 if side==1 else math.ceil(q)-1)*st,bar=i,star=ma.e,sp=swing,dead=False,used=False)
            fresh=True
        if OPP and su and ar==-su['d'] and ar:su['dead']=True
        if OPP and slot and slot['kind']=='W' and ar==-slot['d']:slot=None
        if slot:
            x=slot;d=x['d'];bad_,good=(lo,hi) if d==1 else(hi,lo)
            stopped=d*(bad_-x['sl'])<=1e-9;won=d*(good-x['tp'])>=-1e-9
            if x['kind']=='W':
                if d*(bad_-x['en'])<=1e-9 and d*(x['tp']-x['en'])>0:x['kind']='R';x['t']=i
                elif cancel and x['easy'] and won:slot=None
            if slot and x['kind']!='W':
                if stopped or won:last=dict(x,res=3 if stopped else 2);slot=None
                elif RX2 and x['kind']=='R' and fresh and d==side and (RX2==1 or side*(swing-x['sp'])<0):slot=None
            elif slot and (expiry and i-x['sw']>=expiry or WS==0 and new or WS==1 and opp or WS==2 and fresh or WS==3 and fresh and side==d):slot=None
            elif slot:x['tp']=plan(d)
        if slot is None and su and not su['dead'] and not su['used'] and su['d']*(c-su['num'])>=-1e-9 and (not expiry or i-su['star']<expiry):
            s=su['d'];su['used']=True;slot=dict(kind='W',d=s,en=su['num'],sl=rnd(su['sp']-s*stop*pip*tick),tp=plan(s),t=i,born=i,sp=su['sp'],sw=su['star'],easy=s*(plan(s)-c)>0)
        f=lambda x,s:(x['d'],x['en'],x['sl'],x['tp'],s,x['t'],False)
        ready=su is not None and not su['dead']
        out.append(dict(z=f(slot,0 if slot['kind']=='W' else 1) if slot else None,last=f(last,last['res']) if last else None,arm=(su['d'],su['num'],su['bar'],su['star']) if ready and not su['used'] and not slot and (not expiry or i+1-su['star']<expiry) else None,
            watch=su['d'] if ready else 0,hh=H[i],ll=L[i],maj=(ma.d,ma.e,ma.arrow),mi=(mi.d,mi.e,mi.arrow),ar=ar,aj=aj,new=new,opp=opp,fresh=fresh))
    return out
