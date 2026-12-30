# the file's own Pine on all 18 known picture states of the original (gold, Bitcoin, EURUSD): row 1, lines, last trade
from c20 import *
import pickle
SX=pickle.load(open('states18.pkl','rb'));a=np.load('../eu/btcd.npy');a=a[np.argsort(a[:,0])];BD=MM.Days(a[:,0].astype(np.int64),a[:,2],a[:,1])
def one(k,show=True,ov=None,src=None):
    s=SX[k];kk=s['tf'];n=len(s['t']);c=s['c'] if s['c']>=0 else n+s['c'];sym='btc' if k[0]=='B' else 'eur' if k[0]=='E' else 'gold';q=lambda x:np.asarray(x)[:c+2].tolist()
    t,o,h,l,cl=(q(s[x]) for x in('t','o','h','l','cl'))
    if c==n-1:t.append(t[-1]+CS[kk]);o.append(cl[-1]);h.append(cl[-1]);l.append(cl[-1]);cl.append(cl[-1])
    m=min(len(t),7000);d=Data(CS[kk],np.array(t[-m:]),np.array(o[-m:]),np.array(h[-m:]),np.array(l[-m:]),np.array(cl[-m:]));MM.DAYS=(BD if sym=='btc' else D1) if kk in('1W','1M','3M') else None
    ex=[] if s['J0'] is None else [('ta.highest(high, iMaj)','ta.highest(high, math.min(iMaj, bar_index + 1))'),('ta.lowest(low, iMaj)','ta.lowest(low, math.min(iMaj, bar_index + 1))'),('bar_index < iMaj - 1 ? 0 : f_zz','bar_index < %d ? 0 : f_zz'%s['J0'])]
    env=mkenv(d,ov or {},sym,extra=ex,tick=s['tick'],vis=(d.TMl[-min(150,len(d.TMl))],d.TMl[-1]),now=d.TMl[-1]+1000);run(env);g=env.g;cc=env.reg.objs['table'][0].d['cells'];x=lambda p:cc[p]['text'] if p in cc else None
    L={p:g[p].ln.d['y1'] for p in('rEn','rSl','rTp') if not isna(g[p].lb.d['x'])};w,la=s['want'];r1=x((0,1));bad=[];sd=lambda v:'BUY' if v==1 else 'SELL';tol=max(s['tick']*3,{'gold':.35,'btc':25,'eur':3e-5}[sym]);tol=6 if sym=='gold' and kk in('1W','1M','3M') else tol
    if w[0]=='run':
        if not r1.startswith('MAIN '+sd(w[1])):bad.append(r1)
        for p,v in zip(('rEn','rSl','rTp'),w[2:]):
            if p not in L or abs(L[p]-v)>tol:bad.append((p,v,L.get(p)))
    elif w[0]=='scan':
        if not r1.startswith('Scanning') or L:bad.append((r1,L))
    else:
        P=('%.5f' if sym=='eur' else '%.3f' if sym=='gold' else '%.2f')%w[2]
        if r1!='Wait MAIN %s %s'%(sd(w[1]),P):bad.append((r1,P))
        if len(w)>3 and w[0]!='any':
            for p,v in zip(('rEn','rSl','rTp'),w[2:]):
                if v and (p not in L or abs(L[p]-v)>tol):bad.append((p,v,L.get(p)))
    tip=cc[(0,1)]['tooltip'].split('\n')
    if la and w[0]!='run':
        z=[t_ for t_ in tip if t_.startswith('Last trade')]
        v=z[0].split() if z else None
        if not v or v[2]!='MAIN' or v[3]!=sd(la[0]) or abs(float(v[4])-la[1])>tol or abs(float(v[6])-la[2])>tol or abs(float(v[8])-la[3])>tol or v[9]!={2:'TP',3:'SL'}[la[4]]:bad.append(('last trade',la,z))
    if show:print(k.ljust(5),'OK' if not bad else 'DIFFERENT %s'%bad,'|',r1,'|',x((0,2)),'|',x((0,3)),'| Major',x((1,4)),x((2,4)),'| Minor',x((1,5)),x((2,5)),'|',{p[1:]:round(v,5) for p,v in L.items()},'|',tip[-1] if 'Last' in tip[-1] or 'No trade' in tip[-1] else '')
    return bad
if __name__=='__main__':
    n=0
    for k in SX:n+=not one(k)
    print('states the same',n,'of',len(SX))
