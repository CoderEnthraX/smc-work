# the table and the lines while a candle is still open (random moments): the file's own Pine against the rule text of v1.8
from c22 import *
from collections import Counter
D_=lambda k:{'1m':60,'3m':180,'5m':300,'15m':900,'30m':1800,'1h':3600,'2h':7200,'4h':14400}[k]
def fx(d,k=2.5e-4,b=0.45):
    f=lambda x:[round(b+v*k,5) for v in x];return Data(d.cs,d.Tl,f(d.Ol),f(d.Hl),f(d.Ll),f(d.Cl))
def user(k):
    import importlib.util as U;sp=U.spec_from_file_location('eud','../c4/data.py');m=U.module_from_spec(sp);sys.modules['data_eu']=m;sp.loader.exec_module(m);return m
def one(k,D,e,K,sym,rnd,cx=None):
    ty,b,q_,tz,tick,pp,tc=SYM[sym];s=slice(max(0,e-K+1),e+1);O_,H,L,Cc=[list(x[s]) for x in(D.Ol,D.Hl,D.Ll,D.Cl)];T=D.Tl[s];n=len(T);dg=max(0,int(round(-np.log10(tick))));pip=pp*tick
    o,h,l=O_[-1],H[-1],L[-1];u=rnd.random();h=round(max(o,o+(h-o)*(1 if u<.4 else rnd.random())),dg);l=round(min(o,o-(o-l)*(1 if u<.4 else rnd.random())),dg);c=round(l+(h-l)*rnd.random(),dg)
    if cx is not None and l<=cx<=h:c=round(cx,dg)
    d=Data(D.cs,T,O_,H[:-1]+[h],L[:-1]+[l],Cc[:-1]+[c]);now=d.TMl[-1]+int(rnd.integers(1,D.cs))*1000
    env=mkenv(d,{},sym,tick=tick,vis=(d.TMl[-150],d.TMl[-1]),now=now);run(env);g=env.g;err=[]
    dc=Data(D.cs,T[:-1],O_[:-1],H[:-1],L[:-1],Cc[:-1]);r=rr(dc);S=REF.states(r,k,tick,pp,tz=tz,RG=REF.ranges(r,k,tz),cont=cont_of(sym,{},{}))[-1];hh,ll=S['hh'],S['ll'];rnd_=lambda x:np.floor(x/tick+.5)*tick
    P=lambda x:'%.*f'%(dg,rnd_(x));W=lambda s_:'BUY' if s_==1 else 'SELL';cell=env.reg.objs['table'][0].d['cells'];tx=lambda q:cell[q]['text']
    def eq(nm,a,w):
        if a!=w:err.append((nm,a,w))
    # the trade in the open candle
    z=S['z'];la=S['last'];td=S['todo'];new=False
    if td and td[0]*(o-td[1])/pip<=25+1e-6:z=(td[0],o,td[1],rnd_(o+td[0]*50*pip),1,n-1,True);new=True
    ny=lambda t:(pd.Timestamp(t,unit='s',tz='UTC').tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=7)).normalize();kind=''
    if z:
        s_,en,sl,tp,st,t,co=z;best,worst=(h,l) if s_==1 else(l,h);t=d.TMl[t];SLh=s_*(worst-sl)<=1e-9;TPh=s_*(best-tp)>=-1e-9
        if st==0 and s_*(worst-en)<=1e-9 and s_*(tp-en)>0 and n-1-S['star']<=50:st=1;t=d.TMl[-1];kind='fill/'
        if st==1 and(SLh or TPh):la=(s_,en,sl,tp,3 if SLh else 2,0,co);z=None;kind+='stopped/' if SLh else 'target/'
        elif st==0 and S['easy'] and TPh:z=None;kind+='target first/'
        else:z=(s_,en,sl,tp,st,t,co)
    X=S['setup'];arm=z is None and X is not None and not X[5] and n-1-X[3]<=50
    H2,L2=max(hh,h),min(ll,l);cl=r.c[-1];pos=(cl-L2)/max(H2-L2,tick)*100;zone=1 if pos<=12.5 else -1 if pos>=87.5 else 0;scn='Scanning'+{1:' BUY zone',-1:' SELL zone',0:''}[zone];lines={}
    if z:
        s_,en,sl,tp,st,t,co=z;x=s_*(c-en)/pip;pl=int(np.floor(x+.5));plan=s_ if st==0 else 0;kind+='wait' if st==0 else 'cont' if co else 'main'
        r1='Wait MAIN %s %s'%(W(s_),P(en)) if st==0 else '%s %s  %s%d pips'%('CONT' if co else 'MAIN',W(s_),'+' if x>1e-7 else '',pl)
        a,b_=('Plan ','WAIT ') if st==0 else('','');lines={a+'TP '+P(tp):t,a+'SL '+P(sl):t,b_+W(s_)+' '+P(en):t}
    elif arm:
        s_,num,i0,star,sp,_=X;sl=sp-s_*3*pip;tp=ll+(hh-ll)*.625 if s_==1 else hh-(hh-ll)*.625;plan=s_;kind+='arm';r1='Wait MAIN %s %s'%(W(s_),P(num));t=d.TMl[i0]
        if True:lines={'Plan TP '+P(tp):t,'Plan SL '+P(sl):t,'ARM %s %s'%(W(s_),P(num)):t}
    else:plan=0;r1=scn;kind+='scan'
    q=tx((0,1))
    if q!=r1 and not('pips' in q and 'pips' in r1 and abs(x%1-.5)<1e-4):err.append(('row 1',q,r1))
    if z is None or st==0:eq('last',cell[(0,1)]['tooltip'].split('\n')[-1] if not la or 'unknown' not in cell[(0,1)]['tooltip'] else cell[(0,1)]['tooltip'].split('\n')[-2],'No trade so far' if not la else 'Last trade: %s %s %s  SL %s  TP %s  %s'%('CONT' if la[6] else 'MAIN',W(la[0]),P(la[1]),P(la[2]),P(la[3]),{2:'TP HIT',3:'SL HIT'}[la[4]]))
    if zone:
        st_=REF.nice(2*r.tr[-10:].mean());y=round(cl/st_,9);lv=((np.floor(y)+1) if zone==1 else (np.ceil(y)-1))*st_;m=S['maj'];br=(m[0]==-zone and m[2] and n-1-m[1]<60) or plan==zone;kind+='+breakout' if br else '+next'
        rt=z is not None and z[4]==0 and z[0]==zone;kind+='R' if rt else ''
        eq('row 2',tx((0,2)),'Retest @ '+P(z[1]) if rt else 'Breakout @ '+P(lv) if br else 'Next  %s Major'%W(zone))
    else:eq('row 2',tx((0,2)),'Next  %s zone'%('LONG' if pos<50 else 'SHORT'))
    w=tx((0,3)).replace('Range ','').split('%')[0]
    if abs(float(w)-pos)>.0501:err.append(('range',w,pos))
    f=cell[(0,3)]['tooltip'].split('\n')[2];eq('range hover',f,'Low %s   High %s'%(P(L2),P(H2)))
    got={}
    for q in('rTp','rSl','rEn'):
        o_=g[q]
        if not isna(o_.lb.d['x']):got[o_.lb.d['text']]=o_.ln.d['x1']
    if got!=lines:err.append(('lines',got,lines))
    return err,kind
RUN=[('5m','eu'),('1h','eu'),('15m','eu'),('3m','eu'),('1h','gold'),('4h','gold'),('5m','fxg'),('4h','fxg')]
if __name__=='__main__':
    k,src=RUN[int(sys.argv[1])];lim=float(sys.argv[2]) if len(sys.argv)>2 else 45;CS[k]=D_(k);rnd=np.random.default_rng(int(sys.argv[1])+(int(sys.argv[3]) if len(sys.argv)>3 else 0))
    if src=='eu':
        import pickle;P_=pickle.load(open('eurpics.pkl','rb'));v=[x for x in P_.values() if x[0]==k][-1];D=Data(CS[k],(v[1]).astype(np.int64),*[v[2][:,j] for j in range(4)]);sym='eur'
    else:D=C.gold(CS[k],'2024-01-03',30000);sym='gold' if src=='gold' else 'eur';D=fx(D) if src=='fxg' else D
    N=len(D.Tl);K=min(2200,max(700,N//2));t0=time.time();n=b=0;ct=Counter();kk=Counter()
    r=rr(D);tz,tick,pp=SYM[sym][3:6];ST=REF.states(r,k,tick,pp,tz=tz,cont=cont_of(sym,{},{}));ny=np.asarray((r.t.tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=7)).normalize());EV={q:[] for q in('fill','hit','day','early','start')}
    for e in range(K,N):
        z=ST[e-1]['z']
        if ST[e-1]['todo']:EV['start'].append(e)
        if not z:continue
        d_,en,sl,tp,st,_,co=z;be,wo=(D.Hl[e],D.Ll[e]) if d_==1 else(D.Ll[e],D.Hl[e])
        if co and ny[e]!=ny[e-1]:EV['day'].append(e)
        if st==0 and d_*(wo-en)<=0:EV['fill'].append(e)
        elif st==0 and d_*(be-tp)>=0:EV['early'].append(e)
        elif st==1 and(d_*(wo-sl)<=0 or d_*(be-tp)>=0):EV['hit'].append(e)
    EV={q:v for q,v in EV.items() if v};t0=time.time()
    while time.time()-t0<lim:
        q=list(EV)[int(rnd.integers(len(EV)))] if EV and rnd.random()<.75 else None
        er,kd=one(k,D,int(rnd.choice(EV[q])) if q else int(rnd.integers(K,N)),K,sym,rnd);n+=1;ct[kd]+=1
        if er:
            b+=1;kk.update(x[0] for x in er)
            if b<3:print(er[:3])
    print(k,src,'moments',n,'wrong',b,dict(kk),dict(ct),flush=True)
