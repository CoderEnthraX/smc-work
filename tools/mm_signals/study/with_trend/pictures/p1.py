from a4 import *;from draw import *
S=sigs(t,o,h,l,c)[120];T=big(te,c);im=Image.open(P).convert('RGB');d=ImageDraw.Draw(im)
RS={1732:'stopped, SL 4019 (later in the fall)',1818:'reached 1R, then stopped, SL 4283',1895:'reached 3R, SL 4435',1939:'reached 2R, SL 4397',1964:'reached 3R, SL 4316',1985:'reached 3R, SL 4229',2061:'reached 3R, SL 4190',2096:'stopped, SL 4147',2171:'still open on 22 Dec, SL 3956',2179:'still open on 22 Dec, SL 3901'}
rows=[];n=0
for i,w,s in S:
    if i not in RS:continue
    n+=1;kd='pale' if T[i]==0 else 'bright' if T[i]==s else 'faint'
    x,y=[float(q) for q in proj(H,i,h[i] if s<0 else l[i])]
    if i<1777:x-=33
    if i==1985:y-=0
    mark(d,x,y,s,n,kd);dl=(ts[i]+pd.Timedelta('9h30min')).strftime('%d %b')   # candle close in IST
    rows.append((n,s,kd,'%s  %s %.0f  -  %s'%(dl,'SELL' if s<0 else 'BUY',c[i],RS[i])))
frame(im.crop((180,40,2545,1160)),'Gold 4h - your picture with the NEW trend arrows added','Your old arrows are untouched. New arrows have a number. Places are from the real 4h candles.',rows).save('Picture_1_gold_4h.png')
