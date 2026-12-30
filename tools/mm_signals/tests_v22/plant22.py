# planted mistakes in the new parts; trend.py / off.py must see them
import sys,io,contextlib
import run2
P=[('Medium calm 1.25','? 1.0 : 1.2 ','? 1.0 : 1.25 ','Medium',2),('Medium like Strict','xSr == "Strict" ? 1.0','xSr != "Loose" ? 1.0','Medium',2),('Loose place .37','xSr == "Loose" ? 0.2 :','xSr == "x" ? 0.2 :','Loose',2),('Loose place .22','? 0.2 : 0.37','? 0.22 : 0.37','Loose',2),('Medium gets loose place','xSr == "Loose" ? 0.2','xSr != "Strict" ? 0.2','Medium',2),
('hover text','(vC < 1 and nS * vS >= 0.37 ?','(nS * vS >= 0.37 ?','Medium',2),('table calm','c4 = vC < sCa','c4 = vC < 1','Medium',3),('table place text','(0.5 + sPl)','(0.5 + 0.37)','Loose',2),('arrow without the turn','avUp and not avUp[1]','avUp','off',2),('order age','i - b > iExp','i - b >= iExp','off',2),('CONT near','<= iCoN * pipA','<= 3 * iCoN * pipA','off',5)]
import trend as T,off as O
for k in map(int,sys.argv[1].split(',')):
    nm,a,b,m,j=P[k];run2.XT[:]=[(a,b)];f=io.StringIO()
    with contextlib.redirect_stdout(f):
        if m!='off':T.MO[0]=m;hit=T.go(*T.R_[j],T.Req(T.cand(86400)))[0]
        else:
            sec,s0,n,sym=O.J[j];n=4000;hit=0
            for s1 in (s0,'2025-02-03','2023-06-05'):
                d,_=O.win(sec,s1,n)
                if sym=='eur':
                    g=lambda x:[round(.45+v*2.5e-4,5) for v in x];d=O.Data(sec,d.Tl,g(d.Ol),g(d.Hl),g(d.Ll),g(d.Cl))
                hit+=O.pair(d,sym)[0]
    print('PLANTED %-26s'%nm,'CAUGHT' if hit else 'NOT CAUGHT',hit,flush=True)
