from comb9 import *
D=[load(s) for s in SEC];MO=[len(np.unique(f.t//2629800)) for f,_ in D]
BEST={60:(49,150,1.2),180:(17,37,1.2),300:(10,20,1.4),900:(5,20,1.2),1800:(3,69,1.5),3600:(1,134,1.2),7200:(5,20,1.4),10800:(3,56,1.2),14400:(1,150,1.8)}
def row(g,mo):
    if not len(g):return 'none'
    return '%6d %6.1f/mo  '%(len(g),len(g)/mo)+' '.join('%5.1f%%'%(100*g['w%d'%j].mean()) for j in(1,2,3,4))+'  R '+' '.join('%+.2f'%g['r%d'%j].mean() for j in range(4))
def tab(t,fn):
    print('\n##',t);X=[]
    for (f,cv),mo,s,nm in zip(D,MO,SEC,NM):
        g=fn(f,cv,s);X.append([100*g['w%d'%j].mean() for j in(1,2,3,4)]+[g['r%d'%j].mean() for j in range(4)]);print('%-4s'%nm,row(g,mo))
    print('avg of 9:',np.round(np.mean(X,0),3));print('avg 15m+:',np.round(np.mean(X[3:],0),3))
ty=lambda f,n:dict(types(f))[n]
tab('Minor BO1 all',lambda f,cv,s:ty(f,'Minor BO1'))
tab('Minor BO1 surge own best',lambda f,cv,s:(g:=ty(f,'Minor BO1'))[mark(g,cv,*BEST[s])])
C=[pickle.load(open(P+'c%d.pk'%i,'rb')) for i in range(6)]
for c in C:
    tab(c['nm']+' surge common '+str(c['p']),lambda f,cv,s:(g:=ty(f,c['nm']))[mark(g,cv,*c['p'])])
    h=np.array(c['hid']).sum(0);print('HIDDEN avg4 R surge / rest per tf',np.round(h[:,1]/h[:,0],2),np.round(h[:,3]/h[:,2],2),'picks',c['pk'],'map+ %.2f'%c['pos'])
for n in('Minor BO1 +trend','Minor BO2','Minor BO2 +trend','Minor BO3','Minor BO3 +trend'):tab(n+' (no surge)',lambda f,cv,s:ty(f,n))
tab('v3.0 Best + trend',lambda f,cv,s:ty(f,'Minor BO%d +trend'%(3 if s<=1800 else 2)))
