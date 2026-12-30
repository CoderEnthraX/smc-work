# open-candle arrow when the swing turns AND confirms in the same candle (small swings make it happen often)
import sys;import run2
if len(sys.argv)>1:run2.XT[:]=[('f_zz(oN, high >= hiN, low <= loN)','f_zz(oN, false, false)')]
T=open('score.py').read()
T=T.replace("if s.sb==i else None","if s.sb==i and D0[0] not in(0,-s.d) else None").replace("        g=en.g\n","        g=en.g\n        D0[0]=D0[1];D0[1]=g['zN'].d\n").replace('XG=[0]','XG=[0];D0=[0,0]')
assert 'D0[1]' in T
import types;Z=types.ModuleType('Z');exec(T,Z.__dict__)
for j in(1,0):Z.go(*(Z.J[j][:2]+(2600,'gold')),ov=dict(iMin=10,iMaj=20,iBo=0.,iAvg=2))
