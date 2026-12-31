# old v2.0 fix 1 vs new, candle by candle. lines / labels / table / globals / tiers: every bar; boxes: what can be seen, on the last bar (end) or every bar (live)
import sys; sys.path.insert(0,'.'); import b as B
from multiprocessing import Pool
from collections import Counter
IG={'pwh','pwl','pmh','pml','tfTxt','G_THM','_capSec','DEPTH','TF_ON','RECENT'}
def vis(e):
    c=Counter()
    for o in e.reg.live['box']:
        if o.dead: continue
        d=o.d; bg=d.get('bgcolor'); bd=d.get('border_color'); tx=d.get('text_color')
        un=lambda x: x is None or callable(x) or x!=x or (isinstance(x,tuple) and x[0] is None)
        if un(bg) and un(bd) and (un(tx) or not d.get('text')): continue
        if un(bd): d=dict(d); d['border_color']=None
        c[B.norm(d)]+=1
    return c
def tfchart(d,tf):
    import numpy as np
    r=d.tfdata(tf); x=B.Data.__new__(B.Data); x.cs=B.TFSEC[tf]
    x.T=np.array(r['t'])//1000; x.O,x.H,x.L,x.C,x.V=(np.array(r[k]) for k in 'ohlcv')
    for k in ('bt','bo','bh','bl','bc','bv','ss','d17','off'): setattr(x,k,getattr(d,k))
    x.css,x.cd17,x.coff=B.session_starts(x.T); x.htf={}
    for a in 'TOHLCV': setattr(x,a+'l',getattr(x,a).tolist())
    x.HLl=x.H2l=x.H3l=x.O4l=x.Cl; x.TMl=[int(t)*1000 for t in x.Tl]
    return x
def modes(E,P,d,ovr):
    tf={60:'15',300:'60',900:'240',3600:'1D'}[d.cs] if 'Study' in ovr['mdSel'] else '60'
    hd=tfchart(d,tf); nk=d.tfdata(tf)['k'][-1]+1
    for e,p in zip(E,P):
        h=B.Env(p,hd,{},False,True); o=[]
        for i in range(nk):
            h.setbar(i,10**9)
            if i==0: h.first()
            o.append(h.g['f_hs']())
        e.hsf=lambda t,k,o=o,tf=tf:(o[k] if t==tf else 1/0)
def run(j):
    nm,ovr,(cs,n0,n,mo),old,new,warm=j; live=mo=='live'
    d=B.Data(cs,n0,n); P=[B.Prog(old,'OLD'),B.Prog(new,'NEW')]; E=[B.Env(p,d,ovr,live,True) for p in P]
    if ovr.get('mdSel'): modes(E,P,d,ovr)
    bad=Counter(); first={}; nal=0; nb=0
    def D(k,i,x):
        bad[k]+=1; first.setdefault(k,(i,str(x)[:700]))
    com=None
    for i in range(n):
        for e in E:
            try: e.step(i,n)
            except Exception as ex:
                import traceback; return nm,cs,n0,mo,'ERROR',i,e.prog.tag,traceback.format_exc()[-900:]
        a,b=E
        for k in ('line','label','table'):
            oa,ob=a.reg.objs[k],b.reg.objs[k]
            if len(oa)!=len(ob): D(k+' count',i,(len(oa),len(ob)))
            for q in a.reg.touched[k]|b.reg.touched[k]:
                if q<len(oa) and q<len(ob) and oa[q].snap()!=ob[q].snap(): D(k,i,(oa[q].snap(),ob[q].snap()))
            a.reg.touched[k].clear(); b.reg.touched[k].clear()
        if live or i==n-1:
            va,vb=vis(a),vis(b); nb+=sum(va.values())
            if va!=vb: 
                x,y=va-vb,vb-va
                D('box',i,(list(x)[:1],list(y)[:1],len(x),len(y)))
        if live:
            nal+=len(a.alerts)
            if a.alerts!=b.alerts and sorted(a.alerts)!=sorted(b.alerts): D('alerts',i,(a.alerts,b.alerts))
        if a.plots!=b.plots: D('plots',i,0)
        ga,gb=B.simple_globals(a.g),B.simple_globals(b.g)
        if com is None: com=(set(ga)&set(gb))-IG-({'k','c','m','on','r','n','x'})-(set() if ovr.get('aRetPct') else {'mLvl','iLvl','nLvl'})-(set() if live else {'pdh','pdl','pwh','pwl','pmh','pml','pd50','tPdh','tPdl','tPwh','tPwl','tPmh','tPml','RESIST','SUPPORT','STRAT_BULL','STRAT_BEAR','LQ','_lvl'})
        for k in com:
            if ga.get(k)!=gb.get(k): D('g:'+k,i,(ga[k],gb.get(k)))
        if B.tiers(a.g,True)!=B.tiers(b.g,True): D('tiers',i,0)
        auto=[sum(1 for k in ('line','label','box') for o in e.reg.objs[k][-3000:] if o.auto) for e in E] if i==n-1 else None
    return nm,cs,n0,mo,dict(bad),first,dict(alerts=nal,boxes=nb,lines=len(E[0].reg.objs['line']),auto=auto,made=[len(e.reg.objs['box']) for e in E])
from sets import S,RUNS
if __name__=='__main__':
    old,new=sys.argv[1:3]; names=sys.argv[3].split(',') if sys.argv[3]!='all' else list(S); rs=[RUNS[int(x)] for x in sys.argv[4].split(',')]
    J=[(k,S[k],r,old,new,0) for k in names for r in rs]
    with Pool(3) as p:
        nb=0
        for r in p.imap_unordered(run,J):
            ok=r[4]=={}; nb+=not ok
            print('OK ' if ok else 'BAD',*(r[:4]+(r[6],) if ok else r),flush=True)
    print('runs',len(J),'bad',nb)
