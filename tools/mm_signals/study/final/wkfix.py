"""the week slip: same rule with the week from Monday 17:00 (as tested) and from Sunday 17:00 (as described)"""
import sys,os
os.environ['EXAM']='1';os.environ['EXAM2']='1'
from acm import *
u=lambda s:int(np.datetime64(s,'s').astype('int64'))
P=(('exam 2005-11','XK:2004-06:2011-04','2005-06-15','2011-05-01'),('XK 2012-25','XK:2011-05:2025-09','2012-06-15','2026-01-01'),('OLD 2012-18','OLD','2012-06-15','2018-06-16'),('NEW 2022-26','NEW','2022-01-15','2026-10-03'))
S={}
for lb,nm,a,b in P:
    for th in(.37,.42):
        T=walk_(nm,sig_(nm,'raw.5',RN,th,1.,1));g=(T['t']>=u(a))&(T['t']<u(b));print('%-12s %.2f'%(lb,th),txt(T,g),flush=True);np.save(f"m17/wk{os.environ.get('WK0','3')}_{nm.replace(':','_')}_{th}.npy",np.c_[T['i'],T['d']])
