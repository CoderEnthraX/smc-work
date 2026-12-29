from mmrun import *
A,dd=user_candles();vis=(dd.TMl[-190],dd.TMl[-1]);N='/home/user/smc-work/Major_Minor_Signals_by_EnthraX_v1.%d.txt'
def go(v,ov):
    e=make(dd,ov,src=N%v,vis=vis);al=run(e);g=e.g
    sg=[(s.d,s.t,s.sp,s.bo) for s in g['sg']];mg=[(s.d,s.t) for s in g['mg']];m=g['mt']
    cells={k:(c['text'],c['tooltip'].replace('v1.1','v1.0')) for k,c in e.reg.objs['table'][0].d['cells'].items()}
    ln=sorted((str(o.d['x1']),str(o.d['y1']),str(o.d['y2'])) for o in e.reg.objs['line'] if not o.dead)
    return (al,sg,mg,(m.en,m.sl,m.tp,m.hit),cells,ln,g['nAll'],g['nBad']),e
for ov in ({},{'sBad':True,'aBad':True,'iMin':40}):
    a,_=go(0,ov);b,e=go(1,ov);print([x==y for x,y in zip(a,b)],a[-2:])
_,e=go(1,{'iBlT':'Painted for ever'});print('painted',len(e.pc),'signals',e.g['nAll'],'blue lines',sum(1 for o in e.reg.objs['line'] if not o.dead and o.d['color'][0].upper()=='#2586FA'))
for t in ('Triangle','Chart arrow'):
    _,e=go(1,{'iArT':t});print(t,sorted({(o.d['style'],o.d['text']) for o in e.reg.objs['label'] if not o.dead and o.d['style'] in('up','down','arrowup','arrowdown')}))
