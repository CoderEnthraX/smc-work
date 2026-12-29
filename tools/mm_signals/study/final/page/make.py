import json
S='/tmp/claude-0/s/626716654269/scratchpad/acc/m17/'
W=json.load(open(S+'whole.json'));P=json.load(open(S+'page.json'))
bars=[]
nm={'minor':'Old small arrow','major':'Old star arrow','dot':'New dot','star':'New star'}
for tg in(1.,2.,3.):
    bars.append([dict(k=k,n=nm[k],w=next(q['win'] for q in W[k] if q['tg']==tg),r=next(q['r'] for q in W[k] if q['tg']==tg)) for k in('minor','major','dot','star')])
D=dict(bars=bars,ph=[[p['a'],p['b'],p['d'],p['n'],p['w'],p['f'],p['r1'],p['p0'],p['p1']] for p in W['phases']],yr=[[y['y'],y['old'][0],y['old'][1][0],y['dot'][0],y['dot'][1][0],y['star'][0],y['star'][1][0]] for y in W['years']],good=P['good'],weak=P['weak'],sell=P['sell'])
html=open('page.src.html').read().replace('/*DATA*/','const D='+json.dumps(D,separators=(',',':'))+';')
open('index.html','w').write(html);print(len(html))
