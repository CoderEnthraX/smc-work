from c17 import *
S=[({'iMin':200,'iMaj':60,'sBad':True},{'A':200,'N':60}),({'iMin':30,'iMaj':90},{'A':30,'N':90}),({'iMin':90,'iMaj':90},{'A':90,'N':90}),({'iMin':30,'iMaj':90,'iAvg':9,'iAtr':10,'iBo':.5},None),({'iCmp':True,'iMin':10,'iKeep':150,'sBad':True,'sCnt':True,'iMaj':40},None),({'iEnt':'Signal close','iRng':3.0},None),({'iEnt':'BO price','iCan':True,'iStep':5.0},None),({'iArT':'Chart arrow','sTbl':False,'sNam':False},{}),({'iMaj':3000,'iMin':600},None),({'iCan':True},{'cancel':1}),({'iStep':7.0,'iTp':40.0,'iSl':12},{'step':7.0,'M':40.0,'stop':12}),({'iPip':.1,'iRng':2.5},None)]
if __name__=='__main__':
    p,q=(int(x) for x in sys.argv[1:3]);d=C.gold(900,'2025-01-06',2000)
    for j in range(p,len(S),q):
        ov,rk=S[j]
        for live in(False,True):
            if rk is not None:test('15m',d,'settings '+('live' if live else 'hist'),live=live,tick=.01,ov=ov,rk=rk);continue
            env=mkenv(d,ov,'gold',live=live,tick=.01,vis=(d.TMl[-150],d.TMl[-1]));mx={z:0 for z in('line','label','box')};bad=[0,0]
            def ea(e,i):
                for z in mx:mx[z]=max(mx[z],e.reg.nlive[z])
                m=e.g['mt']
                if not isna(m) and m.st not in(0,1):bad[0]+=1
                if ov.get('iEnt','Round number')!='Round number' and not isna(m) and m.st==0:bad[1]+=1
            al=run(env,each=ea);print(ov,'live' if live else 'hist',mx,'auto-del',sum(1 for z in mx for o in env.reg.objs[z] if o.auto),'signals',env.g['nAll'],'alerts',len(al),'odd trades',bad,flush=True)
