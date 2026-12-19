import fast as F, replay as RP, numpy as np, random
r=F.load(900,'base'); B=F.Book(r); print('bars',B.n,'records',len(B.ci))
random.seed(3); bad=0
for q in range(25):
    P=dict(RP.DEF)
    P.update(uI=random.random()<.5,uN=random.random()<.5,scMin=random.randint(6,20),ofMin=random.randint(0,8),aOnly=random.random()<.3,
             hpEarly=random.random()<.3,scWin=random.randint(1,6),nrOn=random.random()<.7,pbOn=random.random()<.7,sgOnly=random.random()<.2)
    P['P']=[random.randint(0,4) for _ in range(6)]; P['PO']=[random.random()<.85 for _ in range(6)]
    a=B.sig(P); b=RP.signals(r,B.pp,P)
    bad+= a!=b
print('mismatch',bad,'of 25', len(a))
