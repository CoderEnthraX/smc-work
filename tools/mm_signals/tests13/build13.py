S='/home/user/smc-work/Major_Minor_Signals_by_EnthraX_v1.2.txt';D='/home/user/smc-work/Major_Minor_Signals_by_EnthraX_v1.3.txt'
s=open(S,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
def cut(a,z,b):                       # replace from a up to (not including) z
    global s
    assert s.count(a)==1 and s.count(z)==1,(a,z);i=s.index(a);j=s.index(z);assert i<j;s=s[:i]+b+s[j:]
s=s.replace('v1.2','v1.3')
L=s.split('\n');print(L[1][:300]);print(L[2][:300])
# ---- inputs
r('"Round number: after the Major signal a candle must close through a round price. Then an order waits at that price (WAIT BUY / WAIT SELL). The trade starts when price comes back to it.\\nExample: close 3613 goes through 3600 -> WAIT BUY 3600 -> price comes back to 3600 -> BUY 3600.\\n\\nSignal close / BO price: the trade starts at once at the signal."',
  '"Round number: after a Major swing (star) the first candle that closes through a round price puts an order there (WAIT BUY / WAIT SELL). The trade starts when price comes back to it. It does not need the arrow.\\nExample: close 3598, then close 3613 = through 3600 -> WAIT BUY 3600 -> price comes back to 3600 -> BUY 3600.\\nOne order for each Major swing. While the order waits its target moves with the range.\\n\\nSignal close / BO price: the trade starts at once at the Major arrow."')
r('up to 30m = 1 week, up to 2h = 2 weeks, up to 4h = 1 month, daily = 90 days, weekly = 655 days, monthly = 620 days."','15m / 30m = 1 week, 1h = 2 weeks, 2h to 4h = 1 month, daily and higher = 90 days (daily candles)."')
r('Automatic: up to 5m = 1 day','Automatic: 1m to 5m = 1 day')
r('bool   iZn   = input.bool(true, "Cancel the waiting order when price closes in the opposite zone", group = G2, tooltip = "Zones = the lowest and the highest 12.5% of the range. A waiting BUY is cancelled when a candle closes in the highest 12.5%, a waiting SELL in the lowest 12.5%.")',
  'bool   iCan  = input.bool(true, "Cancel the waiting order when price reaches the target first", group = G2, tooltip = "Example: WAIT BUY 3600, target 3667. Price goes to 3667 without coming back to 3600 -> the order is cancelled.")')
r('input.int(56, "Arrow size"','input.int(54, "Arrow size"')
# ---- types
r('type Wt                     // a Major signal that waits for its breakout through a round number\n    int   d\n    float c                 // close of the signal candle\n    float sp                // swing price\n    float bo\n    int   b\n\n','')
r('    int   st                // 0 = the order waits, 1 = the trade runs, 2 = target reached, 3 = stopped\n','    int   st                // 0 = the order waits, 1 = the trade runs, 2 = target reached, 3 = stopped\n    bool  ck = false        // the target was not reached yet when the order was made\n    bool  un = false        // entry and target in the same candle\n')
r('// 1 = BUY, -1 = SELL\n    int   t                 // signal candle','// 1 = BUY, -1 = SELL\n    int   t                 // signal candle')
r('// low / high of the candles next to it','// low / high of the two candles before and after it')
# ---- values
r('float loP  = low[1]\nfloat hiP  = high[1]\n','float loP  = math.min(low[1], low[2])\nfloat hiP  = math.max(high[1], high[2])\n')
cut('float dyR  = iRng','bool  nwDay','''int   DAY  = 86400000
bool  hiT  = tfS >= 604800                                           // weekly and higher
float dyR  = iRng > 0 ? iRng : tfS <= 300 ? 1.0 : tfS <= 1800 ? 7.0 : 90.0
int   wS   = iRng > 0 or tfS <= 1800 ? time - int(dyR * DAY) : tfS >= 86400 ? time_close - 90 * DAY : tfS <= 3600 ? timestamp(xTz, year(t14, xTz), month(t14, xTz), dayofmonth(t14, xTz), 0, 0, 0) : timestamp(xTz, yL, mL, math.min(dN, dL), 0, 0, 0)
string nmR = iRng > 0 ? str.tostring(iRng) + " days" : tfS <= 300 ? "1D" : tfS <= 1800 ? "1W" : tfS <= 3600 ? "2W" : tfS < 86400 ? "1M" : "90D"
''')
r('nwDay = timeframe.change("1D")\n','nwDay = timeframe.change("1D")\n')
# window helper before the previous day part
r('// the part of the chart that is on the screen\n','''// highest (d = 1) / lowest (d = -1) price of the candles that opened at or after s: add this candle, drop the old ones
f_push(array<Pt> q, float x, int d, int s) =>
    while q.size() > 0 and d * (x - q.last().p) >= 0
        q.pop()
    q.push(Pt.new(time, x))
    while q.size() > 1 and q.first().t < s
        q.shift()
    q.first().p

// weekly and higher: the last 90 days and the day before come from the daily candles
f_day() =>
    var array<Pt> a = array.new<Pt>()
    var array<Pt> b = array.new<Pt>()
    float h = na
    float l = na
    if timeframe.isdaily
        h := f_push(a, high, 1, time_close - 90 * 86400000)
        l := f_push(b, low, -1, time_close - 90 * 86400000)
    [h, l, h[1], l[1], high[1], low[1], time_close, time_close[1]]

[dyH, dyL, d1H, d1L, d1Ph, d1Pl, dyT, d1T] = request.security(syminfo.tickerid, hiT ? "1D" : timeframe.period, f_day())
if hiT
    pdH := d1Ph
    pdL := d1Pl
    pdT := time

// the part of the chart that is on the screen
''')
cut('// range: add the closed candle, give back','// one step of a zigzag','')
cut('// the round number a candle must close through\n','f_left(int ms)','''// main trade: entry en, swing price sp, range wH - wL
f_tp(int d, float wH, float wL) => math.round_to_mintick(d == 1 ? wL + (wH - wL) * iTp / 100 : wH - (wH - wL) * iTp / 100)
f_trd(int d, float en, float sp, float wH, float wL, int st) => Trd.new(d, time, bar_index, math.round_to_mintick(en), math.round_to_mintick(sp - d * iSl * syminfo.mintick), f_tp(d, wH, wL), st, d * (f_tp(d, wH, wL) - close) > 0)

// does this candle close through a round number after the swing? (the number, na = no)
f_brk(Zz z) =>
    int   d = -z.d
    float v = d == 0 ? na : f_rnd(close, d, f_step())
    d != 0 and z.b < bar_index and d * (v - clP) > 0 and d * (v - z.p) > 0 ? v : na

''')
# ---- engine
r('var Wt         wt  = na                          // Major signal without a breakout so far\n','var bool       dnJ = false                       // this Major swing already had its order\n')
r('var float      stC = na                          // round number step and breakout price at the last closed candle\nvar float      lvC = na\n','var float      stC = na                          // round number step at the last closed candle\n')
r('if s0.b == bar_index - 1\n','if s0.b >= bar_index - 2\n')
r('    float wH = f_push(qH, high, 1)\n    float wL = f_push(qL, low, -1)\n','    float wH = f_push(qH, high, 1, wS)\n    float wL = f_push(qL, low, -1, wS)\n    if hiT and iRng == 0 and not na(dyH)\n        wH := dyH\n        wL := dyL\n')
r('''        mg.pop()
        wt := na
        if not na(mt)
            if mt.st == 0
                mt := na
''','''        mg.pop()
''')
cut('        wt := Wt.new(','    if aMaj and aT != ""','''    // main trade: 1. a new Major swing: its first order is free again, the order of the old swing goes
    string aT = ""
    if eJ > 0
        dnJ := false
        if not na(mt)
            if mt.st == 0
                aT := "WAIT " + f_sd(mt.d) + " " + who + " " + f_px(mt.en) + " cancelled: new Major swing"
                mt := na
    // 2. the running trade reaches its stop or target; the waiting order is filled or cancelled
    if not na(mt)
        bool sH = mt.d * ((mt.d == 1 ? low : high) - mt.sl) <= 0
        bool tH = mt.d * ((mt.d == 1 ? high : low) - mt.tp) >= 0
        if mt.st == 1
            mt.st := sH ? 3 : tH ? 2 : 1
        else if mt.d * ((mt.d == 1 ? low : high) - mt.en) <= 0 and mt.d * (mt.tp - mt.en) > 0
            mt.st := sH ? 3 : tH ? 2 : 1
            mt.un := tH
            mt.t  := time
            if mt.st == 1
                aT := "MAIN " + f_sd(mt.d) + " " + who + " | entry " + f_px(mt.en) + " | SL " + f_px(mt.sl) + " | TP " + f_px(mt.tp)
        else if iCan and mt.ck and tH
            aT := "WAIT " + f_sd(mt.d) + " " + who + " " + f_px(mt.en) + " cancelled: target reached first"
            mt := na
    if not na(mt)
        if mt.st >= 2
            aT := "MAIN " + f_sd(mt.d) + " " + who + (mt.st == 2 ? " | target " + f_px(mt.tp) : " | stop " + f_px(mt.sl)) + " reached"
            ml := mt
            mt := na
        else if mt.st == 0
            mt.tp := f_tp(mt.d, wH, wL)                                 // the target of a waiting order moves with the range
    // 3. a new order: the candle closes through a round number
    if na(mt)
        bool  rn = iEnt == "Round number"
        float lv = rn ? (dnJ or bar_index < iMin ? na : f_brk(zJ)) : not gJ ? na : iEnt == "Signal close" ? close : zJ.bo
        if not na(lv)
            Trd nw = f_trd(-zJ.d, lv, zJ.p, wH, wL, rn ? 0 : 1)
            dnJ := true
            if rn or nw.d * (nw.tp - nw.en) > 0
                mt := nw
                aT := (aT == "" ? "" : aT + " // ") + (rn ? "WAIT " : "MAIN ") + f_sd(nw.d) + " " + who + " | entry " + f_px(nw.en) + " | SL " + f_px(nw.sl) + " | TP " + f_px(nw.tp)
    stC := f_step()
''')
# ---- signs
r('s.d * (s.n - s.d * 0.015 * vr)) - s.d * vr * 0.028 * iArN / 56','s.d * (s.n - s.d * 0.016 * vr)) - s.d * vr * 0.031 * iArN / 54')
r('half of its height is about 2.8% of the screen at size 56','half of its height is about 3.1% of the candles on the screen at size 54')
r('size = m or iCmp ? 12 : 10, tooltip = nm','size = iCmp ? 12 : m ? 22 : 10, tooltip = nm')
r('            f_draw(s, true, sg.size() - k <= 30)\n','''            f_draw(s, true, sg.size() - k <= 30)
    // the star of the newest Major swing is there before its arrow
    if sDot and zJ.d != 0 and not zJ.ok
        dLb.push(label.new(zJ.t, zJ.p, iCmp ? "M" : "\u2721", xloc = xloc.bar_time, color = noC, style = iCmp ? label.style_label_right : label.style_none, textcolor = iCmp ? (zJ.d == -1 ? iCmB : iCmS) : #8B8E96, size = iCmp ? 12 : 22, tooltip = "Major swing, no signal yet\\n" + f_px(zJ.p)))
''')
# ---- lines
r('''    r.y := p
    if v
''','''    r.y := p
    if v and tx != ""
''')
# ---- table
r('        f_cell(1, r, "--", color.white, #0B0B0F, text.align_center, "No signal yet")','        f_cell(1, r, "--", color.white, #6B7282, text.align_center, "No signal yet")')
r('text_color = #6F7380, text_size = 8, text_formatting','text_color = #6F7380, text_size = 10, text_formatting')
r('table.cell(tn, 0, 1, " ", height = 4, text_size = 8)','table.cell(tn, 0, 1, " ", height = 3, text_size = 8)')
r('    bool   fil = m0.st == 0 and op and m0.d * ((m0.d == 1 ? low : high) - m0.en) <= 0 and not tHt\n    int    st  = m0.st == 1 ? (sHt ? 3 : tHt ? 2 : 1) : fil ? (sHt ? 3 : 1) : m0.st\n',
  '    bool   fil = m0.st == 0 and op and m0.d * ((m0.d == 1 ? low : high) - m0.en) <= 0 and m0.d * (m0.tp - m0.en) > 0\n    int    st  = m0.st == 1 or fil ? (sHt ? 3 : tHt ? 2 : 1) : m0.st\n')
r('    float  rng = math.max(nz(rHi - rLo), syminfo.mintick)                 // range of the closed candles\n    float  pL  = (clC - nz(rLo, clC)) / rng * 100\n',
'''    // range of the closed candles (weekly and higher: of the closed daily candles)
    bool   dOp = hiT and timenow < nz(dyT)
    bool   dUs = hiT and op and iRng == 0 and not na(dOp ? d1H : dyH)
    float  gHi = dUs ? (dOp ? d1H : dyH) : rHi
    float  gLo = dUs ? (dOp ? d1L : dyL) : rLo
    int    wE  = tfS < 86400 or iRng > 0 ? timenow : hiT ? (dOp ? d1T : dyT) : op ? tcP : time_close
    int    wB  = tfS < 86400 or iRng > 0 ? wS : wE - 90 * DAY
    float  rng = math.max(nz(gHi - gLo), syminfo.mintick)
    float  pL  = (clC - nz(gLo, clC)) / rng * 100
''')
r('int   tP   = time[1]\n','int   tP   = time[1]\nint   tcP  = time_close[1]\n')
r('    string mTx = mV or not na(ml) ? "MAIN " + sd + "  " + f_px(m0.en) + "\\nSL " + f_px(m0.sl) + "   TP " + f_px(m0.tp) + "\\n" + sT : "No main trade so far"\n',
'''    string mTx = mV or not na(ml) ? "MAIN " + sd + "  " + f_px(m0.en) + "\\nSL " + f_px(m0.sl) + "   TP " + f_px(m0.tp) + "\\n" + sT + (m0.un or (fil and tHt) ? "\\nEntry and target in the same candle: which came first is unknown" : "") : "No main trade so far"
    string lTx = na(ml) ? "" : "\\nLast main trade: " + f_sd(ml.d) + " " + f_px(ml.en) + "  SL " + f_px(ml.sl) + "  TP " + f_px(ml.tp) + "  " + (ml.st == 2 ? "TP HIT" : "SL HIT")
    // weekly and higher: the open candle is already through a round number = the order is shown in the table before the candle closes
    float  pvE = hiT and op and not mV and iEnt == "Round number" and not dnJ and bar_index >= iMin and (zJ.d == 1 ? high <= zJ.p : low >= zJ.p) ? f_brk(zJ) : na
''')
r('    bool  pd   = sPd and timeframe.in_seconds() < 86400\n','')
r('f_put(al, rPh, pd, pdH, pdT, tR, "PDH",','f_put(al, rPh, sPd, pdH, pdT, tR, hiT ? "" : "PDH",')
r('f_put(al, rPl, pd, pdL, pdT, tR, "PDL",','f_put(al, rPl, sPd, pdL, pdT, tR, hiT ? "" : "PDL",')
cut('        if not na(wt)\n            nx  := "Breakout','        f_cell(0, 0, syminfo.ticker','''        if inS or inL
            int  dZ = inS ? -1 : 1
            bool sm = mg.size() == 0
            if not sm
                sm := mg.last().d == dZ
            float bk = f_rnd(clC, dZ, stC) + dZ * stC
            nx  := sm ? "Breakout @ " + f_px(bk) : "Next  " + f_sd(dZ) + " Major"
            nxT := sm ? nx + "\\nPrice is in the " + znT + " zone and the last Major signal is a " + f_sd(dZ) + ".\\nThe next round number for a " + f_sd(dZ) + " (step " + f_px(stC) + ")" : "Next: Major " + f_sd(dZ) + "\\nPrice is in the " + znT + " zone. Waiting for a Major " + f_sd(dZ) + " there."
            nxC := inS ? #FF5D73 : iCb
''')
r('f_cell(0, 1, not mV ? scn : wai ?','f_cell(0, 1, not na(pvE) ? "Wait MAIN " + f_sd(-zJ.d) + " " + f_px(pvE) : not mV ? scn : wai ?')
r('(not mV ? scn + "\\nLast main trade:" : wai ? "An order waits at a round number" : "MAIN " + sd + " " + str.lower(sT) + " " + gnT) + "\\n" + mTx)','not na(pvE) ? "This candle is through " + f_px(pvE) + ".\\nThe order counts when the candle closes there." + lTx : not mV ? scn + (na(ml) ? "\\n" + mTx : lTx) : wai ? "An order waits at a round number\\n" + mTx + lTx : "MAIN " + sd + " " + str.lower(sT) + " " + gnT + "\\n" + mTx)')
r('f_tm(wS) + " - " + f_tm(timenow) + "\\nLow " + f_px(rLo) + "   High " + f_px(rHi)','f_tm(wB) + " - " + f_tm(wE) + "\\nLow " + f_px(gLo) + "   High " + f_px(gHi)')
r('''        // the newest signal is a Major one: only one row, like the original
        if mg.size() > 0 and sg.size() > 0 and mg.last().b == sg.last().b
            table.clear''','''        // the newest signal is a Major one, or there is no Minor signal: only one row
        bool one = sg.size() == 0
        if not one and mg.size() > 0
            one := mg.last().b == sg.last().b
        if one
            table.clear''')
s=s.replace('// the newest signal is a Major one, or','// the newest signal is a Major one, or')
open(D,'w',encoding='utf-8').write(s)
import re;print('wt left',re.findall(r'.*\bwt\b.*',s)[:5],'lvC',s.count('lvC'),'iZn',s.count('iZn'))
