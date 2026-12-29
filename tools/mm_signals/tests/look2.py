# compare mode next to the normal look: labels drawn from the script's own output, at 2 zooms, newest candle visible or not
from mmrun import *
from PIL import Image,ImageDraw,ImageFont
import draw
A,dd=user_candles();K=len(dd.Tl);W0=1455;H=640
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',max(8,int(s*1.33)))
s=open('draw.py').read()
s=s.replace("        else:\n            ft = f(o.d['size'])","""        elif st in('up','down'):
            t=o.d['text'];sz=o.d['size'];c=rgba(o.d['textcolor'],1);u=1 if st=='up' else -1
            if t.startswith(chr(10)) or t.endswith(chr(10)): dr.text((x,y+u*(12+3*sz*1.33*1.2+8)),t.strip(),font=f(sz),fill=c,anchor='mm')
            elif t in '\u25b2\u25bc': dr.text((x,y+u*(12+sz*.8)),t,font=f(sz),fill=c,anchor='mm')
            else:
                y0=y+u*16;k=sz*1.33/43;a=9.6*k;b=13*k;q=31*k
                dr.polygon([(x,y0),(x-a,y0+u*b),(x-2*k,y0+u*b),(x-2*k,y0+u*q),(x+2*k,y0+u*q),(x+2*k,y0+u*b),(x+a,y0+u*b)],fill=c)
        elif st=='right' and o.d['text'] in 'mM': dr.text((x-8,y),o.d['text'],font=f(o.d['size']),fill=rgba(o.d['textcolor']),anchor='rm')
        else:
            ft = f(o.d['size'])""",1)
s=s.replace("(x1, y1), (x2, y2)], fill=c, width=w","(x1, y1), (x2, y2)], fill=c, width=w")
# transparent: a second run painted over the first (black -> see-through)
s=s.replace("(0, 0, 0, 255)); lay","(0, 0, 0, 0 if OVER else 255)); lay").replace("    for i in range(first, last + 1):","    for i in range(first, last + 1 if not OVER else first):").replace("im.convert('RGB').save(fn)","im.save(fn)").replace("; y = 4\n","; y = 4\n    TX = W-220 if OVER else 4\n").replace("        x = 4\n","        x = TX\n").replace("q = env.reg.objs['table'][1]","if (0,0) not in env.reg.objs['table'][1].d['cells']: return im.save(fn)\n    q = env.reg.objs['table'][1]")
g={'__name__':'x','OVER':0};exec(compile(s,'d','exec'),g);out=[]
for n,end in ((420,K-1),(120,K-10)):
    a=end-n+1;vis=(dd.TMl[a],dd.TMl[end]);m=max(10,int(n*.12)) if end==K-1 else 0;ims=[]
    for cm in (0,1):
        e=make(dd,{'iCmp':bool(cm)},vis=vis);run(e);g['OVER']=cm
        g['render'](e,dd,a,end,'q.png',W=W0,H=H,bw=W0/(n+m),rng=None if 0 else (lambda hi,lo:(hi+(hi-lo)*.33,lo-(hi-lo)*.33))(max(dd.Hl[a:end+1]),min(dd.Ll[a:end+1])));ims.append(Image.open('q.png').convert('RGBA').copy())
    ims[0].alpha_composite(ims[1]);out.append(ims[0].convert('RGB'))
W=Image.new('RGB',(W0,H*2));[W.paste(i,(0,H*k)) for k,i in enumerate(out)];W.save('look2.png')
