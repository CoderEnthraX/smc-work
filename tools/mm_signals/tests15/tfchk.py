from score7 import *
D=fix()
for TF in(0,1,2):
    bad={}
    for k in KS:
        r=type('R',(),{})();r.__dict__.update(D[k][0]);z,tr=m5.run(r,k,D[k][1],TICK=.01 if k[0]=='B' else .001,T='T3',B=1,AO=1,ARMB=1,TF=TF);b=judge(k,z[:-1] if k in('1W','1M','3M') else z)
        if b:bad[k]=b
    print('TF',TF,13-len(bad),'of 13',bad)
# while an order waited: did price trade beyond the plan target (of the close before)?
for k in KS:
    r=type('R',(),{})();r.__dict__.update(D[k][0]);z,tr=m5.run(r,k,D[k][1],TICK=.01 if k[0]=='B' else .001,T='T3',B=1,AO=1,ARMB=1,TF=0);w0=None;S=[]
    for i in range(1,len(z)):
        a=z[i-1] and z[i-1]['w']
        if a:
            g=a['d'];x=r.h[i] if g==1 else r.l[i]
            if g*(x-a['tp'])>=0 and a['o']!=w0:w0=a['o'];S.append((I(r.t[i]),g,a['en'],round(a['tp'],2),round(float(x),2),'placed '+I(r.t[a['o']])))
    print(k,len(S),'orders where price reached the target first; last:',S[-2:])
