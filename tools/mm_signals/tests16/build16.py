# builds v1.6 from v1.5 (exact replacements, each must be found once)
R='/home/user/smc-work/';s=open(R+'Major_Minor_Signals_by_EnthraX_v1.5.txt',encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
r('EnthraX v1.5','EnthraX v1.6',3)
# ---- settings
r('A Major swing gets a star, a Minor swing a dot. The last Major signal makes the main trade (entry, SL, TP).")','A Major swing gets a star, a Minor swing a dot. The last Major signal makes the main trade (entry, SL, TP).\\n\\nIt starts when the chart has this many candles. Example: Bitcoin on 1M has only about 150 candles -> no Major swing and no main trade there.")')
r("One order for each Major swing. An arrow on the other side or a new Major swing removes it. While it waits, its target moves with the range. A running trade ends only at its SL or TP and no new order is made before that.","One order for each Major swing. It is removed by an arrow on the other side, a new Major swing, its target reached first, or when it gets too old (settings below). While it waits, its target moves with the range.\\n\\nA running trade ends at its SL or TP, or when a new setup on the SAME side is armed.")
r('bool   iCan  = input.bool(false,','bool   iCan  = input.bool(true,')
r('ON = the order is cancelled. OFF = it keeps waiting.")\n','''ON = the order is cancelled. OFF = it keeps waiting.")
int    iExp  = input.int(50, "Waiting order: cancel after N candles (0 = never)", minval = 0, maxval = 5000, group = G2, tooltip = "Example on 1W: WAIT SELL 120000 made 50 weeks ago and price never came back -> the order is cancelled.")
bool   iCon  = input.bool(false, "CONT trades (second trade type, test)", group = G2, tooltip = "OFF = only the main trade.\\n\\nON = also this trade: no main trade is there, the Major swing is some candles old and price comes back very close to it.\\n- entry: open of the next candle\\n- SL: low of that candle (SELL: high) and the stop pips from above\\n- TP: a fixed number of pips\\nExample EURUSD: Major Low 1.06617, a candle goes down to 1.06619 -> CONT BUY 1.06621, SL 1.06589, TP 1.07121.\\n\\nMade for forex pairs. How close price must come is not proven yet.")
int    iCoA  = input.int(7, "CONT: the Major swing is at least N candles old", minval = 1, maxval = 500, group = G2)
float  iCoD  = input.float(0.3, "CONT: largest distance to the Major swing (x ATR)", minval = 0, maxval = 5, step = 0.05, group = G2)
float  iCoT  = input.float(50, "CONT: target in pips", minval = 1, maxval = 100000, group = G2)
''')
# ---- types
r('    bool  un = false        // entry and target in the same candle\n','    bool  un = false        // entry and target in the same candle\n    int   b                 // the candle that made the order (number)\n    bool  co = false        // a CONT trade\n')
# ---- Major swing only with iMaj candles
i=s.index('float hiJ0 = ');j=s.index('float avS  = ');s=s[:i]+'float hiJ  = ta.highest(high, iMaj)\nfloat loJ  = ta.lowest(low, iMaj)\n'+s[j:]
r('int   eJ = bar_index < iMin ? 0 : f_zz','int   eJ = bar_index < iMaj - 1 ? 0 : f_zz')
# ---- CONT entry at the open
r('var float      rHi = na  ','var int        coD = 0                           // CONT: the last closed candle was a trigger (1 = BUY, -1 = SELL), entry at the next open\nvar float      coS = na                          // ... its stop\nvar float      rHi = na  ')
r('if barstate.isconfirmed\n    string who','''f_nm(Trd x) => x.co ? "CONT " : "MAIN "

if coD != 0
    mt  := Trd.new(coD, time, open, coS, math.round_to_mintick(open + coD * iCoT * pipA), 1, true, false, bar_index, true)
    coD := 0

if barstate.isconfirmed
    string who''')
# ---- main trade
r('starts a new setup, the waiting order of the old swing goes\n','starts a new setup (the waiting order of the old swing goes after the check of this candle, part 4)\n')
r('''        dnJ := false
        if not na(mt)
            if mt.st == 0
                aT := "WAIT " + f_sd(mt.d) + " " + who + " " + f_px(mt.en) + " cancelled: new Major swing"
                mt := na
''','''        dnJ := false
''')
r('''    if sB != 0 and na(suT) and zJ.b < bar_index
        if sB * (close - zJ.fe) > 0
            suT := time
''','''    bool nA = false
    if sB != 0 and na(suT) and zJ.b < bar_index
        if sB * (close - zJ.fe) > 0
            nA  := true
            suT := time
''')
r('''        suX := true
        if not na(mt)
            if mt.st == 0
                aT := "WAIT " + f_sd(mt.d) + " " + who + " " + f_px(mt.en) + " cancelled: " + f_sd(-sB) + " arrow"
                mt := na
''','''        suX := true
    if gN and not na(mt)
        if mt.st == 0 and zN.d == mt.d
            aT := "WAIT " + f_sd(mt.d) + " " + who + " " + f_px(mt.en) + " cancelled: " + f_sd(-zN.d) + " arrow"
            mt := na
''')
r('the waiting order is filled\n','the waiting order is filled or cancelled\n    bool fr = na(mt)                                                    // nothing waits or runs\n')
r('aT := "MAIN " + f_sd(mt.d) + " " + who + (mt.st == 2 ?','aT := f_nm(mt) + f_sd(mt.d) + " " + who + (mt.st == 2 ?')
r('''            ml := mt
            mt := na
        else if mt.st == 0
''','''            ml := mt
            mt := na
        else if mt.st == 1 and nA and mt.d == sB and not mt.co and iEnt == "Round number"
            aT := "MAIN " + f_sd(mt.d) + " " + who + " " + f_px(mt.en) + " ended at " + f_px(close) + ": a new " + f_sd(sB) + " setup is armed"
            mt := na
        else if mt.st == 0 and (eJ > 0 or (iExp > 0 and bar_index - mt.b >= iExp))
            aT := "WAIT " + f_sd(mt.d) + " " + who + " " + f_px(mt.en) + " cancelled: " + (eJ > 0 ? "new Major swing" : "too old")
            mt := na
        else if mt.st == 0
''')
r('                mt := nw\n','                nw.b := bar_index\n                mt := nw\n')
r('    stC := f_step()\n','''    // 6. CONT (setting): nothing waits or runs and price comes back very close to the Major swing
    if iCon and fr and na(mt) and sB != 0
        float x = sB == 1 ? low : high
        if bar_index - zJ.b >= iCoA and sB * (x - zJ.p) <= iCoD * atr + syminfo.mintick * 0.001
            coD := sB
            coS := math.round_to_mintick(x - sB * iSl * pipA)
            aT  := (aT == "" ? "" : aT + " // ") + "CONT " + f_sd(sB) + " " + who + " | entry at the open of the next candle, now " + f_px(close) + " | SL " + f_px(coS) + " | TP " + str.tostring(iCoT) + " pips"
    stC := f_step()
''')
# ---- table and texts
r('        f_cell(1, r, "--", color.white, #6B7282, text.align_center, "No signal yet")\n        f_cell(2, r, "--", color.white, #0B0B0F, text.align_center, "No signal yet")','''        string nT = nm == "Major" and nC < iMaj - 1 ? "The chart has only " + str.tostring(nC + 1) + " candles, a Major swing needs " + str.tostring(iMaj) : "No signal yet"
        f_cell(1, r, "--", color.white, #6B7282, text.align_center, nT)
        f_cell(2, r, "--", color.white, #0B0B0F, text.align_center, nT)''')
r('? "MAIN " + sd + "  " + f_px(m0.en) + "\\nSL "','? f_nm(m0) + sd + "  " + f_px(m0.en) + "\\nSL "')
r('"\\nLast main trade: " + f_sd','"\\nLast trade: " + f_nm(ml) + f_sd')
r(': "MAIN " + sd + "  " + (st == 2',': f_nm(m0) + sd + "  " + (st == 2')
r(': "MAIN " + sd + " " + str.lower(sT)',': f_nm(m0) + sd + " " + str.lower(sT)')
open(R+'Major_Minor_Signals_by_EnthraX_v1.6.txt','w',encoding='utf-8').write(s)
print(s.count('\n'),'lines',s.count('= input.')+s.count('=input.'),'inputs')
