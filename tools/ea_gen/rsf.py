import sys,subprocess; from eas_suite import *; 
exe=sys.argv[1]; J=[('restart=8000 seed=5','r012'),('restart=8000 seed=6','r024'),('restart=8000 seed=8','r031'),('restart=2500 seed=8','r003'),('restart=2500 seed=9','r045'),('restart=2500 seed=3','r034'),('restart=1000 seed=2','r046'),('sleep=8000 sleepn=60 sleeprs=1 seed=5','r012'),('sleep=8000 sleepn=60 sleeprs=1 seed=6','r020'),('sleep=5000 sleepn=60 sleeprs=1 seed=9','r033')]
if D=='datf': J=[(e,n) for (e,b),n in zip(J,['s00','s10','s09','s24','s01','s08','s07','s12','s18','s36'])]
elif D!='dat': J=[(e,n) for (e,b),n in zip(J,['o00','o10','o33','o32','o23','o19','o01','o11','o33','o23'])]
def one(j):
    e,b=j; r=go(D+'/%s.set'%b,e.split(),exe,'_'+str(J.index(j))); A,B=set(rd('ew/%s.e'%b)),set(rd('ew/%s_%d.e'%(b,J.index(j)))); r=(b,len(A),len(B),len(A&B),r[4]); return e,r,sorted(B-A)[:6],sorted(A-B)[:6]
for e,r,x,m in X(4).map(one,J): print(e,r[:4],r[4].split('|')[-1][:120],'\n   only EA',x,'\n   only strategy',m)
