from var import *
score('v1.8',{},True)
score('no same-side end',dict(same=lambda *a:False),True)
score('same-side only if other number',dict(same=num),True)
pos=lambda p,H,L,d:(p-L)/(H-L) if d==1 else (H-p)/(H-L)
for z in(.10,.12,.125,.13,.14,.15,.2):
    score('star in zone at order %.3f'%z,dict(new=lambda s,c,H,L,r,i,la,LT:pos(s['sp'],H[i],L[i],s['d'])<=z),True)
for z in(.125,.15,.2):
    score('star in zone at star %.3f'%z,dict(new=lambda s,c,H,L,r,i,la,LT:pos(s['sp'],H[s['star']],L[s['star']],s['d'])<=z),True)
for z in(.5,.4,.3,.25):
    score('close leaves zone > %.2f'%z,dict(wait=lambda x,c,H,L,r,i:pos(c,H,L,x['d'])>z),True)
def atr(r,i):return r.tr[i-13:i+1].mean()
for q in(3,5,8,10):score('price away > %d ATR'%q,dict(wait=lambda x,c,H,L,r,i:x['d']*(c-x['en'])>q*atr(r,i)),True)
for q in(5,8,11):score('price away > %d R'%q,dict(wait=lambda x,c,H,L,r,i:x['d']*(c-x['en'])>q*abs(x['en']-x['sl'])),True)
for q in(.5,.8,1,1.5):score('stop < %.1f ATR'%q,dict(new=lambda s,c,H,L,r,i,la,LT:abs(s['num']-s['sp'])>=q*atr(r,i)),True)
for q in(10,20,30,60,120):score('pause %d after a trade'%q,dict(new=lambda s,c,H,L,r,i,la,LT:la is None or i-la['xb']>=q),True)
score('not after a won trade',dict(new=lambda s,c,H,L,r,i,la,LT:la is None or la['res']!=2),True)
score('opposite to last trade blocked',dict(new=lambda s,c,H,L,r,i,la,LT:la is None or la['d']==s['d']),True)
