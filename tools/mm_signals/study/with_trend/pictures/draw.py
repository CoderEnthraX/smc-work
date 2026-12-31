from PIL import Image,ImageDraw,ImageFont
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';ft=lambda s:ImageFont.truetype(FB,s)
OR=(255,152,0);LI=(166,255,0);BG=(16,18,24)
def mix(c,f):return tuple(int(a*f+q*(1-f)) for a,q in zip(c,(20,22,28)))
def mark(d,x,y,side,n,kind,s=1.):
    """tip at candle; side -1 above, 1 below. kind bright / pale / faint"""
    c=OR if side<0 else LI;v=side;w=int(17*s);hh=int(26*s);g=int(10*s);st=int(34*s)
    y0=y+v*g;tri=[(x,y0),(x-w,y0+v*hh),(x+w,y0+v*hh)]
    if kind=='bright':d.polygon(tri,fill=c,outline=(0,0,0))
    elif kind=='pale':d.polygon(tri,fill=mix(c,.42),outline=c)
    else:d.line(tri+[tri[0]],fill=c,width=2)
    cy=y0+v*(hh+int(19*s));r=int(17*s)
    d.ellipse([x-r,cy-r,x+r,cy+r],fill=(0,0,0) if kind!='bright' else c,outline=c,width=2)
    f=ft(int(21*s));d.text((x,cy),str(n),font=f,fill=(0,0,0) if kind=='bright' else c,anchor='mm')
def frame(im,title,sub,rows,cols=2):
    W,H=im.size;rh=46;nr=-(-len(rows)//cols);top=128;bot=nr*rh+96
    o=Image.new('RGB',(W,H+top+bot),BG);o.paste(im,(0,top));d=ImageDraw.Draw(o)
    d.text((28,18),title,font=ft(46),fill=(255,255,255));d.text((28,80),sub,font=ft(28),fill=(190,196,208))
    for i,(n,side,kind,t) in enumerate(rows):
        x=28+(i//nr)*(W//cols);y=H+top+18+(i%nr)*rh;c=OR if side<0 else LI
        d.ellipse([x,y,x+36,y+36],fill=c if kind=='bright' else (0,0,0),outline=c,width=2);d.text((x+18,y+18),str(n),font=ft(21),fill=(0,0,0) if kind=='bright' else c,anchor='mm')
        d.text((x+50,y+18),t,font=ft(25),fill=(235,238,244),anchor='lm')
    y=H+top+bot-44;x=28
    for side,kind,t in((-1,'bright','filled = big trend agrees'),(-1,'pale','half = big trend neutral'),(-1,'faint','hollow = against the big trend')):
        c=OR;tr=[(x+14,y+26),(x,y),(x+28,y)]
        if kind=='faint':d.line(tr+[tr[0]],fill=c,width=2)
        else:d.polygon(tr,fill=c if kind=='bright' else mix(c,.42),outline=c)
        d.text((x+40,y+14),t,font=ft(24),fill=(200,206,216),anchor='lm');x+=60+int(d.textlength(t,font=ft(24)))+30
    d.text((x,y+14),'orange = new SELL, lime = new BUY',font=ft(24),fill=(200,206,216),anchor='lm')
    return o
