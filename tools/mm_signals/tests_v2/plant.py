# planted mistakes in the new parts: the tests must find them
import run2,sys,io,contextlib,time
P=[('buy only two of three days','cC > k60[1] and cC > k12[1] and cC > k25[1]','cC > k60[1] and cC > k12[1]','t0'),('timing 88%','vP >= 0.4 - 0.000000001\n    bool bS','vP >= 0.38 - 0.000000001\n    bool bS','t0'),('pause 15','tI - tBk >= 16','tI - tBk >= 15','t2'),('days of today (looks ahead)','kS[1] * math.sqrt','kS * math.sqrt','t1'),('calm one day late','c1 / c2','c1[1] / c2','t1'),
('week = day','timeframe.change("1W")','timeframe.change("1D")','t0'),('stop 50 candles','ta.lowest(low, 100)\n    float a5','ta.lowest(low, 50)\n    float a5','t0'),('strong without calm','vC < 1 and nS','nS','t2'),('15m candle one late on 1m','cT != cT[1]','cT[1] != cT[2]','t1'),('entry = close','Rt.new(nS, open, nS','Rt.new(nS, close, nS','t0'),
('stop after target','            else if q.d * ((q.d == 1 ? low : high) - q.sl) <= 0\n','            else if q.d * ((q.d == 1 ? low : high) - q.sl) <= 0 and not (q.d * ((q.d == 1 ? high : low) - q.en) / rk >= 1)\n','s3'),('2R counted at 1R','k >= 2 ? 1 : 0','k >= 1 ? 1 : 0','s0'),('fill candle stop ignored','f_new(mt.d, mt.en, mt.sl, sH)','f_new(mt.d, mt.en, mt.sl, false)','s3'),('main 1R wrong side','m0.en + (m0.en - m0.sl)','m0.en + m0.d * (m0.en - m0.sl)','s0'),
('open arrow: closed swing only','f_zz(oN, high >= hiN, low <= loN)','f_zz(oN, false, false)','s5'),('Major arrows not counted','rcA.q.push(Rt.new(-zJ.d, na, zJ.p))','rcA.q.size()','s7'),('both text always','trL.bt or (sN','true or (sN','s0'),('both text live missing','(sN == 3 and sHt and tHt)','false','s9'),('trend line hit live missing','u.k >= j or ug >= j','u.k >= j','s0')]
if __name__=='__main__':
    a,b=map(int,sys.argv[1].split('/'))
    for nm,x,y,t in P[a::b]:
        t0=time.time();run2.XT[:]=[(x,y)];f=io.StringIO();hit=0
        try:
            with contextlib.redirect_stdout(f):
                if t[0]=='t':
                    import trend as T
                    for j in({'t0':(1,0),'t1':(5,3),'t2':(2,8)}[t]):
                        c=T.cand(900);u=T.pd.Timestamp(T.R_[j][1],tz='UTC').timestamp();rq=T.Req(T.cand(86400),None if T.R_[j][0]>=900 else [q[(c[0]>u-86400*40)&(c[0]<u+86400*90)] for q in c]);hit+=T.go(*T.R_[j],rq)[0]
                        if hit:break
                else:
                    import score as Z
                    for j in([int(t[1])]+[8,1,4]):
                        hit+=Z.go(*Z.J[j],ov=dict(iTp=20.) if j==8 else dict(iCoT=5.) if j==9 else None)
                        if hit or time.time()-t0>25:break
        except Exception as e:hit=-1;f.write(repr(e))
        print('PLANTED %-32s'%nm,'CAUGHT' if hit>0 else 'ERROR '+f.getvalue()[-200:] if hit<0 else 'NOT CAUGHT','%.0fs'%(time.time()-t0),flush=True)
