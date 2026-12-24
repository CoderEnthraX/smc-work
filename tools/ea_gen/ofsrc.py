# the trading part of SMC_OrderFlow_Strategy_by_EnthraX_v1.0.txt in the form the converter knows: the ta.* functions and the
# higher-timeframe requests written out (Hx = one higher timeframe built from the chart's candles, older ones from x_pre), no drawings
import re
P='/home/user/smc-work/SMC_OrderFlow_Strategy_by_EnthraX_v1.0.txt'
TA='''
type Sq
    float[] a

f_sq() =>
    Sq.new(array.new_float())

f_sqPush(Sq q, float x, int n) =>
    q.a.push(x)
    if q.a.size() > n
        q.a.shift()
    true

// sum / lowest / highest of the last n values (na until there are n)
f_sum(Sq q, float x, int n) =>
    f_sqPush(q, x, n)
    float s = na
    if q.a.size() == n
        s := 0.0
        for i = 0 to n - 1
            s += q.a.get(i)
    s

f_lowest(Sq q, float x, int n) =>
    f_sqPush(q, x, n)
    float s = na
    if q.a.size() == n
        s := q.a.get(0)
        for i = 0 to n - 1
            s := math.min(s, q.a.get(i))
    s

f_highest(Sq q, float x, int n) =>
    f_sqPush(q, x, n)
    float s = na
    if q.a.size() == n
        s := q.a.get(0)
        for i = 0 to n - 1
            s := math.max(s, q.a.get(i))
    s

// pivot: the value r candles back is beyond the l values before it and the r after it (d = 1 high, -1 low)
f_piv(Sq q, float x, int l, int r, int d) =>
    int n = l + r + 1
    f_sqPush(q, x, n)
    float s = na
    if q.a.size() == n
        float c = q.a.get(l)
        bool ok = true
        for i = 0 to n - 1
            if i != l and (q.a.get(i) - c) * d >= 0
                ok := false
        if ok
            s := c
    s

// smoothed average (starts with the simple average of the first n values)
type Rm
    float v
    float s = 0.0
    int   n = 0

f_rma(Rm m, float x, int len, float al) =>
    if not na(x)
        if na(m.v)
            m.s += x
            m.n += 1
            if m.n == len
                m.v := m.s / len
        else
            m.v := al * x + (1.0 - al) * m.v
    m.v

// one higher timeframe: the candle being built, the last 3 closed ones, an EMA of the closed ones
type Hx
    string tf
    float  t0
    float  o
    float  h
    float  l
    float  c
    float  h1
    float  l1
    float  o1
    float  c1
    float  h2
    float  l2
    float  o2
    float  c2
    float  h3
    float  l3
    float  o3
    float  c3
    bool   nw = false
    bool   dn = false
    Rm     em

f_hxNew(string tf) =>
    Hx.new(tf = tf, em = Rm.new())

f_hxDone(Hx x, float o, float h, float l, float c) =>
    x.o3 := x.o2
    x.h3 := x.h2
    x.l3 := x.l2
    x.c3 := x.c2
    x.o2 := x.o1
    x.h2 := x.h1
    x.l2 := x.l1
    x.c2 := x.c1
    x.o1 := o
    x.h1 := h
    x.l1 := l
    x.c1 := c
    true

f_hxBar(Hx x) =>
    float t = time(x.tf)
    x.dn := false
    x.nw := na(x.t0) or t != x.t0
    if x.nw
        if not na(x.t0)
            f_hxDone(x, x.o, x.h, x.l, x.c)
            x.dn := true
        x.t0 := t
        x.o := open
        x.h := high
        x.l := low
    else
        x.h := math.max(x.h, high)
        x.l := math.min(x.l, low)
    x.c := close
    true

f_ses(string s, string tz) =>
    float m = hour(time, tz) * 60 + minute(time, tz)
    float a = str.tonumber(str.substring(s, 0, 2)) * 60 + str.tonumber(str.substring(s, 2, 4))
    float b = str.tonumber(str.substring(s, 5, 7)) * 60 + str.tonumber(str.substring(s, 7, 9))
    a == b or (a < b ? m >= a and m < b : m >= a or m < b)
'''
HX='''
// the candle the structure code works on (the chart's or a higher one)
var float cO = na
var float cH = na
var float cL = na
var float cC = na
var int   cI = 0
'''
HREQ='''
var Hx xH = f_hxNew(HTF)
var Hx xE = f_hxNew(hbTf == "" ? HTF : hbTf)
var Hx xD = f_hxNew("D")
var Hx xW = f_hxNew("W")
var Hx xM = f_hxNew("M")
var Eng eH = f_eNew()
var int nH = 0
var float hE = na
for w = 0 to 4
    Hx x = w == 0 ? xH : w == 1 ? xE : w == 2 ? xD : w == 3 ? xW : xM
    f_hxBar(x)
    int m = 0
    if bar_index == 0
        [pO, pH, pL, pC] = x_pre(x.tf)
        m := pO.size()
    int m1 = x.dn ? 1 : math.max(m - 1, 0)
    if m1 > 0
        for j = 0 to m1 - 1
            if bar_index == 0
                f_hxDone(x, pO.get(j), pH.get(j), pL.get(j), pC.get(j))
            if w == 0
                cO := x.o1
                cH := x.h1
                cL := x.l1
                cC := x.c1
                cI := nH
                nH += 1
                f_eBar(eH, false)
            if w == 1
                hE := f_rma(x.em, x.c1, hbLen, 2.0 / (hbLen + 1.0))
    // the candle the chart starts in: its part before the chart's first candle
    if bar_index == 0 and m > 0
        x.o := pO.get(m - 1)
        x.h := math.max(x.h, pH.get(m - 1))
        x.l := math.min(x.l, pL.get(m - 1))
Tier tH = eH.tM
int qTr = tH.tr
float qS = qTr == 1 ? nz(tH.f.p, tH.lo) : qTr == -1 ? nz(tH.c.p, tH.hi) : na
float qX = qTr == 1 ? tH.hi : qTr == -1 ? tH.lo : na
float qh1 = xH.h1
float ql1 = xH.l1
float qh3 = xH.h3
float ql3 = xH.l3
float qo3 = xH.o3
float qc3 = xH.c3
cO := open
cH := high
cL := low
cC := close
cI := bar_index
'''
def src():
    s=open(P).read()
    def cut(a,b,new=''):
        nonlocal s
        i=s.index(a); j=s.index(b,i+len(a)); s=s[:i]+new+s[j:]
    def rep(a,b,n=1):
        nonlocal s
        assert s.count(a)==n,(a,s.count(a)); s=s.replace(a,b)
    # ---- data engine
    rep('oSym    = input.symbol("COMEX:GC1!", "Other symbol"','oSym    = input.string("", "Other symbol (its name at your broker)"')
    s=re.sub(r'ltfIn   = .*',lambda m:m.group().replace('"1S", "5S", "10S", "15S", "30S", ',''),s)
    for k in('nw1T','nw2T','nw3T'): s=re.sub(k+r'   = input\.time\(timestamp\("[^"]*"\), "([^"]*)"',lambda m:k+'   = input.string("2027.01.01 13:30", "'+m.group(1)+' (UTC, YYYY.MM.DD HH:MM)"',s); 
    rep('bool sameTf = ltfSel == "" or timeframe.in_seconds(ltfSel) >= cs','bool sameTf = not oSymOn and (ltfSel == "" or timeframe.in_seconds(ltfSel) >= cs)\nstring ltfUse = ltfSel == "" or timeframe.in_seconds(ltfSel) >= cs ? timeframe.period : ltfSel')
    cut('[sO, sH, sL, sC, sV] =','var float vSeen')
    rep('vSeen += nz(sV)\n','')
    i=s.index('int dq = dMode'); j=s.index('\n',i); dq=s[i:j].replace('realA ? 2 : 1','1'); s=s[:i]+s[j+1:]
    cut('    [aO, aH, aL, aC, aV] = request','    int nA','    [aO, aH, aL, aC, aT, aV] = request.security_lower_tf(oSymOn ? oSym : "", ltfUse, [open, high, low, close, time_close, volume])\n')
    rep('float dl = dq == 0 ? na','vSeen += sameTf ? nz(volume) : nz(vvL)\n'+dq+'\nfloat dl = dq == 0 ? na')
    rep('f_dl(sO, sH, sL, sC, nz(sV))','f_dl(open, high, low, close, nz(volume))'); rep('sameTf ? sV : vvL','sameTf ? volume : vvL')
    rep('bool conf = barstate.isconfirmed','bool conf = true')
    # ---- structure engine on the "current candle" variables
    i=s.index('type SLine'); j=s.index('// the chart\'s structure; the 3 tiers'); e=s[i:j]
    a='        if low[1] < low[2] and low[1] < low\n'; b='        if high[1] > high[2] and high[1] > high\n'; assert a in e and b in e
    e=e.replace('    if bar_index >= 2\n'+a,'    int q = array.size(e.bH)\n    if bar_index >= 2 and q >= 3\n        float l1 = e.bL.get(q - 2)\n        float h1 = e.bH.get(q - 2)\n        if l1 < e.bL.get(q - 3) and l1 < low\n').replace(b,'        if h1 > e.bH.get(q - 3) and h1 > high\n').replace('e.msLB, low[1]','e.msLB, l1').replace('e.msHB, high[1]','e.msHB, h1')
    assert 'low[' not in e and 'high[' not in e
    e=re.sub(r'(?<![\w.])(high|low|close|open|bar_index)\b(?!\s*\()',lambda m:{'high':'cH','low':'cL','close':'cC','open':'cO','bar_index':'cI'}[m.group(1)],re.sub(r'//.*','',e))
    s=s[:i]+HX+e+s[j:]
    i=s.index('string HTF = cs'); j=s.index('f_htf() =>'); htf=s[i:j]; s=s[:i]+s[j:]
    cut('f_htf() =>','// =====')
    rep("// the chart's structure; the 3 tiers' levels","@HREQ@\n// the chart's structure; the 3 tiers' levels"); rep('@HREQ@',htf+HREQ)
    s=s.replace('// =====================================================================\n// A. DATA ENGINE',TA+'\n// A. DATA ENGINE',1)
    # ---- ta.*
    rep('float avV = ta.sma(vv, aLen)[1]','var Sq q1 = f_sq()\nvar Sq q2 = f_sq()\nvar Sq q3 = f_sq()\nvar Sq q4 = f_sq()\nvar Sq q5 = f_sq()\nvar Sq q6 = f_sq()\nvar Sq q7 = f_sq()\nvar Sq q8 = f_sq()\nvar Sq q9 = f_sq()\nvar Sq q10 = f_sq()\nvar Sq q11 = f_sq()\nvar Sq q12 = f_sq()\nvar Sq q13 = f_sq()\nvar Rm r1 = Rm.new()\nvar Rm r2 = Rm.new()\nvar Rm r3 = Rm.new()\nfloat avV0 = f_sum(q1, vv, aLen) / aLen\nfloat avV = avV0[1]')
    rep('float avR = ta.sma(rng, aLen)[1]','float avR0 = f_sum(q2, rng, aLen) / aLen\nfloat avR = avR0[1]')
    rep('ta.atr(atLen)','f_rma(r1, bar_index == 0 ? rng : math.max(rng, math.max(math.abs(high - close[1]), math.abs(low - close[1]))), atLen, 1.0 / atLen)')
    rep('ta.sma(atrV, 100)','f_sum(q3, atrV, 100) / 100')
    rep('session.isfirstbar','dNw')
    rep('float mfUp = math.sum(hlc3 > hlc3[1] ? hlc3 * vz : 0.0, mfLen)','float hc3 = hlc3\nfloat mfUp = f_sum(q4, hc3 > hc3[1] ? hc3 * vz : 0.0, mfLen)'); rep('math.sum(hlc3 < hlc3[1] ? hlc3 * vz : 0.0, mfLen)','f_sum(q5, hc3 < hc3[1] ? hc3 * vz : 0.0, mfLen)')
    rep('float obv = ta.cum(math.sign(nz(ta.change(close))) * vz)','float chg = close - close[1]\nvar float obv = 0.0\nobv += math.sign(nz(chg)) * vz')
    rep('float rsi = ta.rsi(close, rsLen)','float rUp = f_rma(r2, na(chg) ? na : math.max(chg, 0.0), rsLen, 1.0 / rsLen)\nfloat rDn = f_rma(r3, na(chg) ? na : math.max(-chg, 0.0), rsLen, 1.0 / rsLen)\nfloat rsi = na(rUp) or na(rDn) ? na : rDn == 0 ? 100.0 : 100.0 - 100.0 / (1.0 + rUp / rDn)')
    rep('bool nLo = low < ta.lowest(low, exLook)[1]','float exLo0 = f_lowest(q6, low, exLook)\nbool nLo = low < exLo0[1]'); rep('bool nHi = high > ta.highest(high, exLook)[1]','float exHi0 = f_highest(q7, high, exLook)\nbool nHi = high > exHi0[1]')
    rep('ta.pivotlow(low, pvL, pvR)','f_piv(q8, low, pvL, pvR, -1)'); rep('ta.pivothigh(high, pvL, pvR)','f_piv(q9, high, pvL, pvR, 1)')
    for k,(a,b) in enumerate([('ta.lowest(low, stC)','f_lowest(q10, low, stC)'),('ta.highest(high, stC)','f_highest(q11, high, stC)'),('ta.lowest(low, stLook)','f_lowest(q12, low, stLook)'),('ta.highest(high, stLook)','f_highest(q13, high, stLook)')]): rep(a,b)
    cut('// F33 footprint','// I42 HTF bias','bool b10 = false\nbool s10 = false\n'); cut('string htf = hbTf','bool b14')
    for l in('fpOn','fpTk','fpImb','fpN','fpPoc','fpPt','fpMu'): s=re.sub(r'^'+l+r' *= input.*\n','',s,flags=re.M)
    rep('flOn, skOn, fpOn, mfOn','flOn, skOn, false, mfOn'); rep('flPt, skPt, fpPt, mfPt','flPt, skPt, 0, mfPt'); rep('flMu, skMu, fpMu, mfMu','flMu, skMu, false, mfMu')
    # ---- filters
    for z in('2000-0000','0200-0500','0700-1000','1000-1200'): rep('not na(time(timeframe.period, "%s:1234567", NY))'%z,'f_ses("%s", NY)'%z)
    rep('na(time(timeframe.period, ssWin + ":1234567", IST))','not f_ses(ssWin, IST)')
    cut('bgcolor(','int nyY'); rep('int nyY = year(time, NY)\n',''); rep('int nyM = month(time, NY)\n','')
    rep('        int w = dayofweek(timestamp(NY, nyY, nyM, k, 12, 0), NY)\n','        int w = (nyW - 1 - (nyD - k) + 70) % 7 + 1\n')
    rep('int t830 = timestamp(NY, nyY, nyM, nyD, 8, 30)','float ny0 = time - (hour(time, NY) * 60 + minute(time, NY)) * 60000\nfloat t830 = ny0 + 510 * 60000'); rep('int t1000 = timestamp(NY, nyY, nyM, nyD, 10, 0)','float t1000 = ny0 + 600 * 60000')
    rep('f_hit(int _t)','f_hit(float _t)')
    for k in '123': rep('f_hit(nw%sT)'%k,'f_hit(x_time(nw%sT))'%k)
    # ---- points
    rep('int tHtf = time(HTF)\n',''); rep('bar_index > 0 and tHtf != tHtf[1], qh1','bar_index > 0 and xH.nw, qh1')
    cut('for tf in array.from("D", "W", "M")','var float[] plV','dwm.push(xD.h1)\ndwm.push(xD.l1)\ndwm.push(xW.h1)\ndwm.push(xW.l1)\ndwm.push(xM.h1)\ndwm.push(xM.l1)\n')
    rep('f_htf','f_htf',0)
    # ---- drawings, alerts, table
    i=s.index('type OS\n'); j=s.index('float pipSz = '); s=s[:i]+s[j:]
    cut('// update the open boxes','// STRATEGY: orders',''); s=s.replace('var bool[] AL = array.from(al0, al1, al2, al3, al4, al5, al6, al7, al8, al9, al10, al11, al12, al13, al14)\n','')
    for l in('al0','al1','al2','al3','al4','al5','al6','al7','al8','al9','al10','al11','al12','al13','al14'): s=re.sub(r'^'+l+r' *= input.*\n','',s,flags=re.M)
    for a,b in [('S1. SMC','5. SMC'),('S2. Sig','6. Sig'),('S3. Con','7. Con'),('A. Data','8. Data'),('E22. ','9. '),('E23. ','10. '),('E24. ','11. '),('E25. ','12. '),('E26. ','13. '),('E27. Delta divergence (pivots also used by G34-36)','14. Delta divergence (pivots also used by MFI / OBV / RSI)'),('F28. ','15. '),('F29. ','16. '),('F30. ','17. '),('F31. ','18. '),('F32. ','19. '),('G34. ','20. '),('G35. ','21. '),('G36. ','22. '),('H37. ','23. '),('H38. ','24. '),('H39. ','25. '),('H40. ','26. '),('I41-45. ','27. '),('I42. ','28. '),('J46-47. Signal box: entry / stop / TP1-TP4 (drawing only)','29. Stop and targets (TP1-TP4)')]: rep('"'+a,'"'+b)
    rep('order-flow points (E22-G36)','order-flow points (sections 9 to 22)')
    # ---- orders: every trade its own id, no TheConnector text
    cut('f_xMsg(int _d','float xPos = strategy'); s=re.sub(r', alert_message = f_xMsg\((?:[^()]|\([^()]*\))*\)','',s); cut('f_xB36(int n)','f_xMin(string hm)')
    s=re.sub(r'^        xTag := .*\n','',s,flags=re.M); rep('var string xTag = ""','var int xLs = 0')
    rep('strategy.close(xPos > 0 ? "L" : "S"','strategy.close(xId',2)
    s=s.replace('strategy.close(xId','strategy.close(strategy.opentrades.entry_id(0)')
    rep('math.floor(xRisk / rk / qs)','math.floor(xRisk / (rk * syminfo.pointvalue) / qs)'); rep('math.floor(xEq * xLev / close / qs)','math.floor(xEq * xLev / (close * syminfo.pointvalue) / qs)'); rep('        xId := id\n','',0)
    rep('string id = d == 1 ? "L" : "S"','string id = (d == 1 ? "L" : "S") + str.tostring(xUid)')
    rep('string xDk = str.format_time(time, "yyyyMMdd", IST)','int xDk = year(time, IST) * 10000 + month(time, IST) * 100 + dayofmonth(time, IST)'); rep('var string xDkL = ""','var int xDkL = 0')
    s=re.sub(r'(?<![\w."])cs\b(?!\s*\()','chS',s); s=re.sub(r'(?<![\w."])sym\b(?!\s*\()','datS',s)
    return s
if __name__=='__main__': s=src(); open('of_src.txt','w').write(s); a='stop = sl, limit = tp)'; assert s.count(a)==1; b='                xRun := 0\n        else\n            xRun := 0\n'; assert s.count(b)==1; open('of_src_ea.txt','w').write(s.replace(b,b.replace('        else\n','        else if strategy.closedtrades.profit(i) > 0\n')).replace(a,'stop = math.round_to_mintick(sl), limit = math.round_to_mintick(tp))'))
