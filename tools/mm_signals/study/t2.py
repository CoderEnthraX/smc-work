from sig import *
Ks=(16,32,64);V={'5':(5,),'5,10,20':(5,10,20),'5,10,20,40':(5,10,20,40),'5..60 (8)':(5,7,10,15,20,30,40,60),'10,20,40':(10,20,40),'20,40,60':(20,40,60),'10..60':(10,15,20,30,40,60),'5,10,20,60,120':(5,10,20,60,120),'5,10,20,40,60,90,120':(5,10,20,40,60,90,120),'3,5,8,13,21,34,55':(3,5,8,13,21,34,55)}
def two(t,a): return np.where(t>=a,1,np.where(t<=-a,-1,0))
part=int(sys.argv[1]);J=[]
for R in(0,48,90):
    for k,ds in V.items():
        for nm,f in(('vote',vote),('strength',strength)):
            for th in((.01,.5,.99) if nm=='vote' else (.01,.2,.4)):
                for mo in(0,1):
                    J.append((f'rest>={R} {nm} {k} >= {th}'+(' + 12h' if mo else ''),lambda c,R=R,f=f,ds=ds,th=th,mo=mo:(lambda x:np.where((rest(c,100)>=R)&((np.sign(rpos(c,50))==x) if mo else True),x,0))(two(f(c,*ds),th))))
for n,s in J[part::4]: line(n,900,s,Ks)
