import run2,sys,io,contextlib,time
P=[('strong shown with trend only','sg1 ? shS : shT','sg1 ? true : shT',2),('boards mixed','Rc c = sg1 ? rcS : rcT','Rc c = rcT',2),('week without the days before','math.max(cDh, nz(kWh[1], cDh))','cDh','t'),('week of today (looks ahead)','nw ? na : w3','wh','t'),
('early 1.4 ATR','eR > 1.5 * atrP','eR > 1.4 * atrP',2),('early 65%','>= 0.7 * eR','>= 0.65 * eR',2),('early trend reversed','tNw == eD','tNw == -eD',2),('early only Minor moves','xEw and eN > 0','xEw and eN > 1',2),('trend uses open','close > k60 and close','open > k60 and close',0),('early / arrow trend with 2 of 3','close > k60 and close > k12 and close > k25 ? 1','close > k12 and close > k25 ? 1',1),('trend one day late','int   tNw = na(k25) or not tOk ? 0 : close > k60','int   tNw = na(k25) or not tOk ? 0 : close[1] > k60',4),('filter not on alerts','gN and aMin and (not xAf or tNw == -zN.d)','gN and aMin',2),
('filter: own flag wrong','z.p, -z.d == tNw)','z.p, z.d == tNw)',2),('filter board','if xAc and (not xAf or tNw == -zN.d)','if xAc',2),('main lines stay','Major High / Major Low lines", group = G3) and xSys','Major High / Major Low lines", group = G3)',2),('main alert stays','main trade (waiting order, entry, target, stop)", group = G5) and xSys','main trade (waiting order, entry, target, stop)", group = G5)',2),('strong 1.1 calm','vC < 1 and nS','vC < 1.1 and nS','t')]
for nm,x,y,j in ([P[int(sys.argv[1][1:])]] if sys.argv[1][0]=='#' else P[int(sys.argv[1])::4]):
    t0=time.time();run2.XT[:]=[(x,y)];f=io.StringIO();hit=0
    try:
        with contextlib.redirect_stdout(f):
            if j=='t':
                import trend as T
                hit=T.go(900,'2025-01-20',5000,T.Req(T.cand(86400)))[0]
            else:
                import new as N;hit=N.go(*N.J[j])
    except Exception as e:hit=-1;f.write(repr(e))
    print('PLANTED %-32s'%nm,'CAUGHT' if hit>0 else 'ERROR '+f.getvalue()[-300:] if hit<0 else 'NOT CAUGHT','%.0fs'%(time.time()-t0),flush=True)
