# edges of both sessions for the version "a CONT ends at the end of the trading day" (B), next to the version without a day end (A)
from eng4 import *
ny=lambda a,z:((a+300)%1440,(z+300)%1440 or 1440)          # New York minutes -> UTC (winter)
hm=lambda s:int(s[:2])*60+int(s[3:])
fm=lambda m:'%02d:%02d'%(m//60%24,m%60)
def W(a1,z1,a2,z2):return [ny(hm(a1),hm(z1)),ny(hm(a2),hm(z2))]
if __name__=='__main__':
    t=time.time();Q=[((2,2,0,mode,50,0,1,7,both,1,CC,0,0),DE,0) for DE in(0,1) for mode in(0,1) for both in(0,1) for CC in(0,1)]
    base=('02:00','05:00','08:00','12:00');J=[]
    for j,rng in enumerate((range(17*60,24*60+3*60+31,30),range(3*60+15,8*60+1,15),range(5*60,8*60+31,15),range(11*60+30,14*60+1,15))):
        for m in rng:b=list(base);b[j]=fm(m);J.append((j,m,W(*b)))
    A,V=go5([x[2] for x in J],Q,24);print(len(J)*len(Q),'rules',round(time.time()-t),'s')
    for de in(0,1):
        ms=[m for m,q in enumerate(Q) if q[1]==de];print('=== day end',de)
        for j,nm in enumerate(('start 1','end 1','start 2','end 2')):
            print(nm,'(NY), the others =',[b for k,b in enumerate(base) if k!=j]);print('   ',' '.join('%s %.1f'%(fm(m),V[w][ms].max()) for w,(k,m,_) in enumerate(J) if k==j))
