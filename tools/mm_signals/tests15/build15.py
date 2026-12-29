# v1.5 = v1.4 with the main trade rule found from gold + Bitcoin + EURUSD pictures (arm -> order waits -> trade), automatic pips, range counted from the candle's close, look of a planned trade
S='/home/user/smc-work/Major_Minor_Signals_by_EnthraX_v1.4.txt';D=S.replace('v1.4','v1.5')
s=open(S,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
s=s.replace('v1.4','v1.5')
# ---- inputs
r('''tooltip = "Round number: after a Major swing (star) the first candle that closes through a round price puts an order there (WAIT BUY / WAIT SELL). The trade starts when price comes back to it. It does not need the arrow. A new order after a Major swing on the other side also replaces a trade that is still running.\\nExample: close 3598, then close 3613 = through 3600 -> WAIT BUY 3600 -> price comes back to 3600 -> BUY 3600.\\nOne order for each Major swing. While the order waits its target moves with the range.\\n\\nSignal close / BO price: the trade starts at once at the Major arrow.")''',
'''tooltip = "Round number, 3 steps after a Major swing (star):\\n1. ARM: a candle closes beyond the whole swing candle (BUY: above its high). This fixes the round number: the first one beyond the swing price.\\n2. WAIT: a candle closes beyond that number. Now the order waits there.\\n3. The trade starts when price comes back to the number.\\nExample: swing low 3567.93, step 20 -> ARM BUY 3580. A candle closes at 3586 -> WAIT BUY 3580. Price comes back to 3580 -> BUY.\\n\\nOne order for each Major swing. An arrow on the other side or a new Major swing removes it. While it waits, its target moves with the range. A running trade ends only at its SL or TP and no new order is made before that.\\n\\nSignal close / BO price: the trade starts at once at the Major arrow.")''')
r('tooltip = "Automatic: 2 x ATR, rounded up to 1, 2, 5, 10, 20, 50, 100, 200, 500 ...\\nExample: ATR 17 -> 34 -> step 50."','tooltip = "Automatic: 2 x ATR of the ARM candle, rounded up to 1, 2, 5, 10, 20, 50, 100, 200, 500 ... It stays the same for the whole swing.\\nExample: ATR 17 -> 34 -> step 50."')
r('input.int(3, "Stop: price steps beyond the swing", minval = 0, group = G2)','input.int(3, "Stop: pips beyond the swing", minval = 0, group = G2, tooltip = "1 pip here = 0.0001 for forex pairs (yen pairs 0.01), for everything else the smallest price step (OANDA gold 0.001, Bitcoin 0.01).\\nExample EURUSD: swing low 1.06616 -> stop 1.06586.")')
r('input.float(0, "Size of 1 pip in the table (0 = smallest price step)", minval = 0, group = G2, tooltip = "0 = 0.001 for OANDA gold. Type 0.1 for normal gold pips.")','input.float(0, "Size of 1 pip in the table (0 = automatic)", minval = 0, group = G2, tooltip = "Automatic: 0.0001 for forex pairs (yen pairs 0.01), for everything else the smallest price step (0.001 for OANDA gold). Type 0.1 for normal gold pips.")')
r('input.bool(true, "Cancel the waiting order when price reaches the target first", group = G2, tooltip = "Example: WAIT BUY 3600, target 3667. Price goes to 3667 without coming back to 3600 -> the order is cancelled.")','input.bool(false, "Cancel the waiting order when price reaches the target first", group = G2, tooltip = "Example: WAIT BUY 3600, target 3667. Price goes to 3667 without coming back to 3600.\\nON = the order is cancelled. OFF = it keeps waiting.")')
# ---- types
r('''    float p
    float bo                // BO price of this swing
''','''    float p
    float fe                // far end of the swing candle: the low of a HIGH, the high of a LOW
    float bo                // BO price of this swing
''')
r('''    int   t                 // its lines start here: the breakout candle (waiting) / the entry candle
    int   b                 // number of the breakout candle
''','''    int   t                 // its lines start here: the candle that closed beyond the number (waiting) / the entry candle
''')
r('3 = stopped, 4 = replaced by the next Major swing','3 = stopped')
# ---- start of the range
r('''// start of the range
int   yN   = year(time, xTz)
int   mN   = month(time, xTz)
int   dN   = dayofmonth(time, xTz)
''','''// start of the range, counted back from the close of the candle
int   tC   = nz(time_close, time)
int   yN   = year(tC, xTz)
int   mN   = month(tC, xTz)
int   dN   = dayofmonth(tC, xTz)
int   gM   = math.max(int(tfS / 60), 1)                              // minutes of one candle
int   hN   = int((hour(tC, xTz) * 60 + minute(tC, xTz)) / gM) * gM   // time of the day in minutes, down to a whole candle
''')
r('int   wS   = iRng > 0 or tfS <= 1800 ? time - int(dyR * DAY) : tfS >= 86400 ? time_close - 90 * DAY :','int   wS0  = iRng > 0 or tfS <= 1800 or tfS >= 86400 ? tC - math.round(dyR * 1440) * 60000 :')
r('timestamp(xTz, yL, mL, math.min(dN, dL), 0, 0, 0)\n','timestamp(xTz, yL, mL, math.min(dN, dL), int(hN / 60), hN % 60, 0)\nvar int wS = 0\nwS := math.max(wS, wS0)                                              // it never goes back (29th to 31st of a month after a shorter month)\nint   wSP  = wS[1]                                                   // the same at the candle before\n')
# ---- functions
r('''f_sd(int d) => d == 1 ? "BUY" : "SELL"
''','''f_sd(int d) => d == 1 ? "BUY" : "SELL"

// 1 pip: forex pairs 0.0001 (yen pairs 0.01), everything else the smallest price step
string bsC  = syminfo.basecurrency
bool   fxP  = syminfo.type == "forex" and bsC != "XAU" and bsC != "XAG" and bsC != "XPT" and bsC != "XPD"
float  pipA = fxP ? math.max(syminfo.currency == "JPY" ? 0.01 : 0.0001, syminfo.mintick) : syminfo.mintick
''')
r('''        z.p  := nd == 1 ? high : low
''','''        z.p  := nd == 1 ? high : low
        z.fe := nd == 1 ? low : high
''')
r('''// the last round number before x, seen in direction d
f_rnd(float x, int d, float s) => d == 1 ? math.floor(x / s + 0.000000001) * s : math.ceil(x / s - 0.000000001) * s
''','''// the first round number beyond x in direction d
f_nxt(float x, int d, float s) => (d == 1 ? math.floor(x / s + 0.000000001) + 1 : math.ceil(x / s - 0.000000001) - 1) * s
''')
r('Trd.new(d, time, bar_index, math.round_to_mintick(en), math.round_to_mintick(sp - d * iSl * syminfo.mintick)','Trd.new(d, time, math.round_to_mintick(en), math.round_to_mintick(sp - d * iSl * pipA)')
r('''// does this candle close through a round number after the swing? (the number, na = no)
f_brk(Zz z) =>
    int   d = -z.d
    float v = d == 0 ? na : f_rnd(close, d, f_step())
    d != 0 and z.b < bar_index and d * (v - clP) > 0 and d * (v - z.p) > 0 ? v : na

''','')
r('float clP  = close[1]\n','')
# ---- main trade
r('''var bool       dnJ = false                       // this Major swing already had its order
''','''var int        suT = na                          // the setup of the newest Major swing: armed since this candle (na = not yet)
var float      suN = na                          // ... its round number
var bool       suX = false                       // ... an arrow on the other side ended it
var bool       dnJ = false                       // ... it already had its order
''')
r('''    // main trade: 1. a new Major swing: its first order is free again, the order of the old swing goes
    string aT = ""
    if eJ > 0
        dnJ := false
''','''    // main trade: 1. a new Major swing starts a new setup, the waiting order of the old swing goes
    string aT = ""
    int    sB = -zJ.d                                                   // side of the setup
    if eJ > 0
        suT := na
        suN := na
        suX := false
        dnJ := false
''')
r('''    // 2. the running trade reaches its stop or target; the waiting order is filled or cancelled
''','''    // 2. armed: the first close beyond the far end of the swing candle. It fixes the round number: the first one beyond the swing price
    if sB != 0 and na(suT) and zJ.b < bar_index
        if sB * (close - zJ.fe) > 0
            suT := time
            suN := math.round_to_mintick(f_nxt(zJ.p, sB, f_step()))
    // 3. an arrow on the other side ends the setup and its waiting order
    if gN and zN.d == sB and not na(suT)
        suX := true
        if not na(mt)
            if mt.st == 0
                aT := "WAIT " + f_sd(mt.d) + " " + who + " " + f_px(mt.en) + " cancelled: " + f_sd(-sB) + " arrow"
                mt := na
    // 4. the running trade reaches its stop or target; the waiting order is filled
''')
r('''    // 3. a new order: the candle closes through a round number; a swing on the other side also replaces a running trade
    bool fre = na(mt)
    if not fre
        fre := mt.st == 1 and mt.d == zJ.d
    if fre
        bool  rn = iEnt == "Round number"
        float lv = rn ? (dnJ or bar_index < iMin ? na : f_brk(zJ)) : not gJ ? na : iEnt == "Signal close" ? close : zJ.bo
        if not na(lv)
            Trd nw = f_trd(-zJ.d, lv, zJ.p, wH, wL, rn ? 0 : 1)
            dnJ := true
            if rn or nw.d * (nw.tp - nw.en) > 0
                if not na(mt)
                    aT := "MAIN " + f_sd(mt.d) + " " + who + " " + f_px(mt.en) + " replaced by a new Major swing"
                    mt.st := 4
                    ml := mt
                mt := nw
''','''    // 5. a new order: the setup is armed and the candle closes beyond its number (never while a trade runs)
    if na(mt)
        bool  rn = iEnt == "Round number"
        float lv = na
        if not rn
            lv := not gJ ? na : iEnt == "Signal close" ? close : zJ.bo
        else if not na(suT) and not suX and not dnJ
            lv := sB * (close - suN) > -syminfo.mintick * 0.001 ? suN : na
        if not na(lv)
            Trd nw = f_trd(sB, lv, zJ.p, wH, wL, rn ? 0 : 1)
            dnJ := true
            if rn or nw.d * (nw.tp - nw.en) > 0
                mt := nw
''')
# ---- last candle
r('''    bool   mV  = not na(mt)
    Trd    m0  = mV ? mt : not na(ml) ? ml : Trd.new(1, time, bar_index, close, close, close, 3)
''','''    bool   mV  = not na(mt)
    bool   arm = not mV and iEnt == "Round number" and not na(suT) and not suX and not dnJ      // the setup is armed, its order is not there yet
    Trd    m0  = mV ? mt : arm ? f_trd(-zJ.d, suN, zJ.p, rHi, rLo, 0) : not na(ml) ? ml : Trd.new(1, time, close, close, close, 3)
''')
r('float  pip = iPip > 0 ? iPip : syminfo.mintick','float  pip = iPip > 0 ? iPip : pipA')
r('bool   fil = m0.st == 0 and op and','bool   fil = mV and m0.st == 0 and op and')
r('bool   wai = mV and st == 0','bool   wai = (mV or arm) and st == 0')
r('string sT  = st == 0 ? "WAITING" : st == 1 ? "ACTIVE" : st == 2 ? "TP HIT" : st == 4 ? "REPLACED (new Major swing)" : "SL HIT"','string sT  = arm ? "ARMED" : st == 0 ? "WAITING" : st == 1 ? "ACTIVE" : st == 2 ? "TP HIT" : "SL HIT"')
r('int    wB  = tfS < 86400 or iRng > 0 ? wS : wE - 90 * DAY','int    wB  = tfS < 86400 or iRng > 0 ? (op ? wSP : wS) : wE - 90 * DAY')
r('string mTx = mV or not na(ml) ?','string mTx = mV or arm or not na(ml) ?')
r('(ml.st == 2 ? "TP HIT" : ml.st == 4 ? "REPLACED (new Major swing)" : "SL HIT")\n','(ml.st == 2 ? "TP HIT" : "SL HIT")\n    string wTx = arm ? "A candle must first close " + (m0.d == 1 ? "above " : "below ") + f_px(m0.en) + ", then the order waits there" : "The order waits at " + f_px(m0.en) + ", the trade starts when price comes back"\n')
r('''    // weekly and higher: the open candle is already through a round number = the order is shown in the table before the candle closes
    float  pvE = hiT and op and not mV and iEnt == "Round number" and not dnJ and bar_index >= iMin and (zJ.d == 1 ? high <= zJ.p : low >= zJ.p) ? f_brk(zJ) : na
''','')
r('"PLAN TARGET\\n" + f_px(m0.tp) + "\\nThe order waits at " + f_px(m0.en)','"PLAN TARGET\\n" + f_px(m0.tp) + "\\n" + wTx')
r('int   t0   = mV ? (fil ? time : m0.t) : na','bool  lnT  = sTrd and (mV or arm and zJ.ok)                          // an armed setup gets its lines when its arrow is there too\n    int   t0   = mV ? (fil ? time : m0.t) : arm ? suT : na')
r('f_put(al, rTp, sTrd and mV, mV ? m0.tp : na, t0, tR,','f_put(al, rTp, lnT, m0.tp, t0, tR,')
r('f_put(al, rSl, sTrd and mV, mV ? m0.sl : na, t0, tR,','f_put(al, rSl, lnT, m0.sl, t0, tR,')
r('f_put(al, rEn, sTrd and mV, mV ? m0.en : na, t0, tR, (wai ? "WAIT " : "") + sd','f_put(al, rEn, lnT, m0.en, t0, tR, (arm ? "ARM " : wai ? "WAIT " : "") + sd')
r('        rEn.lb.set_textcolor(wai or m0.d == -1 ? #FF4D64 : iCb)\n','        rEn.lb.set_textcolor(m0.d == 1 ? iCb : iCs)\n        rSl.ln.set_style(wai ? line.style_dotted : line.style_dashed)\n')
r('bool bv = sTrd and mV and nz(t0) <= tR','bool bv = sTrd and mV and not wai and nz(t0) <= tR                   // a band at the target of a running trade')
# ---- table
r('''            bool sm = mg.size() == 0
            if not sm
                sm := mg.last().d == dZ
            float bk = f_rnd(clC, dZ, stC) + dZ * stC
''','''            bool sm = zJ.d == -dZ and not na(suT) and not suX              // the setup of the newest Major swing goes this way
            float bk = f_nxt(clC, dZ, stC)
''')
r('nxT := sm ? nx + "\\nPrice is in the " + znT + " zone and the last Major signal is a " + f_sd(dZ) + ".\\nThe next round number for a " + f_sd(dZ) + " (step " + f_px(stC) + ")" : "Next: Major "','nxT := sm ? nx + "\\nPrice is in the " + znT + " zone after a Major " + (dZ == 1 ? "Low" : "High") + ".\\nThe next round number for a " + f_sd(dZ) + " from here (step " + f_px(stC) + "). Only to watch, no order is placed here." : "Next: Major "')
r('            nxC := inS ? #FF5D73 : iCb\n','            nxC := #FF5D73\n')
r('f_cell(0, 1, not na(pvE) ? "Wait MAIN " + f_sd(-zJ.d) + " " + f_px(pvE) : not mV ? scn : wai ? "Wait MAIN "','f_cell(0, 1, not mV and not arm ? scn : wai ? "Wait MAIN "')
r('not na(pvE) ? "This candle is through " + f_px(pvE) + ".\\nThe order counts when the candle closes there." + lTx : not mV ? scn + (na(ml) ? "\\n" + mTx : lTx) : wai ? "An order waits at a round number\\n" + mTx + lTx :','not mV and not arm ? scn + (na(ml) ? "\\n" + mTx : lTx) : wai ? wTx + "\\n" + mTx + lTx :')
# ---- a Major signal whose Minor swing is already over on that candle (rare): it gets an arrow of its own
r('var array<Sig> mg  = array.new<Sig>()            // Major signals\n','var array<Sig> mg  = array.new<Sig>()            // Major signals\nvar array<Sig> xg  = array.new<Sig>()            // (rare) Major signals on a candle that already started a new Minor swing: an arrow of their own\n')
r('''    // price broke the swing: its arrow is removed
    if eN == 3
        Sig s1 = sg.pop()
        nBad += 1
        bad.push(s1)
        if bad.size() > iKeep
            bad.shift()
        if aBad
            alert("REMOVED " + f_sd(s1.d) + " " + who + " | the swing " + f_px(s1.sp) + " was broken", alert.freq_once_per_bar_close)
    if eJ == 3
        mg.pop()
''','''    // price broke the swing: its arrow is removed
    if eN == 3
        nBad += f_gone(sg.pop(), who)
    if eJ == 3
        Sig s1 = mg.pop()
        if xg.size() > 0
            if xg.last().sb == s1.sb
                nBad += f_gone(xg.pop(), who)
''')
r('''if barstate.isconfirmed
    string who = ''','''// the swing of this arrow was broken: the arrow goes to the removed ones
f_gone(Sig s, string who) =>
    bad.push(s)
    if bad.size() > iKeep
        bad.shift()
    if aBad
        alert("REMOVED " + f_sd(s.d) + " " + who + " | the swing " + f_px(s.sp) + " was broken", alert.freq_once_per_bar_close)
    1

if barstate.isconfirmed
    string who = ''')
r('''        if mg.size() > 50
            mg.shift()
        drw := true
''','''        if mg.size() > 50
            mg.shift()
        drw := true
        if not gN or zN.b != zJ.b
            xg.push(f_sig(zJ))
            nAll += 1
            pnt := sBlu and iBlT == "Painted for ever"
            if xg.size() > 10
                xg.shift()
''')
r('''            f_draw(s, true, sg.size() - k <= 30)
''','''            f_draw(s, true, sg.size() - k <= 30)
    if xg.size() > 0
        for s in xg
            if sg.size() < iKeep or s.b >= sg.first().b
                f_draw(s, true, true)
''')
open(D,'w',encoding='utf-8').write(s)
print('ok',len(s.splitlines()),'lines, inputs',s.count('= input.'))
