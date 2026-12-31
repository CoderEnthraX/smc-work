from s1 import *;from draw import *
t,o,h,l,c,te=fold(*G,900);ts=pd.to_datetime(t,unit='s');T=big(te,c);S=sigs(t,o,h,l,c)[120];a=np.searchsorted(ts,pd.Timestamp('2026-11-11 22:00'));b=np.searchsorted(ts,pd.Timestamp('2026-11-20 22:00'));W,HH=2365,1120
im=Image.new('RGB',(W,HH),(12,14,20));d=ImageDraw.Draw(im);mn,mx=l[a:b].min()-45,h[a:b].max()+45;X=lambda i:20+(i-a)*(W-190)/(b-a);Yy=lambda p:HH-50-(p-mn)/(mx-mn)*(HH-70)
for p in range(int(mn//50+1)*50,int(mx),50):d.line([(0,Yy(p)),(W-140,Yy(p))],fill=(32,36,46));d.text((W-130,Yy(p)),'%d'%p,font=ft(24),fill=(190,196,208),anchor='lm')
for i in range(a+1,b):
    z=ts[i]+pd.Timedelta('5h30min')
    if z.day!=(ts[i-1]+pd.Timedelta('5h30min')).day:d.line([(X(i),0),(X(i),HH-45)],fill=(32,36,46));z.day!=14 and d.text((X(i)+6,HH-24),z.strftime('%d %b'),font=ft(24),fill=(190,196,208),anchor='lm')
for i in range(a,b):
    q=(38,198,218) if c[i]>=o[i] else (239,83,80);d.line([(X(i),Yy(h[i])),(X(i),Yy(l[i]))],fill=q);y1,y2=sorted((Yy(o[i]),Yy(c[i])));d.rectangle([X(i)-1,y1,X(i)+1,max(y2,y1+1)],fill=q)
for i,_,s in old(o,h,l,c)[0]:
    if a<=i<b and abs(s)==1:
        y=Yy(l[i])+14 if s==1 else Yy(h[i])-14;x=X(i);v=1 if s==1 else -1
        d.polygon([(x,y),(x-17,y+v*20),(x-7,y+v*20),(x-7,y+v*44),(x+7,y+v*44),(x+7,y+v*20),(x+17,y+v*20)],fill=(186,190,204));d.text((x,y+v*60),'old '+('BUY' if s==1 else 'SELL'),font=ft(22),fill=(186,190,204),anchor='mm')
rows=[];n=0
for i,w,s in S:
    if not a<=i<b:continue
    n+=1;kd='pale' if T[i]==0 else 'bright' if T[i]==s else 'faint';sl=(l if s==1 else h)[w];r=abs(c[i]-sl);best=0;end=''
    for m in range(i+1,len(c)):
        if (l[m]<=sl if s==1 else h[m]>=sl):end='stopped';break
        best=max(best,((h[m]-c[i]) if s==1 else c[i]-l[m])/r)
    k=min(3,int(best));z=(ts[i]+pd.Timedelta('5h45min')).strftime('%d %b %H:%M');mark(d,X(i),Yy(h[i] if s<0 else l[i]),s,n,kd)
    rows.append((n,s,kd,'%s  %s %.0f  -  %s, SL %.0f'%(z,'SELL' if s<0 else 'BUY',c[i],('reached %dR'%k if k else '')+((', then stopped' if k and k<3 else '' if k else 'stopped') if end else '' if k else 'still open'),sl)))
    print(rows[-1])
frame(im,'Gold 15m - the same fall, 12 to 20 November 2026','Drawn from real candles. Grey = the old arrows (kept). Numbers = the new trend arrows.',rows).save('Picture_3_gold_15m.png')
