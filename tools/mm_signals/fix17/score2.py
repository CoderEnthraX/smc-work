from score import *
def t(name,o=None,**kw):
    b=dict(D30=1,AGE='swing',RX2=2,OPP=1,FO=1);b.update(o or {});R.__dict__.update(b);bad,info=score(**kw);print(name,'|',len(T)-len(bad),'of',len(T),bad,flush=True)
t('NEW')
for n in(40,46,47,48,49,50,51,52,60):t('N %d'%n,expiry=n)
t('no arrow cancel',dict(OPP=0));t('no target first',cancel=0);t('neither',dict(OPP=0),cancel=0);t('no fill first',dict(FO=0))
t('1 month',dict(D30=0))
t('no arrow, no FO',dict(OPP=0,FO=0))
