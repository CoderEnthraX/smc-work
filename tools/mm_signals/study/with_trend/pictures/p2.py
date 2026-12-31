from d2 import *;from draw import *
dq=[(hm(ks[b]),round((hi[b]-lo[b:B[j+1] if j+1<len(B) else len(lo)].min())/at[b-1],2)) for j,b in enumerate(B) if D[j]==1];print('dips >1.2 ATR',[q for q in dq if q[1]>1.2])
o=im.copy();d_=ImageDraw.Draw(o);rows=[];n=0;tx={'open SL':'stopped','1R SL':'reached 1R, then stopped','2R':'reached 2R','3R':'reached 3R'}
for k,s,e,sl,res in SG:
    n+=1;j=k-ks[0];p=lo[j] if s==1 else hi[j];x=xk(k,600)
    for _ in range(2):y=fy(x,p);x=xk(k,y)
    kd='bright' if s<0 else 'faint';mark(d_,float(x),float(y),s,n,kd);rows.append((n,s,kd,'%s  %s about %.0f  -  %s, SL %.0f'%(hm(k),'SELL' if s<0 else 'BUY',e,tx.get(res,res),sl)))
frame(o.crop((130,60,2430,1040)),'Gold 1m - your picture with the NEW trend arrows added','Old arrows untouched. Candles were read from your photo, so a new arrow can be 1-2 candles off.',rows).save('Picture_2_gold_1m.png')
