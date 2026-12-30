# v2.0 from v1.10 (a SEPARATE test file, v1.10 stays the base for later work): 10 optional settings, all OFF
R='/home/user/smc-work/';s=open(R+'Major_Minor_Signals_by_EnthraX_v1.10.txt',encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
def before(a,b): r(a,b+a)
def after(a,b): r(a,a+b)
s=s.replace('EnthraX v1.10','EnthraX v2.0')
r('range table\nindicator(','range table, 10 extra settings (section 7, all OFF)\nindicator(')
r('"MM EnthraX"','"MM v2.0"')
before('// ====================================================================================================== TYPES','''string G7 = "7. Extra features of v2.0 (all OFF at first)"
bool   xTr  = input.bool(false, "1. Trend signals", group = G7, tooltip = "Signals WITH the big trend. They are never deleted, also when they lose.\\n\\nBUY (blue diamond below the candle): price is above its close of 60, 120 and 250 days ago, and the candle closes in the top 10% of the last 50 candles. SELL (pink diamond above the candle) is the opposite.\\nA label with the text Strong = a strong trend signal (setting 2).\\n\\nEntry: open of the next candle. Stop: low (SELL: high) of the last 100 candles.\\n\\nCharts below 15m show the 15m signals. Charts above 4h: no signals.\\n\\nTested only on GOLD 15m, 2005 to 2026: 1R 57%, 2R 40%, 3R 32%. In 2026 they were no better than the arrows. On currencies and silver nothing was left after costs.")
bool   xSt  = input.bool(false, "2. Only strong trend signals", group = G7, tooltip = "Shows only the best trend signals (works alone or with setting 1). They also need:\\n- Year: a move of at least 0.8 normal years against the close of 250 days ago\\n- Calm: the days of the last 14 days are smaller than those of the last 250 days\\n- Place: price is on average in the top 13% (SELL: bottom 13%) of 8 ranges from today to 200 days\\n\\nGold 15m, 2005 to 2026: 1R 67%, 2R 55%, 3R 46%, about 34 signals a year. There was NONE in 2026.")
bool   xTl  = input.bool(false, "3. Trend signal: entry, SL, 1R, 2R and 3R lines", group = G7, tooltip = "For the last trend signal (the last strong one when setting 2 is ON).\\n\\nExample: BUY 4000, SL 3980 = the risk is 20. 1R = 4020, 2R = 4040, 3R = 4060.\\n\\nThe lines go away 20 candles after the stop or 3R was reached.")
bool   xTb  = input.bool(false, "4. Trend rows in the table", group = G7, tooltip = "The five checks of the last closed candle with yes / no, and what is missing for a strong signal.")
bool   xTa  = input.bool(false, "5. Trend signal alert", group = G7, tooltip = "Create one alert: Condition = this indicator, 'Any alert() function call'. It is sent when the next candle opens. With setting 2 ON only for strong signals.")
bool   xMr  = input.bool(false, "6. Main trade: 1R, 2R and 3R lines", group = G7, tooltip = "Closer targets for the trade on the chart (MAIN or CONT, also for a planned one).\\n\\nExample: entry 3550, SL 3540 = the risk is 10. 1R = 3560, 2R = 3570, 3R = 3580.")
bool   xMc  = input.bool(false, "7. Scoreboard: main trades", group = G7, tooltip = "Table row: all MAIN trades since the first candle of the chart and how many reached 1R, 2R and 3R before the stop. Losers are counted. CONT trades are not counted.\\n\\nThe normal target of the trade does not matter here. In the candle of the entry only the stop counts. Stop and target in one candle = stop.")
bool   xOp  = input.bool(false, "8. Arrow on the open candle", group = G7, tooltip = "Shows a new arrow already while the candle is open (pale arrow). It can disappear again until the candle closes. Alerts and trades still wait for the close.")
bool   xBo  = input.bool(false, "9. Text when SL and TP were both touched", group = G7, tooltip = "One candle can touch the SL and the TP. Nobody can see in that candle which one came first, so it is counted as SL. ON: the hover text of the last trade says so.")
bool   xAc  = input.bool(false, "10. Scoreboard: all arrows", group = G7, tooltip = "Table row: all Major and Minor arrows since the first candle of the chart, also the removed ones, and how many reached 1R, 2R and 3R before the stop.\\n\\nEntry: open of the next candle. Stop: the swing price of the arrow. Stop and target in one candle = stop.")

''')
after('''    float sp                // price of its star
''','''    bool  bt = false        // stop and target were both touched in the last candle
''')
before('// ====================================================================================================== VALUES (every candle)','''type Rt                     // one trade that is followed to 1R, 2R, 3R or its stop
    int   d
    float en                // na = it starts at the open of the next candle
    float sl
    int   k  = 0            // 1R, 2R, 3R reached so far
    bool  x  = false        // stopped
    int   b                 // finished in this candle (number)

type Rc                     // a scoreboard
    int   n  = 0            // trades
    int   r1 = 0            // reached 1R, 2R, 3R before the stop
    int   r2 = 0
    int   r3 = 0
    int   s1 = 0            // stopped before 1R, 2R, 3R
    int   s2 = 0
    int   s3 = 0
    array<Rt> q             // the trades that still run

type Tg                     // one trend signal
    int   d
    bool  st                // strong
    int   t                 // time of the entry candle
    Rt    r

''')
# ---- trend values
before('// ====================================================================================================== FUNCTIONS','''// trend signals: 15m candles on charts below 15m, else the candles of the chart. Not above 4h
bool   tAny = xTr or xSt or xTl or xTb or xTa
bool   tOk  = tAny and tfS <= 14400
string sTf  = tOk and tfS < 900 ? "15" : timeframe.period
string sDf  = tOk ? "1D" : timeframe.period

// the last closed candle: time, close, high / low of 50 and 100 candles, of its day and of its week so far
f_tc() =>
    var float dh = na
    var float dl = na
    var float wh = na
    var float wl = na
    bool  nd = timeframe.change("1D")
    bool  nw = timeframe.change("1W")
    dh := nd ? high : na(dh) ? na : math.max(dh, high)       // na = the start of the first day / week is not on the chart
    dl := nd ? low : na(dl) ? na : math.min(dl, low)
    wh := nw ? high : na(wh) ? na : math.max(wh, high)
    wl := nw ? low : na(wl) ? na : math.min(wl, low)
    float a1 = ta.highest(high, 50)
    float a2 = ta.lowest(low, 50)
    float a3 = ta.highest(high, 100)
    float a4 = ta.lowest(low, 100)
    float a5 = dh
    float a6 = dl
    float a7 = wh
    float a8 = wl
    [time[1], close[1], a1[1], a2[1], a3[1], a4[1], a5[1], a6[1], a7[1], a8[1]]

// the closed days: close of 60, 120, 250 days ago, normal daily move, calm, high / low of 1, 10, 20, 50, 100, 200 days
f_dd() =>
    float b1 = 1.2533 * ta.sma(math.abs(math.log(close / close[1])), 60)
    float tp = 100 * ta.tr(true) / close
    float c1 = ta.sma(tp, 14)
    float c2 = ta.sma(tp, 250)
    float b2 = c1 / c2
    float h1 = ta.highest(high, 10)
    float l1 = ta.lowest(low, 10)
    float h2 = ta.highest(high, 20)
    float l2 = ta.lowest(low, 20)
    float h3 = ta.highest(high, 50)
    float l3 = ta.lowest(low, 50)
    float h4 = ta.highest(high, 100)
    float l4 = ta.lowest(low, 100)
    float h5 = ta.highest(high, 200)
    float l5 = ta.lowest(low, 200)
    [close[60], close[120], close[250], b1[1], b2[1], high[1], low[1], h1[1], l1[1], h2[1], l2[1], h3[1], l3[1], h4[1], l4[1], h5[1], l5[1]]

[cT, cC, c5h, c5l, cSh, cSl, cDh, cDl, cWh, cWl] = request.security(syminfo.tickerid, sTf, f_tc(), lookahead = barmerge.lookahead_on)
[k60, k12, k25, kS, kCa, kAh, kAl, kBh, kBl, kCh, kCl, kDh, kDl, kEh, kEl, kFh, kFl] = request.security(syminfo.tickerid, sDf, f_dd(), lookahead = barmerge.lookahead_on)

''')
# ---- trend signals + scoreboards
before('''if coD != 0
    mt  := Trd.new(''','''// ---- extra features: scoreboards
var Rc rcT = Rc.new(q = array.new<Rt>())         // trend signals
var Rc rcM = Rc.new(q = array.new<Rt>())         // main trades
var Rc rcA = Rc.new(q = array.new<Rt>())         // all arrows

// this closed candle for every running trade of a scoreboard: the stop first, then 1R, 2R, 3R
f_run(Rc c) =>
    if c.q.size() > 0
        for i = c.q.size() - 1 to 0
            Rt q = c.q.get(i)
            if na(q.en)
                q.en := open
                c.n  += q.d * (q.en - q.sl) > 0 ? 1 : 0
            float rk = q.d * (q.en - q.sl)
            if not (rk > 0)
                c.q.remove(i)
            else if q.d * ((q.d == 1 ? low : high) - q.sl) <= 0
                q.x  := true
                q.b  := bar_index
                c.s1 += q.k < 1 ? 1 : 0
                c.s2 += q.k < 2 ? 1 : 0
                c.s3 += 1
                c.q.remove(i)
            else
                float g = q.d * ((q.d == 1 ? high : low) - q.en) / rk + 0.000000001
                int   k = math.max(q.k, g >= 3 ? 3 : g >= 2 ? 2 : g >= 1 ? 1 : 0)
                c.r1 += q.k < 1 and k >= 1 ? 1 : 0
                c.r2 += q.k < 2 and k >= 2 ? 1 : 0
                c.r3 += k == 3 ? 1 : 0
                q.k  := k
                if k == 3
                    q.b := bar_index
                    c.q.remove(i)
    c.n

// a main trade starts in this candle (z = its stop was reached in the same candle)
f_new(int d, float en, float sl, bool z) =>
    rcM.n += 1
    if z
        rcM.s1 += 1
        rcM.s2 += 1
        rcM.s3 += 1
    else
        rcM.q.push(Rt.new(d, en, sl))
    rcM.n

f_pc(int a, int b) => a + b == 0 ? "--" : str.tostring(100 * a / (a + b), "0") + "%"
f_sc(string nm, Rc c) => nm + " " + str.tostring(c.n) + "   1R " + f_pc(c.r1, c.s1) + "  2R " + f_pc(c.r2, c.s2) + "  3R " + f_pc(c.r3, c.s3)
f_sx(Rc c) => "1R: " + str.tostring(c.r1) + " reached, " + str.tostring(c.s1) + " stopped before\\n2R: " + str.tostring(c.r2) + " reached, " + str.tostring(c.s2) + " stopped before\\n3R: " + str.tostring(c.r3) + " reached, " + str.tostring(c.s3) + " stopped before\\nNo costs. To earn money before costs: more than 50% at 1R, 33% at 2R or 25% at 3R"

// ---- extra features: trend signals (decided when the next candle opens = the entry)
var array<Tg>    tg  = array.new<Tg>()
var array<label> tLb = array.new<label>()
var int   tI  = 0                                // signal candles so far
var bool  tB0 = true                             // BUY / SELL state of the candle before
var bool  tS0 = true
var int   tBk = na                               // candle of the last BUY / SELL signal
var int   tSk = na
var bool  vOk = false                            // the last closed candle: enough days, direction, place in 50 candles, year move, calm, place in 8 ranges
var int   vD  = 0
var float vP  = 0
var float vM  = 0
var float vC  = 0
var float vS  = 0

// place of the price x in a range: -0.5 = low, +0.5 = high
f_pl(float x, float h, float l) => h > l ? math.max(-0.5, math.min(0.5, (x - l) / (h - l) - 0.5)) : 0.0

if tOk and not na(cT[1]) and cT != cT[1]
    tI  += 1
    vOk := not na(k25[1]) and not na(kCa[1]) and not na(kS[1]) and not na(cSh) and not na(cDh) and not na(cWh)
    vD  := not vOk ? 0 : cC > k60[1] and cC > k12[1] and cC > k25[1] ? 1 : cC < k60[1] and cC < k12[1] and cC < k25[1] ? -1 : 0
    vP  := vOk ? f_pl(cC, c5h, c5l) : 0
    vM  := vOk ? math.log(cC / k25[1]) / (kS[1] * math.sqrt(250)) : 0
    vC  := vOk ? kCa[1] : 0
    vS  := vOk ? (f_pl(cC, cDh, cDl) + f_pl(cC, kAh[1], kAl[1]) + f_pl(cC, cWh, cWl) + f_pl(cC, kBh[1], kBl[1]) + f_pl(cC, kCh[1], kCl[1]) + f_pl(cC, kDh[1], kDl[1]) + f_pl(cC, kEh[1], kEl[1]) + f_pl(cC, kFh[1], kFl[1])) / 8 : 0
    bool bB = vD == 1 and vP >= 0.4 - 0.000000001
    bool bS = vD == -1 and vP <= -0.4 + 0.000000001
    int  nS = bB and not tB0 and (na(tBk) or tI - tBk >= 16) ? 1 : bS and not tS0 and (na(tSk) or tI - tSk >= 16) ? -1 : 0
    tB0 := not vOk or bB
    tS0 := not vOk or bS
    if nS == 1
        tBk := tI
    if nS == -1
        tSk := tI
    bool sg1 = math.abs(vM) >= 0.8 and vC < 1 and nS * vS >= 0.37
    if nS != 0 and (sg1 or not xSt)
        Rt    q  = Rt.new(nS, open, nS == 1 ? cSl : cSh)
        float rk = nS * (q.en - q.sl)
        if rk > 0
            rcT.n += 1
            rcT.q.push(q)
        tg.push(Tg.new(nS, sg1, time, q))
        if tg.size() > 60
            tg.shift()
        string tT = (sg1 ? "Strong trend " : "Trend ") + f_sd(nS)
        if xTr or xSt
            string tH = tT + " (" + (tfS < 900 ? "15m candle " : "candle ") + f_tm(cT) + ")\\nEntry " + f_px(q.en) + "   SL " + f_px(q.sl) + "\\n1R " + f_px(q.en + nS * rk) + "   2R " + f_px(q.en + nS * rk * 2) + "   3R " + f_px(q.en + nS * rk * 3) + "\\nYear " + str.tostring(vM, "0.00") + "   Calm " + str.tostring(vC, "0.00") + "   Place " + str.tostring((vS + 0.5) * 100, "0") + "%"
            color  tC1 = nS == 1 ? #3DB8FF : #FF6BD6
            tLb.push(label.new(time[1], nS == 1 ? low[1] : high[1], sg1 ? "Strong" : "", xloc = xloc.bar_time, yloc = nS == 1 ? yloc.belowbar : yloc.abovebar, color = tC1, style = not sg1 ? label.style_diamond : nS == 1 ? label.style_label_up : label.style_label_down, textcolor = #050D1F, size = sg1 ? size.small : size.tiny, tooltip = tH))
            if tLb.size() > math.max(10, math.min(60, 480 - iKeep * (sBad ? 3 : 2)))
                label.delete(tLb.shift())
        if xTa
            alert(str.upper(tT) + " " + syminfo.ticker + " " + (tfS < 900 ? "M15" : tfT) + " | entry " + f_px(q.en) + " | SL " + f_px(q.sl) + " | 1R " + f_px(q.en + nS * rk) + " | 2R " + f_px(q.en + nS * rk * 2) + " | 3R " + f_px(q.en + nS * rk * 3), alert.freq_once_per_bar)

if barstate.isconfirmed
    if tOk
        f_run(rcT)
    if xMc
        f_run(rcM)
    if xAc
        f_run(rcA)

''')
after('''        zN.ok := true
''','''        if xAc
            rcA.q.push(Rt.new(-zN.d, na, zN.p))
''')
after('''            xg.push(f_sig(zJ))
''','''            if xAc
                rcA.q.push(Rt.new(-zJ.d, na, zJ.p))
''')
after('''        if mt.st == 1
            mt.st := sH ? 3 : tH ? 2 : 1
''','''            mt.bt := sH and tH
''')
after('''            mt.un := tH
''','''            mt.bt := sH and tH
            if xMc
                f_new(mt.d, mt.en, mt.sl, sH)
''')
after('''                nw.sp := rn ? suP : zJ.p
''','''                if xMc and not rn
                    f_new(nw.d, nw.en, nw.sl, false)
''')
# ---- arrow on the open candle: md 0 = closed, 1 = Minor, 2 = Major of the open candle
r('f_draw(Sig s, bool ok, bool tm) =>','f_draw(Sig s, bool ok, bool tm, int md) =>')
r('    bool   m  = ok and (mj.includes(s.sb) or s.sb == zJ.b)','    bool   m  = md == 2 or (md == 0 and ok and (mj.includes(s.sb) or s.sb == zJ.b))')
r('    color  cS = iCmp ? (up ? iCmB : iCmS) : up ? iCb : iCs\n','    color  c0 = iCmp ? (up ? iCmB : iCmS) : up ? iCb : iCs\n    color  cS = md > 0 ? color.new(c0, 50) : c0\n')
r('(not ok ? "REMOVED: price broke the swing" :','(md > 0 ? "THE CANDLE IS STILL OPEN: this arrow can disappear" : not ok ? "REMOVED: price broke the swing" :')
r('    if ok and sBlu and cBar\n','    if ok and sBlu and cBar and md == 0\n')
r('    if ok and sDot\n','    if ok and sDot and md == 0\n')
r('f_draw(s, false, false)','f_draw(s, false, false, 0)');r('f_draw(s, true, sg.size() - k <= 30)','f_draw(s, true, sg.size() - k <= 30, 0)');r('f_draw(s, true, true)','f_draw(s, true, true, 0)')
# ---- lines
after('var box bTp = box.new(','')
before('// set one line; the texts that are shown go into the list a','''var array<Row> xMw = array.new<Row>()            // main trade: 1R, 2R, 3R
var array<Row> xTw = array.new<Row>()            // trend signal: entry, SL, 1R, 2R, 3R
if barstate.isfirst
    if xMr
        for i = 1 to 3
            xMw.push(f_row(#9AE6B4, #9AE6B4, line.style_dotted, 1))
    if xTl
        xTw.push(f_row(#3DB8FF, #3DB8FF, line.style_solid, 1))
        xTw.push(f_row(#FF9A6B, #FF9A6B, line.style_dashed, 1))
        for i = 1 to 3
            xTw.push(f_row(#3DB8FF, #3DB8FF, line.style_dotted, 1))

''')
after('''    f_put(al, rEn, lnT, m0.en, t0, tR, (arm ? "ARM " : wai ? "WAIT " : "") + sd + " " + f_px(m0.en), mTx)
''','''    if xMw.size() > 0
        for [i, w] in xMw
            float p = m0.en + (m0.en - m0.sl) * (i + 1)
            f_put(al, w, lnT, p, t0, tR, str.tostring(i + 1) + "R " + f_px(p), str.tostring(i + 1) + "R = " + str.tostring(i + 1) + " x the risk\\nEntry " + f_px(m0.en) + "   SL " + f_px(m0.sl))
    if xTw.size() > 0
        Tg    q  = tg.size() > 0 ? tg.last() : Tg.new(1, false, na, Rt.new(1, close, close))
        Rt    u  = q.r
        float rk = u.d * (u.en - u.sl)
        bool  fn = not na(u.b)
        bool  ux = u.x or (op and not fn and u.d * ((u.d == 1 ? low : high) - u.sl) <= 0)
        float ug = op and not fn and not ux and rk > 0 ? u.d * ((u.d == 1 ? high : low) - u.en) / rk + 0.000000001 : 0.0
        bool  on = tg.size() > 0 and rk > 0 and (not fn or bar_index - nz(u.b) <= 20)
        string tN = (q.st ? "Strong " : "Trend ") + f_sd(u.d)
        string tH = tN + "   entry " + f_tm(nz(q.t)) + "\\nEntry " + f_px(u.en) + "   SL " + f_px(u.sl) + (ux ? "\\nThe stop was reached" : fn ? "\\n3R was reached" : "\\nThe trade runs")
        for [i, w] in xTw
            int    j = i - 1
            float  p = i == 0 ? u.en : i == 1 ? u.sl : u.en + u.d * rk * j
            string x = i == 0 ? tN + " " : i == 1 ? "Trend SL " : "Trend " + str.tostring(j) + "R "
            bool   z = i == 1 ? ux : i > 1 and (u.k >= j or ug >= j)
            f_put(al, w, on, p, q.t, tR, x + f_px(p) + (z ? " hit" : ""), tH)
''')
# ---- table
r('position.bottom_right, 3, 7)','position.bottom_right, 3, 15)')
r('f_cell(2, r, str.tostring(nC - s.b) + " bars"','f_cell(2, r, str.tostring(math.max(nC - s.b, 0)) + " bars"')
r('"BO confirmation " + f_tm(s.t))','"BO confirmation " + f_tm(s.t) + (s.b > nC ? "\\nThe candle is still open: this arrow can disappear" : ""))')
after('''            table.merge_cells(tb, 0, 6, 2, 6)
''','''        if xTb
            table.merge_cells(tb, 0, 7, 2, 7)
        if xMc
            table.merge_cells(tb, 0, 13, 2, 13)
        if xAc
            table.merge_cells(tb, 0, 14, 2, 14)
''')
before('if barstate.isfirst\n    if sTbl\n','''// one check of the trend rows
f_chk(int r, string nm, string v, int ok, string tip) =>
    f_cell(0, r, nm, #C2C5CD, #0B0B0F, text.align_left, tip)
    f_cell(1, r, v, #C2C5CD, #0B0B0F, text.align_center, tip)
    f_cell(2, r, ok < 0 ? "--" : ok == 1 ? "yes" : "no", ok == 1 ? #26E3B0 : ok == 0 ? #FF5D73 : #C2C5CD, #0B0B0F, text.align_center, tip)
    r

''')
r('(trS == 2 and (trL.un or fil) ?','(xBo and trS == 3 and (trL.bt or (sN == 3 and sHt and tHt)) ? "\\nSL and TP were both touched in one candle, the order is unknown: counted as SL" : "") + (trS == 2 and (trL.un or fil) ?')
before('    // table\n    if sTbl\n','''    // arrow on the open candle
    array<Sig> qN = sg
    array<Sig> qJ = mg
    if xOp and op
        Zz oN = zN.copy()
        Zz oJ = zJ.copy()
        f_zz(oN, high >= hiN, low <= loN)
        if bar_index >= iMaj - 1
            f_zz(oJ, high >= hiJ, low <= loJ)
        bool gN = f_go(oN)
        bool gJ = f_go(oJ)
        if gN or gJ
            f_draw(f_sig(gJ ? oJ : oN), true, true, gJ ? 2 : 1)
        if gN
            qN := sg.copy()
            qN.push(f_sig(oN))
        if gJ
            qJ := mg.copy()
            qJ.push(f_sig(oJ))
''')
r('f_last(4, "Major", mg,','f_last(4, "Major", qJ,');r('f_last(5, "Minor", sg, cnt)','f_last(5, "Minor", qN, cnt)')
r('''        bool one = sg.size() == 0
        if not one and mg.size() > 0
            one := mg.last().b == sg.last().b
''','''        bool one = qN.size() == 0
        if not one and qJ.size() > 0
            one := qJ.last().b == qN.last().b
''')
s=s.rstrip('\n')+'''
        // extra features: the five checks of the last closed candle, the scoreboards
        if xTb
            int    dr = vD != 0 ? vD : vM >= 0 ? 1 : -1
            bool   c2 = dr * vP >= 0.4 - 0.000000001
            bool   c3 = dr * vM >= 0.8
            bool   c4 = vC < 1
            bool   c5 = dr * vS >= 0.37
            string ms = (vD == 0 ? " Trend" : "") + (c2 ? "" : " Timing") + (c3 ? "" : " Year") + (c4 ? "" : " Calm") + (c5 ? "" : " Place")
            string sW = str.upper(f_sd(dr))
            string h0 = not tOk ? "Trend: only up to the 4h chart" : not vOk ? "Trend: not enough candles or days" : ms == "" ? "All 5 for a strong " + sW : "No strong " + sW + ". Missing:" + ms
            string h1 = "The last closed " + (tfS < 900 ? "15m " : "") + "candle. A signal comes in the first candle with Trend + Timing (at least 16 candles after the one before), it is strong when all 5 are yes.\\nTested only on gold.\\n\\n" + (xSt ? "Strong trend signals" : "Trend signals") + " on this chart: " + str.tostring(rcT.n) + "\\n" + f_sx(rcT)
            int    na0 = tOk and vOk ? 0 : -1
            f_cell(0, 7, h0, tOk and vOk and ms == "" ? #26E3B0 : #3DB8FF, #1B1D24, text.align_left, h1)
            f_chk(8, "Trend", na0 < 0 ? "--" : vD == 1 ? "UP" : vD == -1 ? "DOWN" : "mixed", na0 < 0 ? -1 : vD != 0 ? 1 : 0, "Price against its close of 60, 120 and 250 days ago: all three must point the same way")
            f_chk(9, "Timing", na0 < 0 ? "--" : str.tostring((vP + 0.5) * 100, "0") + "%", na0 < 0 ? -1 : c2 ? 1 : 0, "Place of the close in the last 50 candles (0% = low, 100% = high)\\nBUY: at least 90%. SELL: at most 10%")
            f_chk(10, "Year", na0 < 0 ? "--" : str.tostring(vM, "0.00"), na0 < 0 ? -1 : c3 ? 1 : 0, "Move since the close of 250 days ago, 1.00 = a normal year\\nBUY: at least +0.80. SELL: at most -0.80")
            f_chk(11, "Calm", na0 < 0 ? "--" : str.tostring(vC, "0.00"), na0 < 0 ? -1 : c4 ? 1 : 0, "Size of the last 14 days against the last 250 days: must be below 1.00")
            f_chk(12, "Place", na0 < 0 ? "--" : str.tostring((vS + 0.5) * 100, "0") + "%", na0 < 0 ? -1 : c5 ? 1 : 0, "Average place in 8 ranges: today, yesterday, this week, the last 10, 20, 50, 100 and 200 days\\nBUY: at least 87%. SELL: at most 13%")
        if xMc
            f_cell(0, 13, f_sc("MAIN", rcM), #C2C5CD, #111015, text.align_left, "MAIN trades since " + f_tm(tAll) + ", " + str.tostring(rcM.q.size()) + " still followed\\n" + f_sx(rcM))
        if xAc
            f_cell(0, 14, f_sc("Arrows", rcA), #C2C5CD, #111015, text.align_left, "All Major and Minor arrows since " + f_tm(tAll) + ", also the removed ones, " + str.tostring(rcA.q.size()) + " still followed\\n" + f_sx(rcA))
'''
open(R+'Major_Minor_Signals_by_EnthraX_v2.0.txt','w',encoding='utf-8').write(s);print(s.count('\n'),'lines',s.count('= input.'),'inputs',[x for x in('v1.10',) if x in s])
