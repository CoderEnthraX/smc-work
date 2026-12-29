# other settings, a yen pair, and "CONT never" on gold / silver even when the broker calls them forex, and never from 1D up
from own18 import *
def scale(d,f,dg):return Data(d.cs,d.Tl,*[[round(v*f,dg) for v in x] for x in(d.Ol,d.Hl,d.Ll,d.Cl)])
C0=lambda **k:{'cont':k}
S=[('iCon off',dict(iCon=False),{}),('no day end, whole day, near, small target',dict(iCoD=False,iCo1='0000-0000',iCoP=3,iCoH=100.,iCoT=20.),C0(dayend=False,hours=((0,0),),gap=3,part=100.,target=20)),
 ('other hours',dict(iCo1='2200-0300',iCo2='0900-1030',iCoP=1,iCoH=30.),C0(hours=((22*60,3*60),(9*60,10*60+30)),gap=1,part=30.)),('hours over the day change',dict(iCo1='1500-1900',iCo2='1500-1900',iCoP=2),C0(hours=((15*60,19*60),),gap=2)),
 ('no expiry, no cancel',dict(iExp=0,iCan=False),dict(expiry=0,cancel=0)),('swings 60 / 200',dict(iMin=60,iMaj=200),dict(A=60,N=200)),('stop 6, target 90%, step 0.0010, expiry 20',dict(iSl=6,iTp=90.,iStep=.001,iExp=20),dict(stop=6,M=90.,step=.001,expiry=20))]
if __name__=='__main__':
    j=int(sys.argv[1])
    if j<len(S):
        nm,ov,rk=S[j];print('##',nm)
        for k,n in(('5m',4000),('15m',3500),('1h',1500)):test(k,eur(k,n),'set',sym='eur',ov=ov,rk=rk)
        if j<4:test('15m',eur('15m',1500),'set live',live=True,sym='eur',ov=ov,rk=rk)
    elif j==7:
        for k,n in(('5m',5000),('1h',1500)):test(k,scale(eur(k,n),146.3,3),'yen',sym='jpy')
    else:
        print('## CONT must be 0')
        CS['15m']=900;CS['1D']=86400;d=C.gold(900,'2025-01-06',5000);test('15m',d,'gold as forex',sym='goldfx',tick=.01);test('15m',scale(d,.012,3),'silver',sym='silver')
