import sys
from c17 import *
from collections import Counter
import ref17 as ref15
from c17 import CS
OV={};RK={}
def fx(d,k=2.5e-4,b=0.45):                    # gold candles as EURUSD prices (5 decimals): forex precision test
    f=lambda x:[round(b+v*k,5) for v in x];e=Data(d.cs,d.Tl,f(d.Ol),f(d.Hl),f(d.Ll),f(d.Cl));return e
def one(k,D,e,K,sym,tick,rnd,RGf):
    ty,b,q_,tz,tk,pp=SYM[sym];s=slice(max(0,e-K+1),e+1);O_,H,L,Cc=D.Ol[s],D.Hl[s],D.Ll[s],D.Cl[s];T=D.Tl[s];n=len(T);dg=max(0,int(round(-np.log10(tick))))
    o,h,l,c=O_[-1],H[-1],L[-1],Cc[-1];h=round(max(o,o+(h-o)*rnd.random()),dg);l=round(min(o,o-(o-l)*rnd.random()),dg);c=round(l+(h-l)*rnd.random(),dg)
    d=Data(D.cs,T,O_,H[:-1]+[h],L[:-1]+[l],Cc[:-1]+[c]);now=d.TMl[-1]+int(rnd.integers(1,D.cs))*1000
    env=mkenv(d,dict(OV),sym,tick=tick,vis=(d.TMl[-150],d.TMl[-1]),now=now);run(env);g=env.g;err=[]
    dc=Data(D.cs,T[:-1],O_[:-1],H[:-1],L[:-1],Cc[:-1]);r=rr(dc);S=ref15.states(r,k,tick,pp,tz=tz,**(RK if sym=='eur' else {q:v for q,v in RK.items() if q!='cont'}))[-1];z,la,hh,ll=S['z'],S['last'],S['hh'],S['ll'];td=S['todo']
    if td:z=(td[0],o,td[1],np.floor((o+td[0]*RK['cont'][2]*pp*tick)/tick+.5)*tick,1,n-1,True);S=dict(S,z=z)
    P=lambda x:'%.*f'%(dg,np.floor(x/tick+.5)*tick);cell={q:v for q,v in env.reg.objs['table'][0].d['cells'].items()};tx=lambda q:cell[q]['text'];pip=pp*tick
    def eq(nm,a,b):
        if a!=b:
            if nm=='r1' and 'pips' in str(a) and 'pips' in str(b) and abs(abs(S['z'][0]*(c-S['z'][1])/pip)%1-.5)<1e-4 and abs(int(a.split()[-2])-int(b.split()[-2]))==1:return   # exactly x.5 pips
            err.append((nm,a,b))
    pos=(r.c[-1]-ll)/(hh-ll)*100;scn='Scanning'+(' SELL zone' if pos>=87.5 else ' BUY zone' if pos<=12.5 else '');lines={};plan=False;band=False;W=lambda s:'BUY' if s==1 else 'SELL';tms=lambda i:d.TMl[i]
    if z is None and S['arm'] is None:eq('r1',tx((0,1)),scn);kind='scan'
    elif z is None:
        s,num,i0=S['arm'];fe=(r.l if s==1 else r.h)[S['maj'][1]];sl=fe-s*3*pip;tp=ll+(hh-ll)*.625 if s==1 else hh-(hh-ll)*.625;eq('r1',tx((0,1)),'Wait MAIN %s %s'%(W(s),P(num)));plan=True;kind='arm' if S['maj'][2] else 'arm, no arrow'
        eq('hover',cell[(0,1)]['tooltip'].split('\n')[0],'A candle must first close %s %s, then the order waits there'%('above' if s==1 else 'below',P(num)));eq('hover2','ARMED' in cell[(0,1)]['tooltip'],True)
        if S['maj'][2]:lines={'Plan TP '+P(tp):(tp,tms(i0)),'Plan SL '+P(sl):(sl,tms(i0)),'ARM %s %s'%(W(s),P(num)):(num,tms(i0))}
        side=s
    else:
        s,en,sl,tp,st,t,co=z;NM='CONT ' if co else 'MAIN ';t=tms(t);best,worst=(h,l) if s==1 else(l,h);T_=s*(best-tp)>=-1e-9;L_=s*(worst-sl)<=1e-9
        if st==0 and s*(worst-en)<=1e-9 and s*(tp-en)>0:st=3 if L_ else 2 if T_ else 1;t=d.TMl[-1]
        elif st==1:st=3 if L_ else 2 if T_ else 1
        kind={0:'wait',1:'run',2:'tp',3:'sl'}[st];kind=('cont ' if co else '')+kind;pl=int(np.floor(s*(c-en)/pip+.5+1e-6));plan=st==0;band=st>0;side=s
        eq('r1',tx((0,1)),'Wait MAIN %s %s'%(W(s),P(en)) if st==0 else NM+'%s  %s'%(W(s),{1:'%s%d pips'%('+' if s*(c-en)>=0 else '',pl),2:'TP hit',3:'SL hit'}[st]))
        a,b=('Plan ','WAIT ') if st==0 else('','');lines={a+'TP '+P(tp):(tp,t),a+'SL '+P(sl):(sl,t),b+W(s)+' '+P(en):(en,t)}
    if la and kind in('scan','arm','arm, no arrow','wait'):eq('hover last',cell[(0,1)]['tooltip'].split('\n')[-1],'Last trade: '+('CONT ' if la[6] else 'MAIN ')+'%s %s  SL %s  TP %s  %s'%(W(la[0]),P(la[1]),P(la[2]),P(la[3]),{2:'TP HIT',3:'SL HIT'}[la[4]]))
    if pos>=87.5 or pos<=12.5:
        dz=-1 if pos>=87.5 else 1;st_=ref15.nice(2*r.tr[-10:].mean());x=round(r.c[-1]/st_,9);lv=((np.floor(x)+1) if dz==1 else (np.ceil(x)-1))*st_;br=S['watch']==dz;kind+='/break' if br else '/next'
        eq('r2',tx((0,2)),'Breakout @ '+P(lv) if br else 'Next  %s Major'%W(dz));eq('r2 colour',cell[(0,2)]['text_color'],g['color'].new('#FF5D73',0) if callable(getattr(g['color'],'new',None)) and not isinstance(cell[(0,2)]['text_color'],str) else '#FF5D73')
    else:eq('r2',tx((0,2)),'Next  %s zone'%('LONG' if pos<50 else 'SHORT'))
    trl=max(h,r.c[-1])-min(l,r.c[-1]);at=(r.tr[-9:].sum()+trl)/10;q=tx((0,3));x=q.replace('Range ','').replace('ATR ','').replace('%','').split()
    if abs(float(x[0])-pos)>.0501 or abs(float(x[1])-at/c*100)>.00501:err.append(('r3',q,pos,at/c*100))
    w0=max(ref15.start(t_,k,tz) for t_ in r.t[-200:]).tz_convert(tz).strftime('%Y-%m-%d %H:%M');eq('range from',cell[(0,3)]['tooltip'].split('\n')[1].split(' - ')[0],w0)
    got={}
    for q in('rTp','rSl','rEn'):
        o=g[q]
        if not isna(o.lb.d['x']):got[o.lb.d['text']]=(o.ln.d['y1'],o.ln.d['x1'])
    A_=sorted((q.rsplit(' ',1)[0],v) for q,v in got.items());B_=sorted((q.rsplit(' ',1)[0],v) for q,v in lines.items())
    if [x[0] for x in A_]!=[x[0] for x in B_] or any(abs(x[1][0]-y[1][0])>tick*1.01 or x[1][1]!=y[1][1] for x,y in zip(A_,B_)):err.append(('lines',A_,B_))
    if lines:
        eq('SL style',g['rSl'].ln.d['style'],'dotted' if plan else 'dashed');eq('band',not isna(g['bTp'].d['left']),band);col=g['rEn'].lb.d['textcolor'];eq('entry text colour',str(col).upper().find('26E3B0')>=0,side==1)
    elif not isna(g['bTp'].d['left']):err.append(('band without lines',))
    stars=[o for o in env.reg.objs['label'] if not o.dead and o.d['text']=='✡' and o.d['x']==g['zJ'].t]
    if len(stars)!=1:err.append(('star of the newest Major swing',len(stars)))
    ch={'🠅':1,'🠇':-1};ga=sorted((o.d['x'],ch[o.d['text']]) for o in env.reg.objs['label'] if not o.dead and o.d['text'] in ch);eq('arrows on the chart',len(ga),len(g['sg'])+len(S['xr']))
    for i_,e_,s1_ in S['xr']:eq('own arrow drawn',(d.TMl[i_],s1_) in ga,True)
    s_=(d.TMl[-1]+D.cs*1000-now)//1000;eq('clock',tx((0,0)).split('   ')[1],'%dm %ds'%(s_//60,s_%60));eq('name',tx((0,0)).split(' ')[0],{'gold':'XAUUSD','btc':'BTCUSD','eur':'EURUSD'}[sym])
    return err,kind
RUN=[('3m',180,'2025-02-03','gold'),('5m',300,'2024-06-01','eur'),('15m',900,'2022-01-03','eur'),('1h',3600,'2021-06-01','gold'),('4h',14400,'2021-01-04','eur'),('1m',60,'2026-03-02','gold'),('30m',1800,'2022-02-01','gold'),('15m',900,'2024-06-03','gold'),('2h',7200,'2021-06-01','eur'),('1h',3600,'2022-01-03','eur'),('4h',14400,'2022-01-04','gold'),('30m',1800,'2026-10-15','btc')]
if __name__=='__main__':
    if len(sys.argv)>4:OV.update(iCon=True,iCoD=1.0);RK.update(cont=(7,1.0,50))
    for p in (int(x) for x in sys.argv[1].split(',')):
        k,cs,dt,sym=RUN[p];CS[k]=cs;D=btc(k) if sym=='btc' else C.gold(cs,dt,40000);D=fx(D) if sym=='eur' else D;tick=.00001 if sym=='eur' else .01;rnd=np.random.default_rng(p+int(sys.argv[2]) if len(sys.argv)>2 else p);t0=time.time();b=0;n=0;ct=Counter();kk=Counter();K=2200 if p not in(0,5) else 3000
        for e in rnd.integers(min(K,len(D.Tl)//2),len(D.Tl),400):
            er,kd=one(k,D,int(e),K,sym,tick,rnd,None);n+=1;ct[kd]+=1
            if er:
                b+=1;kk.update(x[0] for x in er)
                if b<3:print(er[:3])
            if time.time()-t0>(int(sys.argv[3]) if len(sys.argv)>3 else 24):break
        print(k,sym,'moments',n,'wrong',b,dict(kk),dict(ct),flush=True)
