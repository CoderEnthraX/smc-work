from mmrun import *
from cmp import gold
d=gold(900,'2025-01-06',1500)
for ov in ({'iCmp':True,'iMin':10,'iKeep':150,'sBad':True,'sCnt':True,'iMaj':.5,'iMajB':20},{'iCmp':True}):
    mx={'line':0,'label':0,'box':0}
    e=make(d,ov,live=True,tick=.01,vis=(d.TMl[-200],d.TMl[-1]))
    def ea(e,i):
        for q in mx: mx[q]=max(mx[q],e.reg.nlive[q])
    run(e,each=ea);print(ov,mx,'auto-deleted',sum(1 for q in mx for o in e.reg.objs[q] if o.auto))
