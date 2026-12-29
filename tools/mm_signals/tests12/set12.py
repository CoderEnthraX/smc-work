from c12 import *
d=C.gold(900,'2025-01-06',2200);out=[]
for ov in({'iMin':30,'iMaj':90,'iAvg':9,'iAtr':10,'iBo':.5},{'iCmp':True,'iMin':10,'iKeep':150,'sBad':True,'sCnt':True,'iMaj':40},{'iEnt':'Signal close','iRng':3.0},{'iEnt':'BO price','iZn':False,'iStep':5.0},{'iArT':'Chart arrow','sTbl':False,'sNam':False},{'iMaj':3000,'iMin':1000}):
    for live in(False,True):
        env=make(d,ov,live=live,tick=.01,vis=(d.TMl[-150],d.TMl[-1]));mx={q:0 for q in('line','label','box')};bad=[0]
        def ea(e,i):
            for q in mx:mx[q]=max(mx[q],e.reg.nlive[q])
            m=e.g['mt']
            if not isna(m) and (m.d*(m.tp-m.en)<=0 or m.st not in(0,1)): bad[0]+=1
        al=run(env,each=ea);print(ov,'live' if live else 'hist',mx,'auto-del',sum(1 for q in mx for o in env.reg.objs[q] if o.auto),'signals',env.g['nAll'],'alerts',len(al),'odd trades',bad[0],flush=True)
