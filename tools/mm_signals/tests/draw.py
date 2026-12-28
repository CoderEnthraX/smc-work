import sys
from mmrun import *
from PIL import Image, ImageDraw, ImageFont
def rgba(c, a=1.0):
    if c is None: return None
    h, tr = c if isinstance(c, tuple) else (c, 0)
    h = {'white': '#FFFFFF', 'blue': '#2962FF'}.get(h, h)
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(255 * (1 - tr / 100)))
def render(env, d, first, last, fn, W=1455, H=748, bw=None, right=220, rng=None):
    n = last - first + 1; bw = bw or (W - right) / n
    lo = min(d.Ll[first:last + 1]); hi = max(d.Hl[first:last + 1]); pad = (hi - lo) * 0.10
    top, bot = rng or (hi + pad, lo - pad)
    X = lambda b: (b - first + 0.5) * bw
    Y = lambda p: (top - p) / (top - bot) * H
    idx = {t: i for i, t in enumerate(d.TMl)}
    def bx(o, v): return X(v) if v < 1e9 else X(idx[v])
    im = Image.new('RGBA', (W, H), (0, 0, 0, 255)); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    f = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', max(8, int(s * 1.33)))
    for i in range(first, last + 1):
        c = (230, 230, 235) if d.Cl[i] >= d.Ol[i] else (110, 112, 120); w = max(1, int(bw * 0.8))
        dr.line([(X(i), Y(d.Hl[i])), (X(i), Y(d.Ll[i]))], fill=c); dr.rectangle([X(i) - w / 2, Y(max(d.Ol[i], d.Cl[i])), X(i) + w / 2, Y(min(d.Ol[i], d.Cl[i]))], fill=c)
    ds = ImageDraw.Draw(lay)
    for o in env.reg.objs['box']:
        if o.dead or isna(o.d['left']): continue
        ds.rectangle([X(o.d['left']), Y(o.d['top']), X(o.d['right']), Y(o.d['bottom'])], fill=rgba(o.d['bgcolor']), outline=rgba(o.d['border_color']))
    im.alpha_composite(lay); dr = ImageDraw.Draw(im)
    for o in env.reg.objs['line']:
        if o.dead or isna(o.d['x1']): continue
        x1, x2 = bx(o, o.d['x1']), bx(o, o.d['x2']); y1, y2 = Y(o.d['y1']), Y(o.d['y2'])
        if o.d.get('extend') == 'right': x2 = W
        x1 = max(x1, 0); c = rgba(o.d['color']); w = int(o.d['width']); st = o.d.get('style')
        if st in ('dashed', 'dotted') and y1 == y2:
            a, g = (9, 6) if st == 'dashed' else (2, 4); x = x1
            while x < x2: dr.line([(x, y1), (min(x + a, x2), y1)], fill=c, width=w); x += a + g
        else: dr.line([(x1, y1), (x2, y2)], fill=c, width=w)
    for o in env.reg.objs['label']:
        if o.dead or isna(o.d['x']): continue
        x, y = bx(o, o.d['x']), Y(o.d['y'])
        if x < 0 or x > W: continue
        st = o.d['style']; c = rgba(o.d['color'])
        if st == 'arrowup': dr.polygon([(x, y), (x - 9, y + 11), (x - 3, y + 11), (x - 3, y + 24), (x + 3, y + 24), (x + 3, y + 11), (x + 9, y + 11)], fill=c)
        elif st == 'arrowdown': dr.polygon([(x, y), (x - 9, y - 11), (x - 3, y - 11), (x - 3, y - 24), (x + 3, y - 24), (x + 3, y - 11), (x + 9, y - 11)], fill=c)
        elif st == 'none': dr.text((x, y), o.d['text'], font=f(o.d['size']), fill=rgba(o.d['textcolor']), anchor='mm')
        else:
            ft = f(o.d['size']); L = dr.textlength(o.d['text'], font=ft)
            x0 = x + 6 if st == 'left' else x - 6 - L
            dr.rectangle([x0 - 4, y - 9, x0 + L + 4, y + 9], fill=rgba(o.d['color'])); dr.text((x0, y), o.d['text'], font=ft, fill=rgba(o.d['textcolor']), anchor='lm')
    t = env.reg.objs['table'][0].d['cells']; ft = f(t[(0, 0)]['text_size']); y = 4
    mw = [max([dr.textlength(t[(c, r)]['text'], font=ft) for r in (4, 5)]) + 14 for c in range(3)]; wide = max(sum(mw), max(dr.textlength(t[(0, r)]['text'], font=ft) for r in range(4)) + 14)
    mw[2] += wide - sum(mw)
    for r in range(7):
        if (0, r) not in t: continue
        x = 4
        for c in range(3 if (1, r) in t else 1):
            q = t[(c, r)]; w = mw[c] if (1, r) in t else wide
            dr.rectangle([x, y, x + w, y + 19], fill=rgba(q['bgcolor'])); dr.text((x + 6 if q['text_halign'] == 'left' else x + w / 2, y + 10), q['text'], font=ft, fill=rgba(q['text_color']), anchor='lm' if q['text_halign'] == 'left' else 'mm'); x += w
        y += 20
    q = env.reg.objs['table'][1].d['cells'][(0, 0)]; dr.text((W / 2, H * 0.95), q['text'], font=f(8), fill=rgba(q['text_color']), anchor='mm')
    im.convert('RGB').save(fn)
if __name__ == '__main__':
    A, d = user_candles(); K = 5000
    dd = Data(900, d.Tl[-K:], d.Ol[-K:], d.Hl[-K:], d.Ll[-K:], d.Cl[-K:])
    a = K - 170
    env = make(dd, vis=(dd.TMl[a], dd.TMl[-1]), now=dd.TMl[-1] + 151000); run(env); render(env, dd, a, K - 1, 'live.png', rng=(3687.2, 3564.4))
    # scrolled back: 3 Dec 12:00 IST .. 11 Dec 18:00 IST
    ix = {t: i for i, t in enumerate(dd.TMl)}
    f = lambda x: next(i for i, t in enumerate(dd.TMl) if t >= (int(np.datetime64(x, 's').astype(int)) - 19800) * 1000)
    p, q = f('2026-12-09T18:00'), f('2026-12-11T18:00')
    env = make(dd, vis=(dd.TMl[p], dd.TMl[q]), now=dd.TMl[-1] + 151000); run(env); render(env, dd, p, q, 'back.png', right=0)
