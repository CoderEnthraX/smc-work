from t13 import *
import mmrun as M
d=mk('1D');d.TCl=M.closes(d);M.closes(d);e=M._make(d,{},extra=[(' = request.security(syminfo.tickerid, hiT ? "1D" : timeframe.period, f_day())',' = f_day()'),('time_close[1]','tclp()')])
e.g['tclp']=lambda:0;D=M.DAYS;b=[0];n=[0]
def ea(v,i):
    if i<200:return
    n[0]+=1;g=v.g;h,l=D.win(i);h1,l1=D.win(i-1)
    if any(abs(x-y)>1e-6 for x,y in((g['dyH'],h),(g['dyL'],l),(g['d1H'],h1),(g['d1L'],l1),(g['d1Ph'],D.H[i-1]),(g['d1Pl'],D.L[i-1]))) or g['dyT']!=D.C[i]*1000:b[0]+=1
M.run(e,each=ea);print('f_day daily candles',n[0],'wrong',b[0])
