from ar import *
import ar2
RR={k:type('R',(),v[0])() for k,v in pd.read_pickle('../fit/rr2.pkl').items()}
def cmp(nm,r):
    q={}
    for rule,b in(('old',0),('turn',0),('met',1)):
        o=arrows(r,rule=rule,back=b);q[rule]=[{(e,s):(i,l) for s,i,e,d,l in L} for L in o]
    a,b,c=[q[x][0] for x in('old','turn','met')];live=lambda m:{k:v[0] for k,v in m.items() if v[1]=='live'}
    print(nm.ljust(9),'candles',len(r.c),'| all minor arrows old',len(a),'turn',len(b),'| same candle',sum(b.get(k,(0,))[0]==v[0] for k,v in a.items()),'later',sum(k in b and b[k][0]>v[0] for k,v in a.items()),'never',sum(k not in b for k in a),'new',sum(k not in a for k in b),'|| shown at the end old',len(live(a)),'turn',len(live(b)),'same',sum(live(b).get(k)==v for k,v in live(a).items()),'| turn vs met1 different',sum(b.get(k)!=c.get(k) for k in set(b)|set(c)))
for k in('15m','1h','4h','1D'):cmp('gold '+k,RR[k])
for n in(1,3,5,15,30,60,120,180,240):cmp('eur %dm'%n,ar2.get(n))
# gold: places inside the picture windows where turn and met1 differ
