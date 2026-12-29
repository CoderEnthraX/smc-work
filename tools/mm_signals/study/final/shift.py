"""luck test: the whole group of star (dot) signals moved by a random number of days inside its period (groups, sides and times of day kept); how often is the average result as good as the real one? usage shift.py PERIOD -> m17/shift_*.npz ; shift.py sum"""
import sys,numpy as np
if sys.argv[1]!='sum':
    sys.argv=[sys.argv[0],sys.argv[1],'shift']
    from acm import *
    from fin import *
    d_,dot,star,t_=rule();T=tr_(d_,dot,t_);s=star[T['i']];n=len(d_);k4=np.zeros(n,bool);k4[::4]=True;I=np.flatnonzero(ok&k4);RR={}
    for sd in(1,-1):
        U=walk_(nm,np.where(ok&k4,sd,0).astype(np.int8));v=np.full((n,3),np.nan);v[U['i']]=U['r']-U['c'][:,None];RR[sd]=v
    lo,hi=I[0],I[-1]+1;L=hi-lo;rng=np.random.default_rng(5);res={}
    for tag,g in(('STAR',s),('DOT',~s)):
        i=T['i'][g];d=T['d'][g];real=np.nanmean((T['r']-T['c'][:,None])[g],0);cnt=(~np.isnan(T['r'][g])).sum(0);o=np.zeros((5000,3));m=np.zeros((5000,3))
        sh=rng.integers(L//50,L-L//50,5000)
        for j,k in enumerate(sh):
            z=lo+((i-lo+k)%L);z=(z//4)*4;z=np.clip(z,lo,hi-1);x=np.where((d>0)[:,None],RR[1][z],RR[-1][z]);o[j]=np.nansum(x,0);m[j]=(~np.isnan(x)).sum(0)
        res[tag+'_real']=real;res[tag+'_n']=cnt;res[tag+'_sum']=o;res[tag+'_cnt']=m;a=o/np.maximum(m,1)
        print('%-12s %-4s n %4d'%(lb,tag,g.sum()),' '.join('| %dR real %+.2fR, random timing %+.2fR (95%% below %+.2f), as good by luck %.2f%%'%(q+1,real[q],a[:,q].mean(),np.quantile(a[:,q],.95),100*(a[:,q]>=real[q]).mean()) for q in range(3)),flush=True)
    np.savez('m17/shift_'+lb.replace(' ','_')+'.npz',**res)
else:
    for P in(('exam_2005-11','XK_2012-25'),('exam_2005-11','XK_2012-25','NEW_2022-26')):
        for tag in('STAR','DOT'):
            Z=[np.load(f'm17/shift_{p}.npz') for p in P];n=sum(z[tag+'_n'] for z in Z);real=sum(z[tag+'_real']*z[tag+'_n'] for z in Z)/n;a=sum(z[tag+'_sum'] for z in Z)/np.maximum(sum(z[tag+'_cnt'] for z in Z),1)
            print('+'.join(P),tag,n,' '.join('| %dR real %+.2fR random %+.2fR as good by luck %.2f%%'%(q+1,real[q],a[:,q].mean(),100*(a[:,q]>=real[q]).mean()) for q in range(3)))
