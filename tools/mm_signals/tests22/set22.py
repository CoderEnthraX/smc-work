from own22 import *
def scale(d,f,dg):return Data(d.cs,d.Tl,*[[round(v*f,dg) for v in x] for x in(d.Ol,d.Hl,d.Ll,d.Cl)])
S=[('CONT ON',dict(iCon=True),{}),('CONT ON other values',dict(iCon=True,iCoP=3,iCoH=50.,iCoT=20.,iCoN=5.,iCoX=0.),dict(cont=dict(gap=3,part=50.,target=20,near=5.,most=0))),('same entry OFF',dict(iKeT=False),dict(keep=0)),('zone OFF',dict(iZon=False),dict(zone=0)),
 ('both OFF, CONT ON',dict(iKeT=False,iZon=False,iCon=True),dict(keep=0,zone=0)),('no expiry, no cancel',dict(iExp=0,iCan=False),dict(expiry=0,cancel=0)),('swings 60 / 200',dict(iMin=60,iMaj=200),dict(A=60,N=200)),('stop 6, target 90, step 0.0010, expiry 20',dict(iSl=6,iTp=90.,iStep=.001,iExp=20),dict(stop=6,M=90.,step=.001,expiry=20))]
if __name__=='__main__':
    j=int(sys.argv[1])
    if j<len(S):
        nm,ov,rk=S[j];print('##',nm)
        for k,n in(('5m',4000),('15m',3500),('1h',1500)):test(k,eur(k,n),'set',sym='eur',ov=ov,rk=rk)
        test('5m',eur('5m',1500),'set live',live=True,sym='eur',ov=ov,rk=rk)
    elif j==8:
        for k,n in(('5m',5000),('1h',1500)):test(k,scale(eur(k,n),146.3,3),'yen',sym='jpy')
    else:
        CS['15m']=900;d=C.gold(900,'2025-01-06',5000);ON=dict(iCon=True);test('15m',d,'gold as forex, CONT ON',sym='goldfx',tick=.01,ov=ON);test('15m',scale(d,.012,3),'silver, CONT ON',sym='silver',ov=ON)
        a=np.load('../v19/1m.npy');test('1m',Data(60,a[-7000:,0].astype(np.int64),*[a[-7000:,q] for q in(1,2,3,4)]),'BTC to 30 Dec 12:30',sym='btc')
