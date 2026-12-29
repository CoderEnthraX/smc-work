from base import *
k,src,rule,cut,frm=sys.argv[1:6]
r=bars(src,rule,cut);st=ref16.states(r,k,.01,1,tz='Etc/UTC');print(len(r.c),r.t[-1]);log(r,st,frm);x=st[-1];print('NOW',x['z'],x['last'],x['arm'],x['maj'],x['mi'],len(r.c)-1)
