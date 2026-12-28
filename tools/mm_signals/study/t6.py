from t5 import *
A1=mk5(.9,(500,));A2=mk5(.6,(500,))
if __name__=='__main__':
    p=int(sys.argv[1]);J=[]
    for nm,f in(('A rest.9',A1),('B rest.6',A2)):
        for st in(('low',20,0.),('low',50,0.),('low',50,1.),('low',100,0.),('low',100,1.),('low',150,0.),('low',200,0.),('atr',2.),('atr',3.),('atr',4.),('atr',5.),('atr',6.),('atr',8.),('atr',10.),('atr',12.)): J.append((nm,st,f))
    for nm,st,f in J[p::4]:
        O=run(900,f,st,32);rk=np.concatenate([T['risk']/T['at'] for T in O.values()]);sh(f'{nm} stop {st} = {np.median(rk):.1f} ATR',O,(.5,1.,1.5,2.,3.,5.))
