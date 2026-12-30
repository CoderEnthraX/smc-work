# v2.1 from v2.0 (still the SEPARATE test line): main switch, trend / strong apart, every chart its own signals, early warning, arrows only with the trend
import re
R='/home/user/smc-work/';s=open(R+'Major_Minor_Signals_by_EnthraX_v2.0.txt',encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
def cut(a,b,new):                            # from a up to (not including) b
    global s
    assert s.count(a)==1,(s.count(a),a);i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
def tit(v,new):                              # new title of an input
    global s
    s,n=re.subn(r'(\n(?:bool|int|float)\s+'+v+r'\s*=\s*input\.\w+\([^,]+, )"[^"]*"',lambda m:m[1]+'"'+new+'"',s);assert n==1,v
s=s.replace('EnthraX v2.0','EnthraX v2.1');r('"MM v2.0"','"MM v2.1"');r('10 extra settings (section 7, all OFF)','switches for main system / trend / strong signals (top), extra features (section 7, all OFF)')
# ---- the three switches on top
cut('bool   xTr  = input','bool   xTl  = input','')
r('string G1 = "1. Signals"\n','''string G0 = "0. WHICH SIGNALS TO SHOW"
bool   xSys = input.bool(true, "Main system (arrows, stars, main trade)", group = G0, tooltip = "ON: the indicator works as always.\\n\\nOFF: everything of the main system goes away: arrows, dots, stars, blue candles, Major High / Low, PDH / PDL, the main trade with its lines, its table rows and its alerts. Only what you tick below stays.\\n\\nThe three switches work on their own. Example: main system OFF, trend OFF, strong ON = only the strong signals.")
bool   xTr  = input.bool(false, "Trend signals", group = G0, tooltip = "Signals WITH the big trend, made from the candles of YOUR chart: on 1m the 1m signals, on 5m the 5m signals, on 1h the 1h signals. They are never deleted, also when they lose.\\n\\nBUY (blue diamond below the candle): price is above its close of 60, 120 and 250 days ago, and the candle closes in the top 10% of the last 50 candles. SELL (pink diamond above the candle) is the opposite. At least 16 candles after the one before.\\nThe strong ones are not shown here, they have their own switch.\\n\\nEntry: open of the next candle. Stop: low (SELL: high) of the last 100 candles.\\n\\nTested only on GOLD, reached 1R / 2R / 3R:\\n1m 52 / 37 / 29%\\n3m 54 / 39 / 32%\\n5m 56 / 41 / 34% (1m to 5m: only 2022 to 2026, very good years)\\n15m 57 / 40 / 32% (2005 to 2026)")
bool   xSt  = input.bool(false, "Strong trend signals", group = G0, tooltip = "The best trend signals (label with the text Strong), also from the candles of YOUR chart. They also need:\\n- Year: a move of at least 0.8 normal years against the close of 250 days ago\\n- Calm: the days of the last 14 days are smaller than those of the last 250 days\\n- Place: price is on average in the top 13% (SELL: bottom 13%) of 8 ranges from today to 200 days\\n\\nTested only on GOLD, reached 1R / 2R / 3R:\\n1m 57 / 43 / 36%\\n3m 62 / 50 / 42%\\n5m 65 / 53 / 47% (1m to 5m: only 2022 to 2026, very good years)\\n15m 67 / 55 / 46% (2005 to 2026)\\n\\nThey come in groups. In 2026 there was NONE on gold: an empty chart is normal then.")

string G1 = "1. Signals"
''')
r('string G7 = "7. Extra features of v2.0 (all OFF at first)"','string G7 = "7. Extra features (all OFF at first)"')
for v,t in(('xTl','1. Trend / strong signal: entry, SL, 1R, 2R and 3R lines'),('xTb','2. Trend rows in the table'),('xTa','3. Alert for trend / strong signals and early warnings'),('xMr','4. Main trade: 1R, 2R and 3R lines'),('xMc','5. Scoreboard: main trades'),('xOp','6. Arrow on the open candle'),('xBo','7. Text when SL and TP were both touched'),('xAc','8. Scoreboard: all arrows')):tit(v,t)
r('For the last trend signal (the last strong one when setting 2 is ON).','For the last signal of the kind you ticked at the top (trend, strong or both).')
r("It is sent when the next candle opens. With setting 2 ON only for strong signals.","Trend / strong signals: sent when the next candle opens, only the kinds you ticked at the top. Early warnings: sent when the candle closes.")
r('\n\n// ====================================================================================================== TYPES','''
bool   xEw  = input.bool(false, "9. Early warning at the swing candle (yellow dot)", group = G7, tooltip = "A dot at the close of a strong rejection candle:\\n- it makes a new swing low (high) of the Minor swing\\n- it is big: more than 1.5 x ATR\\n- it closes in the best 30%: near its high after a new low, near its low after a new high\\n\\nExample: ATR 4, new low 3990, high 3998 = size 8. It closes at 3997 -> BUY warning, SL 3990.\\n\\nIt comes earlier than the arrow, but it is NOT more accurate. Gold 15m, 2005 to 2026: 50 / 34 / 26% reached 1R / 2R / 3R. It is never moved or removed, also when it loses. Works also when the main system is OFF.")
bool   xEt  = input.bool(false, "10. Early warning: only with the big trend", group = G7, tooltip = "Only warnings in the direction of the big trend (price against its close of 60, 120 and 250 days ago). In the test on gold 15m this did not make them better: 49 / 33 / 25%.")
bool   xAf  = input.bool(false, "11. Arrows: only with the big trend", group = G7, tooltip = "Hides the arrows (with their dots, stars, blue candles and alerts) that go against the big trend or have no clear trend. The main trade and the table do not change.\\n\\nGold 15m, 2005 to 2026, all Minor arrows, 1R / 2R / 3R:\\nwith the trend 52 / 36 / 28%\\nagainst the trend 48 / 32 / 24%\\nA small help, and some years still lose.\\n\\nThe scoreboard of the arrows then counts only these arrows.")

// ====================================================================================================== TYPES''')
# ---- the main switch
for v in 'sArr sBlu sDot sTrd sMaj sPd sBad sCnt aMin aMaj aBad xMr xMc xOp xAc'.split():
    s,n=re.subn(r'(\nbool\s+'+v+r'\s*=\s*)(input\.bool\(.*\))\n',lambda m:m[1]+m[2]+' and xSys\n',s);assert n==1,v
# ---- types
r('''    float sp

type Trd ''','''    float sp
    bool  w = false         // goes with the big trend

type Trd ''')
r('''    int   t                 // time of the entry candle
    Rt    r
''','''    int   t                 // time of the entry candle
    Rt    r
    int   b                 // number of the entry candle
''')
# ---- values: the candles of the chart
cut('// trend signals: 15m candles on charts','// the last closed candle: time','''// trend signals: always the candles of the chart, the big trend from the daily candles
bool   tOk  = xTr or xSt or xTl or xTb or xTa or xAf or (xEw and xEt)
bool   shS  = xSt or not xTr                                         // strong signals are shown (lines or rows without a tick at the top: both kinds)
bool   shT  = xTr or not xSt                                         // normal trend signals are shown
string sDf  = tOk ? "1D" : timeframe.period

''')
r('of 50 and 100 candles, of its day and of its week so far','of 50 and 100 candles and of its day so far')
r('    var float wh = na\n    var float wl = na\n    bool  nd = timeframe.change("1D")\n    bool  nw = timeframe.change("1W")\n','    bool  nd = timeframe.change("1D")\n')
r('// na = the start of the first day / week is not on the chart','// na = the start of the first day is not on the chart')
r('    wh := nw ? high : na(wh) ? na : math.max(wh, high)\n    wl := nw ? low : na(wl) ? na : math.min(wl, low)\n','')
r('    float a7 = wh\n    float a8 = wl\n','');r('a5[1], a6[1], a7[1], a8[1]]','a5[1], a6[1]]')
r('// the closed days: close of 60','''// weekly and monthly charts: the value at the start of the candle stays for the whole candle
f_fz(float x, bool u) =>
    var float v = na
    v := u ? x : v
    v

// the closed days: close of 60''')
r('high / low of 1, 10, 20, 50, 100, 200 days\nf_dd() =>\n','''high / low of 1, 10, 20, 50, 100, 200 days and of this week before today
f_dd() =>
    string mp = timeframe.main_period
    bool   u  = timeframe.change(timeframe.in_seconds(mp) >= 604800 ? mp : "1D")
    bool   nw = timeframe.change("1W")
    var float wh = na
    var float wl = na
    wh := nw ? high : math.max(nz(wh, high), high)
    wl := nw ? low : math.min(nz(wl, low), low)
    float w1 = wh
    float w2 = wl
    float w3 = w1[1]
    float w4 = w2[1]
''')
old='[close[60], close[120], close[250], b1[1], b2[1], high[1], low[1], h1[1], l1[1], h2[1], l2[1], h3[1], l3[1], h4[1], l4[1], h5[1], l5[1]]'
r(old,'['+', '.join('f_fz(%s, u)'%x for x in old[1:-1].split(', '))+', f_fz(nw ? na : w3, u), f_fz(nw ? na : w4, u)]')
r('[cT, cC, c5h, c5l, cSh, cSl, cDh, cDl, cWh, cWl] = request.security(syminfo.tickerid, sTf, f_tc(), lookahead = barmerge.lookahead_on)','[cT, cC, c5h, c5l, cSh, cSl, cDh, cDl] = f_tc()')
r('kFh, kFl] = request','kFh, kFl, kWh, kWl] = request')
r('sDf, f_dd(), lookahead = barmerge.lookahead_on)\n','''sDf, f_dd(), lookahead = barmerge.lookahead_on)
float cWh = math.max(cDh, nz(kWh[1], cDh))                           // this week so far: the days before + today
float cWl = math.min(cDl, nz(kWl[1], cDl))
int   tNw = na(k25) or not tOk ? 0 : close > k60 and close > k12 and close > k25 ? 1 : close < k60 and close < k12 and close < k25 ? -1 : 0      // big trend at the close of this candle
int   kp  = xAf ? math.min(iKeep * 4, 150) : iKeep                   // signals kept (with setting 11 many of them are hidden)
''')
for a,n in(('bad.size() > iKeep',1),('sg.size() > iKeep',1),('sg.size() < iKeep',1)):r(a,a.replace('iKeep','kp'),n)
r('z.b, z.t, z.p)\n','z.b, z.t, z.p, -z.d == tNw)\n')
# ---- trend signals
r('var Rc rcT = Rc.new(q = array.new<Rt>())         // trend signals\n','var Rc rcT = Rc.new(q = array.new<Rt>())         // trend signals\nvar Rc rcS = Rc.new(q = array.new<Rt>())         // strong trend signals\n')
r('var array<label> tLb = array.new<label>()\n','var array<label> tLb = array.new<label>()\nvar array<label> eLb = array.new<label>()        // early warnings\nint lbF = 470 - kp * (sBad ? 3 : 2)              // labels that are free for them\n')
r('    if nS != 0 and (sg1 or not xSt)\n','    if nS != 0 and (sg1 ? shS : shT)\n')
r('''            rcT.n += 1
            rcT.q.push(q)
        tg.push(Tg.new(nS, sg1, time, q))''','''            Rc c = sg1 ? rcS : rcT
            c.n += 1
            c.q.push(q)
        tg.push(Tg.new(nS, sg1, time, q, bar_index))''')
r('" (" + (tfS < 900 ? "15m candle " : "candle ") + f_tm(cT)','" (" + tfT + " candle " + f_tm(cT)')
r('math.max(10, math.min(60, 480 - iKeep * (sBad ? 3 : 2)))','math.max(10, math.min(60, lbF - 10))')
r('(tfS < 900 ? "M15" : tfT) + " | entry','tfT + " | entry')
r('        f_run(rcT)\n','        f_run(rcT)\n        f_run(rcS)\n')
# ---- early warning (never moved or removed)
r('''    rHi := wH
    rLo := wL
    // price broke''','''    rHi := wH
    rLo := wL
    // early warning: a big rejection candle at a new swing price
    if xEw and eN > 0 and high > low
        int   eD = -zN.d
        float eR = high - low
        if eR > 1.5 * atrP and (eD == 1 ? close - low : high - close) >= 0.7 * eR - syminfo.mintick * 0.001 and (not xEt or tNw == eD)
            float eS = zN.p
            float eK = eD * (close - eS)
            string eT = "Early warning " + f_sd(eD) + (eJ > 0 and zJ.d == zN.d ? " (Major swing)" : " (Minor swing)")
            eLb.push(label.new(time, eS, "", xloc = xloc.bar_time, yloc = eD == 1 ? yloc.belowbar : yloc.abovebar, color = #FFD54F, style = label.style_circle, size = size.tiny, tooltip = eT + "\\n" + f_tm(time) + "\\nThe swing is not confirmed yet\\nClose " + f_px(close) + "   SL " + f_px(eS) + "\\n1R " + f_px(close + eD * eK) + "   2R " + f_px(close + eD * eK * 2) + "   3R " + f_px(close + eD * eK * 3)))
            if eLb.size() > math.max(10, math.min(40, lbF - 70))
                label.delete(eLb.shift())
            if xTa
                alert(str.upper(eT) + " " + who + " | close " + f_px(close) + " | SL " + f_px(eS), alert.freq_once_per_bar_close)
    // price broke''')
# ---- arrows only with the trend
r('''        if xAc
            rcA.q.push(Rt.new(-zN.d''','''        if xAc and (not xAf or tNw == -zN.d)
            rcA.q.push(Rt.new(-zN.d''')
r('''            if xAc
                rcA.q.push(Rt.new(-zJ.d''','''            if xAc and (not xAf or tNw == -zJ.d)
                rcA.q.push(Rt.new(-zJ.d''')
r('pnt := sBlu and iBlT == "Painted for ever"\n        nAll','pnt := sBlu and iBlT == "Painted for ever" and (not xAf or tNw == -zN.d)\n        nAll')
r('            pnt := sBlu and iBlT == "Painted for ever"\n','            pnt := sBlu and iBlT == "Painted for ever" and (not xAf or tNw == -zJ.d)\n')
r('    if gJ and aMaj\n','    if gJ and aMaj and (not xAf or tNw == -zJ.d)\n');r('    else if gN and aMin\n','    else if gN and aMin and (not xAf or tNw == -zN.d)\n')
r('    if sArr\n        string tx','    bool   sw = not xAf or s.w\n    if sArr and sw\n        string tx')
r('    if ok and sBlu and cBar and md == 0','    if ok and sBlu and cBar and md == 0 and sw');r('    if ok and sDot and md == 0','    if ok and sDot and md == 0 and sw')
r('    if aBad\n        alert("REMOVED','    if aBad and (not xAf or s.w)\n        alert("REMOVED')
# ---- table
i=s.index('        f_cell(0, 1, not mV and not arm ? scn');j=s.index('        if sCnt\n            f_cell(0, 6',i);blk=s[i:j]
s=s[:i]+'        if xSys\n'+''.join('    '+l+'\n' for l in blk.rstrip('\n').split('\n'))+'''        else                                                            // main system OFF: the last trend signal and its scoreboards
            string kd = shS and shT ? "trend" : shS ? "strong" : "normal trend"
            string lt = "No " + kd + " signal on this chart"
            string lh = "Since " + f_tm(tAll) + "\\nThis is normal: they come in groups, with long pauses.\\nThe rows of setting 2 in section 7 show what is missing."
            color  lc = #C2C5CD
            if tg.size() > 0
                Tg q = tg.last()
                lt := (q.st ? "Strong " : "Trend ") + f_sd(q.d) + " " + f_px(q.r.en) + "  " + str.tostring(bar_index - q.b) + " bars" + (q.r.k > 0 ? "  " + str.tostring(q.r.k) + "R" : "") + (q.r.x ? "  SL" : "")
                lh := "The last " + kd + " signal\\nEntry " + f_px(q.r.en) + "  " + f_tm(q.t) + "\\nSL " + f_px(q.r.sl) + (q.r.x ? "\\nThe stop was reached" + (q.r.k > 0 ? " after " + str.tostring(q.r.k) + "R" : "") : q.r.k == 3 ? "\\n3R was reached" : "\\nThe trade runs")
                lc := q.d == 1 ? #3DB8FF : #FF6BD6
            f_cell(0, 1, tOk and (xTr or xSt) ? lt : "Main system is OFF", lc, #16070C, text.align_left, tOk and (xTr or xSt) ? lh : "Tick a signal in section 0 of the settings")
            if xTr
                f_cell(0, 2, f_sc("Trend", rcT), #C2C5CD, #111015, text.align_left, "All normal trend signals since " + f_tm(tAll) + "\\n" + f_sx(rcT))
            if xSt
                f_cell(0, 3, f_sc("Strong", rcS), #C2C5CD, #111015, text.align_left, "All strong signals since " + f_tm(tAll) + "\\n" + f_sx(rcS))
'''+s[j:]
r('not tOk ? "Trend: only up to the 4h chart" : not vOk','not vOk')
r('"The last closed " + (tfS < 900 ? "15m " : "") + "candle.','"The last closed candle of this chart.')
r('(xSt ? "Strong trend signals" : "Trend signals") + " on this chart: " + str.tostring(rcT.n) + "\\n" + f_sx(rcT)','(shT ? "Trend signals on this chart: " + str.tostring(rcT.n) + "\\n" + f_sx(rcT) : "") + (shT and shS ? "\\n\\n" : "") + (shS ? "Strong signals on this chart: " + str.tostring(rcS.n) + "\\n" + f_sx(rcS) : "")')
s=s.replace('"All Major and Minor arrows since " +','(xAf ? "All arrows with the big trend since " : "All Major and Minor arrows since ") +')
assert 'v2.0' not in s and 'sTf' not in s and 'tAny' not in s
open(R+'Major_Minor_Signals_by_EnthraX_v2.1.txt','w',encoding='utf-8').write(s)
