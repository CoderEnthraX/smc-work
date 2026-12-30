# the file's own Pine on the user's EURUSD charts at the second of each picture (open candle included), next to what the ORIGINAL showed
from c20 import *
import pickle
PX=pickle.load(open('eurpics.pkl','rb'))
#  picture: row 1 (pips not fixed), row 2, range %, ATR %, Major row, Minor row, lines entry / SL / TP
W={'1m 15:45':('CONT BUY','Next  LONG zone',31.8,None,('SELL',63),None,(1.06621,1.06589,1.07121)),'1m 18:25':('CONT BUY','Next  BUY Major',11.2,.02,('SELL',65),('BUY',2),(1.06621,1.06589,1.07121)),
 '1m 18:34':('CONT BUY','Next  BUY Major',8.5,.01,('SELL',74),None,(1.06621,1.06589,1.07121)),'1m 18:43':('CONT BUY','Next  BUY Major',1.7,.01,('SELL',83),None,(1.06621,1.06589,1.07121)),
 '4h 15:45':('MAIN BUY','Next  BUY Major',2.3,.16,('SELL',543),('SELL',221),(1.07,1.06598,1.08883)),
 '15m 15:45':('Wait MAIN BUY 1.06800','Next  LONG zone',17.1,.06,('BUY',8),None,(1.068,1.06586,1.06966)),'5m 18:38':('CONT BUY','Next  BUY Major',7.8,.04,('BUY',59),('SELL',14),(1.06634,1.06589,1.07134)),
 '15m 19:55':('MAIN BUY',None,None,None,None,None,(1.068,1.06586,None)),'3m 22:11':('CONT SELL','Next  BUY Major',12.5,.04,('SELL',96),None,(1.06765,1.06815,1.06265)),
 '15m 22:13':('Scanning BUY zone','Next  BUY Major',2.0,.09,('SELL',1218),('SELL',183),None),'1h 22:19':('Scanning','Next  LONG zone',14.8,.15,('SELL',912),('SELL',301),None),
 '5m 22:24':('CONT BUY','Next  BUY Major',6.6,.05,('SELL',590),('SELL',59),(1.06436,1.06383,1.06936)),'5m 22:29':('Scanning BUY zone','Next  BUY Major',4.5,None,('SELL',591),('SELL',60),None),
 '5m 22:30':('Scanning BUY zone','Next  BUY Major',1.6,.04,('SELL',592),('SELL',61),None),'3m 22:37':('CONT SELL','Next  BUY Major',2.3,.02,('SELL',105),None,(1.06765,1.06815,1.06265)),
 '5m 23:50':('Wait MAIN BUY 1.06350',None,None,None,None,None,(1.0635,1.06281,1.06667))}
HOV={'15m 22:13':('1.06381','1.07176','Inside long zone'),'1h 22:19':('1.06381','1.07790','Long zone 2.3% away')}
def one(nm,show=True,ov=None,n=5200):
    k,t,v,now=PX[nm];t=t[-n:];v=v[-n:];d=Data(CS[k],t,v[:,0],v[:,1],v[:,2],v[:,3]);env=mkenv(d,ov or {},'eur',extra=[('ta.highest(high, iMaj)','ta.highest(high, math.min(iMaj, bar_index + 1))'),('ta.lowest(low, iMaj)','ta.lowest(low, math.min(iMaj, bar_index + 1))'),('bar_index < iMaj - 1 ? 0 : f_zz','bar_index < 119 ? 0 : f_zz')] if k=='4h' else [],tick=.00001,vis=(d.TMl[-150],d.TMl[-1]),now=int(now*1000));run(env);g=env.g
    c={q:v for q,v in env.reg.objs['table'][0].d['cells'].items()};x=lambda q:c[q]['text'] if q in c else None;L={}
    for q in('rEn','rSl','rTp'):
        o=g[q]
        if not isna(o.lb.d['x']):L[q]=(o.ln.d['y1'],o.lb.d['text'],o.ln.d['x1'])
    r3=x((0,3)).replace('Range ','').replace('ATR ','').replace('%','').split();w=W[nm];bad=[]
    r1=x((0,1));r2=x((0,2));mj=(x((1,4)),x((2,4)));mi=(x((1,5)),x((2,5))) if (1,5) in c else None
    if not(r1==w[0] or 'pips' in r1 and r1.startswith(w[0]+'  ')):bad.append(('row 1',w[0],r1))
    if w[1] and w[1]!=r2:bad.append(('row 2',w[1],r2))
    if w[2] is not None and abs(float(r3[0])-w[2])>.6:bad.append(('range',w[2],r3[0]))
    if w[3] is not None and abs(float(r3[1])-w[3])>.0101:bad.append(('ATR',w[3],r3[1]))
    if w[6] is None and L:bad.append(('lines','none',L))
    if w[6]:
        for q,z in zip(('rEn','rSl','rTp'),w[6]):
            if z is not None and (q not in L or abs(L[q][0]-z)>3.1e-5):bad.append((q,z,L.get(q)))
    if nm in HOV:
        h=c[(0,3)]['tooltip']
        for q in HOV[nm]:
            if q not in h:bad.append(('range hover',q,h))
    if show:
        print(nm.ljust(10),'| OK ' if not bad else '| DIFFERENT %s'%bad,'|',r1,'|',r2,'|',x((0,3)),'| Major',mj,'(original %s)'%(w[4],),'| Minor',mi,'(original %s)'%(w[5],));print(' '*11,'lines',{a:b[1]+' from '+pd.Timestamp(b[2],unit='ms',tz='UTC').tz_convert('Asia/Kolkata').strftime('%H:%M') for a,b in L.items()},'| hover:',c[(0,1)]['tooltip'].replace('\n',' / '))
    return bad
if __name__=='__main__':
    n=0
    for nm in PX:n+=not one(nm)
    print('pictures the same',n,'of',len(PX))
