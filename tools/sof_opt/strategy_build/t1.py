import sys,time
sys.path.insert(0,'/tmp/claude-0/s/626716654269/scratchpad/sof')
import sofrun as S, ofrun as O
n0=O.find_index(60,'2025-03-03'); env,d=S.make(60,n0,5000)
t=time.time(); nb=ns=0
for i in range(5000):
    env.step(i,5000); g=env.g; nb+=bool(g['sigB']); ns+=bool(g['sigS'])
print(nb,ns,time.time()-t, d.__dict__.keys() if hasattr(d,'__dict__') else '')
