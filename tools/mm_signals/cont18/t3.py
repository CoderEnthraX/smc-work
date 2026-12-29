from t1 import *
ist=lambda a,z:[((a-330)%1440,(z-330)%1440 or 1440)]           # minutes of the day in IST -> UTC windows
hm=lambda s:int(s[:2])*60+int(s[3:])
fm=lambda m:'%02d:%02d'%(m//60%24,m%60)
def W(a1,z1,a2,z2):return ist(hm(a1),hm(z1))+ist(hm(a2),hm(z2))
if __name__=='__main__':
    t=time.time();Q=[(2,2,0,mode,50,0,1,7,both,1,0,0,0) for mode in(0,1) for both in(0,1)]
    base=('08:30','15:30','18:30','22:30');J=[]
    for j,rng in enumerate((range(4*60,13*60+31,15),range(13*60+45,18*60+1,15),range(15*60+30,18*60+31,15),range(22*60+15,24*60,15))):
        for m in rng:b=list(base);b[j]=fm(m);J.append((j,m,W(*b)))
    A,F,O=score([x[2] for x in J],Q,48);V=O[None];print(len(J)*len(Q),'rules',round(time.time()-t),'s')
    for j,nm in enumerate(('start 1','end 1','start 2','end 2')):
        print(nm,'(IST), the other three = ',[b for k,b in enumerate(base) if k!=j])
        print('   ',' '.join('%s %.1f'%(fm(m),V[w].max()) for w,(k,m,_) in enumerate(J) if k==j))
