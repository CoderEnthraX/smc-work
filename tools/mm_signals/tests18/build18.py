# builds v1.8 from v1.7 (exact replacements, each must be found the given number of times)
R='/home/user/smc-work/';s=open(R+'Major_Minor_Signals_by_EnthraX_v1.7.txt',encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]);s=s.replace(a,b)
r('EnthraX v1.7','EnthraX v1.8',3)
r('main trade (waiting order, SL, TP), range table\n','main trade (waiting order, SL, TP), CONT trade on forex pairs, range table\n')
# ==================== settings
r('One order for each Major swing. It is removed by an arrow on the other side, a new Major swing, its target reached first, or when it gets too old (settings below). While it waits, its target moves with the range.',
  'A new Major swing alone does not remove an armed setup or its waiting order. They stay until the next setup is armed, price reaches the target first, or the star is too old (settings below). One order for each setup. While it waits, its target moves with the range.')
i=s.index('bool   iCon  = input.bool(');j=s.index('float  iCoT  = input.float(')
s=s[:i]+'''bool   iCon  = input.bool(true, "CONT trades (second trade type, only forex pairs, 1m to 4h)", group = G2, tooltip = "A second kind of trade with a small stop. It goes the way of the newest Major swing: Major Low = BUY, Major High = SELL.\\n\\nOnly on forex pairs (EURUSD ...) and only below 1D. On gold, Bitcoin and everything else this setting does nothing.\\n\\nIt starts when a candle closes and\\n- no main trade and no other CONT runs (a waiting main order is removed)\\n- the last CONT ended some candles before (setting below)\\n- BUY: price is in the lower half of the range, SELL: in the upper half\\n- the next candle opens inside the CONT hours\\n\\nEntry: open of the next candle.\\nSL: low of the candle before the entry (SELL: its high) and the stop pips from above.\\nTP: a fixed number of pips.\\nIt ends at its SL, at its TP or with the trading day. No main order is made while it runs.\\n\\nExample EURUSD 5m: the candle before has its low at 1.06619 -> CONT BUY 1.06634, SL 1.06589, TP 1.07134.")
int    iCoP  = input.int(8, "CONT: earliest N candles after the last one ended", minval = 1, maxval = 1000, group = G2, tooltip = "Example: the stop is hit in candle 100 -> the next CONT can start at the open of candle 108.")
float  iCoH  = input.float(50, "CONT: part of the range (%)", minval = 1, maxval = 100, step = 5, group = G2, tooltip = "50 = BUY only in the lower half of the range, SELL only in the upper half. 100 = everywhere.")
'''+s[j:]
r('float  iCoT  = input.float(50, "CONT: target in pips", minval = 1, maxval = 100000, group = G2)\n','''float  iCoT  = input.float(50, "CONT: target in pips", minval = 1, maxval = 100000, group = G2)
string iCo1  = input.session("0200-0500", "CONT hours 1 (New York time)", group = G2, tooltip = "The entry candle must open inside CONT hours 1 or CONT hours 2.\\n\\n0200-0500 = London morning: 12:30 to 15:30 IST in winter, 11:30 to 14:30 IST in summer\\n0800-1200 = New York morning: 18:30 to 22:30 IST in winter, 17:30 to 21:30 IST in summer\\n0000-0000 = the whole day")
string iCo2  = input.session("0800-1200", "CONT hours 2 (New York time)", group = G2)
bool   iCoD  = input.bool(true, "CONT ends with the trading day (17:00 New York)", group = G2, tooltip = "17:00 New York = 03:30 IST in winter, 02:30 IST in summer. A CONT that still runs then is over, with the price it has at that moment.")
''')
r('SELL: high of the range - this part. The range is the one in the table.")','SELL: high of the range - this part. It is worked out when a candle closes.")')
r('daily and higher = 90 days (daily candles).")','daily and higher = 90 days (daily candles).\\n\\nThe table also counts the high and low of the candle that is still open (below 1D). Its % shows where the last closed price is.")')
# ==================== forex pairs
i=s.index('// 1 pip: forex pairs 0.0001');j=s.index('float  pipA = ')
s=s[:i]+'''// 1 pip: forex pairs 0.0001 (yen pairs 0.01), everything else the smallest price step. Forex pair = both halves of the name are currencies (XAUUSD is no forex pair)
string CUR  = " EUR GBP USD JPY CHF AUD NZD CAD SEK NOK DKK SGD HKD ZAR MXN TRY PLN CZK HUF CNH CNY INR THB ILS RON KRW TWD IDR BRL "
string tk6  = syminfo.ticker + "------"
bool   fxP  = syminfo.type == "forex" and str.contains(CUR, " " + str.substring(tk6, 0, 3) + " ") and str.contains(CUR, " " + str.substring(tk6, 3, 6) + " ")
'''+s[j:]
# ==================== breakout price: it never moves back while the swing goes on
r('        z.bo := z.p - nd * iBo * atrP\n','''        // BO price: while the same swing goes further it never moves back towards price
        float bo = z.p - nd * iBo * atrP
        z.bo := ev == 1 or na(z.bo) ? bo : nd == 1 ? math.max(z.bo, bo) : math.min(z.bo, bo)
''')
r('// the star (candle b) is too old for an order at candle i\nf_old(int b, int i) => iExp > 0 and i - b >= iExp\n','''// the star (candle b) is too old for an order at candle i
f_old(int b, int i) => iExp > 0 and i - b >= iExp

// is the minute m of the day inside hours like "1900-0500"? The same start and end = the whole day
f_in(string x, int m) =>
    int a = int(str.tonumber(str.substring(x, 0, 2)) * 60 + str.tonumber(str.substring(x, 2, 4)))
    int b = int(str.tonumber(str.substring(x, 5, 7)) * 60 + str.tonumber(str.substring(x, 7, 9)))
    a == b or (a < b ? m >= a and m < b : m >= a or m < b)
''')
# ==================== the armed setup is kept on its own
i=s.index('var int        suT = na  ');j=s.index('var int        coD = 0  ')
s=s[:i]+'''var int        suT = na                          // the armed setup: armed since this candle (na = none so far)
var float      suN = na                          // ... its round number
var int        suD = 0                           // ... its side (1 = BUY, -1 = SELL)
var float      suP = na                          // ... price of its star
var int        suB = 0                           // ... candle of its star (number)
var bool       suU = true                        // ... it already had its order
var bool       swA = false                       // the newest Major swing was armed
'''+s[j:]
r('var float      coS = na                          // ... its stop\n','var float      coS = na                          // ... its stop\nvar int        coE = na                          // ... the candle in which the last CONT ended (number)\n')
# ==================== calculation at the candle close
i=s.index('    // main trade: 1. a new Major swing starts a new setup');j=s.index('    // 4. the running trade reaches its stop or target;')
s=s[:i]+'''    // main trade: 1. a new Major swing can arm a new setup. The setup before it and its waiting order stay until then
    string aT = ""
    int    sB = -zJ.d                                                   // side of the newest Major swing
    if eJ > 0
        swA := false
    // 2. armed: the first close beyond the far end of the swing candle. It fixes the round number: the first one beyond the swing price
    bool nA = false
    if sB != 0 and not swA and zJ.b < bar_index
        if sB * (close - zJ.fe) > 0
            nA  := true
            swA := true
            suT := time
            suN := math.round_to_mintick(f_nxt(zJ.p, sB, f_step()))
            suD := sB
            suP := zJ.p
            suB := zJ.b
            suU := false
'''+s[j:]
r('    // 4. the running trade reaches its stop or target; the waiting order is filled or cancelled\n    bool fr = na(mt)                                                    // nothing waits or runs\n','''    // 3. the running trade reaches its stop or target; the waiting order is filled or cancelled
    if iCoD and nwDay and not na(mt)
        if mt.co and mt.t < time                                        // first candle of a new trading day: the CONT is over
            aT  := "CONT " + f_sd(mt.d) + " " + who + " " + f_px(mt.en) + " ended at " + f_px(open) + ": the trading day is over"
            coE := bar_index - 1
            mt  := na
''')
r('''            ml := mt
            mt := na
''','''            if mt.co
                coE := bar_index
            ml := mt
            mt := na
''')
r('        else if mt.st == 0 and (eJ > 0 or (iExp > 0 and bar_index - mt.b >= iExp))\n','        else if mt.st == 0 and (nA or f_old(mt.b, bar_index))\n')
r('" cancelled: " + (eJ > 0 ? "new Major swing" : "too old")','" cancelled: " + (nA ? "a new " + f_sd(sB) + " setup is armed" : "too old")')
r('    // 5. a new order: the setup is armed and the candle closes beyond its number (never while a trade runs)\n','    // 4. a new order: the setup is armed and the candle closes beyond its number (never while a trade runs)\n')
r('''        else if not na(suT) and not suX and not dnJ and not f_old(zJ.b, bar_index)
            lv := sB * (close - suN) > -syminfo.mintick * 0.001 ? suN : na
        if not na(lv)
            Trd nw = f_trd(sB, lv, zJ.p, wH, wL, rn ? 0 : 1)
            dnJ := true
            if rn or nw.d * (nw.tp - nw.en) > 0
                nw.b  := zJ.b
                nw.sp := zJ.p
''','''        else if not suU and not f_old(suB, bar_index)
            lv := suD * (close - suN) > -syminfo.mintick * 0.001 ? suN : na
        if not na(lv)
            Trd nw = f_trd(rn ? suD : sB, lv, rn ? suP : zJ.p, wH, wL, rn ? 0 : 1)
            if rn
                suU := true
            if rn or nw.d * (nw.tp - nw.en) > 0
                nw.b  := rn ? suB : zJ.b
                nw.sp := rn ? suP : zJ.p
''')
i=s.index('    // 6. CONT (setting, only forex pairs)');j=s.index('    stC := f_step()\n')
s=s[:i]+'''    // 5. CONT (setting, only forex pairs below 1D): no trade runs (a waiting order is removed), enough candles after the last CONT, price in its half of the range, the next candle opens inside the hours
    if iCon and fxP and tfS < 86400 and (na(mt) or mt.st == 0) and sB != 0 and zJ.b < bar_index and (na(coE) or bar_index - coE >= iCoP - 1)
        int mNy = hour(time_close, "America/New_York") * 60 + minute(time_close, "America/New_York")
        if sB * (close - (sB == 1 ? wL : wH)) <= (wH - wL) * iCoH / 100 + syminfo.mintick * 0.001 and (f_in(iCo1, mNy) or f_in(iCo2, mNy))
            coD := sB
            mt  := na
            coS := math.round_to_mintick((sB == 1 ? low : high) - sB * iSl * pipA)
            aT  := (aT == "" ? "" : aT + " // ") + "CONT " + f_sd(sB) + " " + who + " | entry at the open of the next candle, now " + f_px(close) + " | SL " + f_px(coS) + " | TP " + str.tostring(iCoT) + " pips"
'''+s[j:]
# ==================== last candle: table and lines
i=s.index('    // main trade, with the candle that is still open\n');j=s.index('    string sd  = f_sd(m0.d)\n')
s=s[:i]+'''    // main trade, with the candle that is still open: a stop or target that is touched ends the trade at once
    bool   op  = not barstate.isconfirmed
    float  pip = iPip > 0 ? iPip : pipA
    bool   sHt = false
    bool   tHt = false
    bool   fil = false                                                  // the waiting order is filled in the open candle
    int    sN  = na(mt) ? 9 : mt.st                                     // 0 = waits, 1 = runs, 2 = target, 3 = stop, 4 = target reached before the entry, 9 = nothing there
    if op and not na(mt)
        sHt := mt.d * ((mt.d == 1 ? low : high) - mt.sl) <= 0
        tHt := mt.d * ((mt.d == 1 ? high : low) - mt.tp) >= 0
        fil := mt.st == 0 and mt.d * ((mt.d == 1 ? low : high) - mt.en) <= 0 and mt.d * (mt.tp - mt.en) > 0
        sN  := mt.st == 1 or fil ? (sHt ? 3 : tHt ? 2 : 1) : iCan and mt.ck and tHt ? 4 : 0
        if iCoD and nwDay and mt.co and mt.t < time
            sN := 9                                                     // the trading day of this CONT is over
    bool   mV  = sN <= 1
    bool   arm = not mV and iEnt == "Round number" and not suU and not f_old(suB, nC + 1)      // the setup is armed, its order can still come
    Trd    m0  = mV ? mt : arm ? f_trd(suD, suN, suP, rHi, rLo, 0) : Trd.new(1, time, close, close, close, 3)
    int    st  = arm ? 0 : mV ? sN : 3
    bool   wai = st == 0
    // the last finished trade
    Trd    trL  = sN == 2 or sN == 3 ? mt : ml
    int    trS  = na(trL) ? 0 : sN == 2 or sN == 3 ? sN : trL.st
'''+s[j:]
r('    string sT  = arm ? "ARMED" : st == 0 ? "WAITING" : st == 1 ? "ACTIVE" : st == 2 ? "TP HIT" : "SL HIT"\n','    string sT  = arm ? "ARMED" : wai ? "WAITING" : "ACTIVE"\n')
r('''    // range of the closed candles (weekly and higher: of the closed daily candles)
''','''    // range: the closed candles and the candle that is still open; 1D and higher: closed daily candles. The % and the zones look at the last closed price
''')
r('''    float  gHi = dUs ? (dOp ? d1H : dyH) : rHi
    float  gLo = dUs ? (dOp ? d1L : dyL) : rLo
''','''    bool   lvR = op and tfS < 86400
    float  gHi = dUs ? (dOp ? d1H : dyH) : lvR ? math.max(nz(rHi, high), high) : rHi
    float  gLo = dUs ? (dOp ? d1L : dyL) : lvR ? math.min(nz(rLo, low), low) : rLo
''')
r('''    string mTx = mV or arm or not na(ml) ? f_nm(m0) + sd + "  " + f_px(m0.en) + "\\nSL " + f_px(m0.sl) + "   TP " + f_px(m0.tp) + "\\n" + sT + (m0.un or (fil and tHt) ? "\\nEntry and target in the same candle: which came first is unknown" : "") : "No main trade so far"
    string lTx = na(ml) ? "" : "\\nLast trade: " + f_nm(ml) + f_sd(ml.d) + " " + f_px(ml.en) + "  SL " + f_px(ml.sl) + "  TP " + f_px(ml.tp) + "  " + (ml.st == 2 ? "TP HIT" : "SL HIT")
''','''    string mTx = f_nm(m0) + sd + "  " + f_px(m0.en) + "\\nSL " + f_px(m0.sl) + "   TP " + f_px(m0.tp) + "\\n" + sT
    string lTx = na(trL) ? "\\nNo trade so far" : "\\nLast trade: " + f_nm(trL) + f_sd(trL.d) + " " + f_px(trL.en) + "  SL " + f_px(trL.sl) + "  TP " + f_px(trL.tp) + "  " + (trS == 2 ? "TP HIT" : "SL HIT") + (trS == 2 and (trL.un or fil) ? "\\nEntry and target in the same candle: which came first is unknown" : "")
''')
r('"\\n" + (st == 2 ? "HIT" : "TRACKING") + " // "','"\\nTRACKING // "')
r('    bool  lnT  = sTrd and (mV or arm and zJ.ok)                          // an armed setup gets its lines when its arrow is there too\n','    bool  lnT  = sTrd and (mV or arm and mg.size() > 0)                  // an armed setup gets its lines when the chart has a Major signal\n')
r('''            bool sm = zJ.d == -dZ and not na(suT) and not suX              // the setup of the newest Major swing goes this way
''','''            bool sm = (zJ.d == -dZ and zJ.ok and not f_old(zJ.b, nC + 1)) or (wai and m0.d == dZ)      // the newest Major swing has its arrow this way, or a planned main trade goes this way
''')
r('f_nm(m0) + sd + "  " + (st == 2 ? "TP hit" : st == 3 ? "SL hit" : gnT)','f_nm(m0) + sd + "  " + gnT')
r('not mV and not arm ? scn + (na(ml) ? "\\n" + mTx : lTx) : wai','not mV and not arm ? scn + lTx : wai')
r('string gnT = (gn >= 0 ? "+" : "")','string gnT = (gn > 0 ? "+" : "")')
open(R+'Major_Minor_Signals_by_EnthraX_v1.8.txt','w',encoding='utf-8').write(s)
print(s.count('\n'),'lines',s.count('= input.')+s.count('=input.'),'inputs')
