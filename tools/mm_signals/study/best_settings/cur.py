# one setting at a time: avg net R of 1R,2R,3R, first years / second years, trades and wait. others at default or averaged over the middle block
import sys,numpy as np
NS=[20,30,40,60,80,120,180,240,360,540,720,1080];AV=[3,5,8,14,20,28,40];BO=[0,.5,1,1.5,2,3,4,5,6,8]
def f(S):
    q=S.reshape(-1,14).sum(0);return q
def m(q):
    with np.errstate(all='ignore'):return (q[2]/q[0]+q[5]/q[3]+q[8]/q[6])/3
def line(nm,vals,g,Y):
    h=len(Y)//2
    print('  '+nm+' '+' | '.join('%s: %+.3f (%+.2f %+.2f) 2R%2.0f%% n%d w%.0f'%(v,m(f(g(i)[...,Y,:])),m(f(g(i)[...,Y[:h],:])),m(f(g(i)[...,Y[h:],:])),*(lambda q:(100*q[4]/max(q[3],1),q[9],q[11]/max(q[9],1)))(f(g(i)[...,Y,:]))) for i,v in enumerate(vals)))
for s in map(int,sys.argv[1].split(',')):
    G=np.load('e%d.npy'%s)[:,:,0];Y=[y for y in range(23) if G[3,3,2,y,9]>0];print('=====',s//60,'min  (default otherwise)')
    line('N  ',NS,lambda i:G[i,3,2],Y);line('AVG',AV,lambda i:G[5,i,2],Y);line('BO ',BO,lambda i:G[5,3,i],Y)
    print(' averaged over N 40..240, all averages');line('BO ',BO,lambda i:G[2:8,:,i],Y);line('N@BO4',NS,lambda i:G[i,1:6,6],Y);line('AVG@BO4',AV,lambda i:G[2:8,i,6],Y)
