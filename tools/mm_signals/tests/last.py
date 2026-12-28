# everything the indicator shows on the newest (still open) candle, calculated separately, at many end points
import sys, datetime, zoneinfo
from cmp import *
NY=zoneinfo.ZoneInfo('America/New_York')
fm=lambda ms: datetime.datetime.fromtimestamp(ms/1000,NY).strftime('%Y-%m-%d %H:%M')
def check1(D,e,K,tick,rnd,full=False):
    s=slice(max(0,e-K+1),e+1); d=Data(D.cs,D.Tl[s],D.Ol[s],D.Hl[s],D.Ll[s],D.Cl[s]); n=len(d.Tl); L=n-1
    # the open candle has run only a part of its way
    o,h,l,c=d.Ol[L],d.Hl[L],d.Ll[L],d.Cl[L]
    q=1.0 if full else rnd.random(); h=round(max(o,o+(h-o)*q),3); l=round(min(o,o-(o-l)*(1.0 if full else rnd.random())),3); c=round(l+(h-l)*rnd.random(),3)
    d=Data(D.cs,d.Tl,d.Ol,d.Hl[:-1]+[h],d.Ll[:-1]+[l],d.Cl[:-1]+[c])
    now=d.TMl[L]+int(rnd.integers(1,D.cs))*1000
    env=make(d,{},tick=tick,vis=(d.TMl[-170],d.TMl[-1]),now=now); run(env)
    dc=Data(D.cs,d.Tl[:-1],d.Ol[:-1],d.Hl[:-1],d.Ll[:-1],d.Cl[:-1])
    mn,mj,R=ref(dc,tol=tick*1e-4); dec=len(('%g'%tick).split('.')[1]); P=lambda x:'%.*f'%(dec,np.floor(x/tick+0.5)*tick)
    H,Lo,C=np.array(d.Hl),np.array(d.Ll),np.array(d.Cl); T=np.array(d.Tl)
    W=lambda i: min(int(np.searchsorted(T,T[i]-7*86400,'left')),max(i-199,0))
    err=[]
    def eq(nm,a,b):
        if a!=b: err.append((nm,a,b))
    # main trade
    ev=mj[1][-1] if mj[1] else None; mt=None
    if ev and ev[0]=='new':
        dr,b,sb,sp,bo=ev[2]; cl=C[b]; step=10.0**np.floor(np.log10(cl*0.005)); r=(np.floor if dr==1 else np.ceil)(round(cl/step,6))*step
        en=r if dr*(r-bo)>=0 else cl; sl=sp-dr*3*tick; j=W(b); hh,ll=H[j:b+1].max(),Lo[j:b+1].min(); tp=ll+(hh-ll)*.625 if dr==1 else hh-(hh-ll)*.625
        if dr*(tp-en)<=0: tp=en+dr*abs(en-sl)
        en,sl,tp=(round(np.floor(x/tick+0.5)*tick,3) for x in (en,sl,tp))
        hit=bool((H[b+1:]>=tp).any() if dr==1 else (Lo[b+1:]<=tp).any()); out=(Lo[L]<=sl) if dr==1 else (H[L]>=sl)
        mt=(dr,b,en,sl,tp,hit,out)
    cell={k:(v['text'],v['tooltip']) for k,v in env.reg.objs['table'][0].d['cells'].items()}
    if mt:
        dr,b,en,sl,tp,hit,out=mt; w='BUY' if dr==1 else 'SELL'; g=dr*(c-en)/tick; gi=int(np.floor(g+0.5)); gt='%s%d pips'%('+' if g>=0 else '',gi)
        eq('row1',cell[(0,1)][0],'MAIN %s  %s'%(w,'TP hit' if hit else gt))
        stt='TP HIT' if hit else 'SL HIT' if out else 'ACTIVE'; body='MAIN %s  %s\nSL %s   TP %s\n%s'%(w,P(en),P(sl),P(tp),stt)
        eq('tip1',cell[(0,1)][1],'MAIN %s %s %s\n%s'%(w,stt.lower(),gt,body))
    else: eq('row1',cell[(0,1)][0],'MAIN  WAIT')
    # range row
    j=W(L); hh,ll=H[j:].max(),Lo[j:].min(); R2=ref(d)[2]
    eq('row3',cell[(0,3)][0],'Range %.1f%%  ATR %.2f%%'%((C[L-1]-ll)/(hh-ll)*100+1e-9,R2[L]/c*100+1e-9))
    pL=(c-ll)/(hh-ll)*100; lg=pL<50; aw=pL-12.5 if lg else 87.5-pL; z='LONG' if lg else 'SHORT'
    eq('row2',cell[(0,2)][0],('Next  ' if aw>0 else 'In  ')+z+' zone')
    byT=T[L]-7*86400<=T[max(L-199,0)]
    eq('tip3',cell[(0,3)][1],'%s\n%s - %s\nLow %s   High %s\n%s zone %s\nSpread --'%('1W' if byT else '200 candles',fm((T[L]-7*86400 if byT else T[L-199])*1000),fm(now),P(ll),P(hh),z.capitalize(),'%.1f%% away'%(aw+1e-9) if aw>0 else 'reached'))
    # last signals
    for r,nm,a in ((4,'Major',mj[0]),(5,'Minor',mn[0])):
        eq(nm,cell[(0,r)][0],nm)
        if a:
            x=a[-1]; eq(nm+' d',cell[(1,r)][0],'BUY' if x[0]==1 else 'SELL'); eq(nm+' bars',cell[(2,r)],('%d bars'%(L-1-x[1]),'BO confirmation '+fm(d.TMl[x[1]]))); eq(nm+' swing',cell[(1,r)][1],'Swing %s  %s'%(P(x[3]),fm(d.TMl[x[2]])))
        else: eq(nm+' none',cell[(2,r)][0],'--')
    s=(d.TMl[L]+D.cs*1000-now)//1000; tl='%dm %ds'%(s//60,s%60) if 60<=s<3600 else '%ds'%s if s<60 else '%dh %dm'%(s//3600,s%3600//60)
    tf={60:'M1',300:'M5',900:'M15',3600:'H1',14400:'H4'}[D.cs]; eq('row0',cell[(0,0)][0],'XAUUSD  \u00b7  %s   %s'%(tf,tl))
    # lines with texts
    want={}
    sw=mj[2]+([mj[3][1]] if mj[3][1] is not None else [])
    if mj[3][0]:
        hi=[x for k,x in enumerate(reversed(sw)) if (k%2==0)==(mj[3][0]==1)]; lo=[x for k,x in enumerate(reversed(sw)) if (k%2==0)==(mj[3][0]==-1)]
        if hi: want['Major High']=(H[hi[0]],hi[0],'Last Major High\n'+P(H[hi[0]]))
        if lo: want['Major Low']=(Lo[lo[0]],lo[0],'Last Major Low\n'+P(Lo[lo[0]]))
    day=np.array(d.css); ds=sorted(set(day.tolist()))
    if len(ds)>1:
        m=day==ds[-2]; f=int(np.flatnonzero(day==ds[-1])[0]); want['PDH']=(H[m].max(),f,'PDH\n'+P(H[m].max())); want['PDL']=(Lo[m].min(),f,'PDL\n'+P(Lo[m].min()))
    if mt:
        rg=dr*(tp-en)/tick; want['TP '+P(tp)]=(tp,b-1,'PROGRESS TARGET\n%s\n%s // %d%% // TO TP %.1f PIPS\nANCHOR %s // RANGE %.1fP'%(P(tp),'HIT' if hit else 'TRACKING',int(np.floor(g/rg*100+0.5)),rg-g,P(en),rg)); want['SL '+P(sl)]=(sl,b-1,body); want[w+' '+P(en)]=(en,b-1,body)
    got={}; rows=[env.g[k] for k in ('rJh','rJl','rPh','rPl','rTp','rSl','rEn')]; ys=[]
    for r in rows:
        if isna(r.lb.d['x']): continue
        got[r.lb.d['text']]=(r.ln.d['y1'],r.ln.d['x1'],r.lb.d['tooltip']); ys.append((r.ln.d['y1'],r.lb.d['y']))
        if r.lb.d['x']!=L+2 or r.ln.d['x2']!=max(L,r.ln.d['x1']+1): err.append(('x',r.lb.d['text']))
        if (abs(r.lb.d['y']-r.ln.d['y1'])>1e-9)!=(not isna(r.ld.d['x1'])) and abs(r.lb.d['y']-r.ln.d['y1'])>env.g['vr']*0.0024: err.append(('leader',r.lb.d['text']))
    if set(got)!=set(want): err.append(('lines',sorted(got),sorted(want)))
    for k in set(got)&set(want):
        if abs(got[k][0]-want[k][0])>1e-6 or got[k][1]!=want[k][1] or got[k][2]!=want[k][2]: err.append((k,got[k],want[k]))
    v=max(H[-170:])-min(Lo[-170:]); ys.sort(); y=[b_ for a_,b_ in ys]
    if any(y[k+1]-y[k]<v*0.047*0.93 for k in range(len(y)-1)): err.append(('text gap',[round((y[k+1]-y[k])/v,4) for k in range(len(y)-1)]))
    return err,(mt is not None),(mt[5] if mt else False),len(got)
if __name__=='__main__':
    p=int(sys.argv[1]); NE=int(sys.argv[2]) if len(sys.argv)>2 else 120; rnd=np.random.default_rng(100+p); tot=0; bad=0; from collections import Counter; kinds=Counter(); t0=time.time()
    if p==0: A,D=user_candles(); tick=0.001; ends=rnd.integers(5200,len(D.Tl),NE)
    else: cs,dt,n=((900,'2022-01-03',30000),(3600,'2021-06-01',20000),(300,'2024-01-02',40000))[p-1]; D=gold(cs,dt,n); tick=0.01; ends=rnd.integers(5200,len(D.Tl),NE)
    st=Counter()
    for e in ends:
        er,a,hit_,nl=check1(D,int(e),5000,tick,rnd); tot+=1; st['trade' if a else 'wait']+=1; st['tp hit']+=hit_
        if er:
            bad+=1; kinds.update(x[0] for x in er)
            if bad<=2: print(p,e,er[:3])
        if time.time()-t0>70: break
    print('part',p,'moments',tot,'wrong',bad,dict(kinds),dict(st),'secs %.0f'%(time.time()-t0))
