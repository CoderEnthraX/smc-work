"""SMC Structure + Fractal FVG + OB v2.1 = v2.0 + section SIGNALS (pullback with the trend, 3 checks). usage: build21.py [out]"""
import sys,os
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))+'/';s=open(R+'SMC_Structure_Fractal_FVG_OB_by_EnthraX_v2.0.txt',encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
L=s.split('\n');assert L[1].startswith('// SMC Structure + Fractal FVG + OB by EnthraX - v2.0')
L[1]='// SMC Structure + Fractal FVG + OB by EnthraX - v2.1 = v2.0 + SIGNALS: BUY / SELL arrows when price pulls back into the BOS / CHOCH leg and turns back with the trend, graded 1/3, 2/3, 3/3 by three checks (chart structure, higher timeframe structure, daily trend), with entry / SL / 1R-3R lines, a table with results and an alert. Signals OFF = v2.0'
s='\n'.join(L)
INP='''gSg = "SIGNALS - pullback with the trend"
sgOn = input.bool(true, "1. Show BUY / SELL signals", group = gSg, tooltip = "BUY: the main structure is bullish (last break = bullish BOS or CHOCH), price pulls back at least 50% of the leg, then the average turns up again = arrow when that candle closes. SELL = the mirror. One signal per new high / low; an arrow is never removed.\\n\\nThe number = how many of 3 checks agree:\\n1. this chart's structure (always)\\n2. the higher timeframe's structure: 1m-15m, 5m-1h, 15m-4h, 1h-1D, 4h-1W, 1D-1M\\n3. the daily trend: price above (below) the closes of 60, 120 and 250 days ago\\n\\n3/3 = big bright arrow, 2/3 = smaller, 1/3 = empty arrow. OFF = the indicator works like v2.0.")
sgMn = input.string("All", "2. Which signals", options = ["All", "2/3 and 3/3", "Only 3/3"], group = gSg, tooltip = "Test on gold 2004 - 2026, reached 2R before the stop (33% is needed, before costs):\\n15m: 3/3 38%, the others 31%\\n30m: 3/3 41%, the others 30%\\n1h: 3/3 42%, the others 26%\\nOn 1m to 5m the costs were bigger than the gain. On currency pairs the checks did not help.")
sgPc = input.float(50, "3. Pullback at least, % of the leg", minval = 1, maxval = 99, step = 1, group = gSg, tooltip = "Example: bullish leg from 4200 to 4300. 50 = price must come down to 4250 first. 62 = to 4238.")
sgSt = input.string("Behind the CHOCH* level", "4. Stop (SL)", options = ["Behind the CHOCH* level", "Behind the pullback"], group = gSg, tooltip = "Both + 0.1 x ATR.\\nBehind the CHOCH* level = the start of the leg: wide stop, better in the test.\\nBehind the pullback = the low (high) of the pullback: small stop, so spread and commission cost more.")
sgLn = input.bool(true, "5. Entry, SL, 1R, 2R, 3R lines of the newest signal", group = gSg, tooltip = "Entry = open of the candle after the signal. 1R = as far as the stop. Example: entry 4250, SL 4200 = 1R 4300, 2R 4350, 3R 4400.")
sgTb = input.string("Bottom centre", "6. Signal table", options = ["Off", "Bottom centre", "Middle right", "Bottom left", "Top centre"], group = gSg, tooltip = "What the indicator is waiting for now, the 3 checks, and how many signals on this chart reached 1R / 2R / 3R before the stop (the number of signals in brackets; without spread and commission).")
sgAl = input.string("Off", "7. Alerts", options = ["Off", "Signals", "Signals + price in the pullback zone"], group = gSg, tooltip = "Sent through the same alert as the structure alerts ('Any alert() function call'). Uses choice 2.")

'''
rep('gTog = "0. Master Visibility Toggles"',INP+'gTog = "0. Master Visibility Toggles"')
CODE='''// ============================================================================
// SIGNALS - pullback into the BOS / CHOCH leg, then the turn back with the trend
// ============================================================================
type Sg
    int   d
    int   g
    int   t
    float ca
    float sl
    float en
    float r
    int   h = 0
    int   te

string sgTf = chS <= 60 ? "15" : chS <= 300 ? "60" : chS <= 900 ? "240" : chS < 14400 ? "1D" : chS < 86400 ? "1W" : chS < 604800 ? "1M" : ""
string sgT1 = f_tfNm(chS)
string sgT2 = sgTf == "" ? "-" : f_tfNm(timeframe.in_seconds(sgTf == "" ? "1M" : sgTf))
int    sgMi = sgMn == "All" ? 1 : sgMn == "Only 3/3" ? 3 : 2
color  sgCb = i_dark ? #00E676 : #00963F
color  sgCs = i_dark ? #FF5C9A : #D81B60
var float sgX  = na
var float sgQ  = na
var float sgZ  = na
var bool  sgP  = false
var bool  sgD  = false
var string sgC = "BOS"
var Sg    sgL  = na
var array<Sg>    sgA  = array.new<Sg>()
var array<label> sgLb = array.new<label>()
var array<int>   sgN  = array.new_int(12, 0)
var array<int>   sgW  = array.new_int(12, 0)
var array<line>  sgLi = array.new<line>()
var array<label> sgLt = array.new<label>()
var table sgT = na
float sgM  = ta.wma(close, 14)
float sgAt = ta.wma(math.max(high, nz(close[1], high)) - math.min(low, nz(close[1], low)), 14)
bool  sgU  = sgM - sgM[1] > 0.0000001 * close
bool  sgV  = sgM[1] - sgM > 0.0000001 * close
bool  sgTu = sgU and not sgU[1]
bool  sgTd = sgV and not sgV[1]
int   sgH  = 0
int   sgB  = 0

f_sgP(float p) => str.tostring(p, format.mintick)
f_sgV(int v, int d) => (v == 1 ? "up" : v == -1 ? "down" : "not clear") + (v == d ? " - agrees" : v == 0 ? "" : " - AGAINST")
f_sgU(int v) => v == 1 ? "UP" : v == -1 ? "DOWN" : "-"

if sgOn
    // state after the last CLOSED candle of the higher timeframe; the daily closes are finished days: nothing repaints
    if sgTf != ""
        [g0, g1, g2, g3, g4, g5, g6, g7, g8, g9, g10, g11] = request.security(syminfo.tickerid, sgTf, f_hs(), lookahead = barmerge.lookahead_on, calc_bars_count = 5000)
        sgH := nz(g5)
    if chS <= 86400
        [c1, c2, c3] = request.security(syminfo.tickerid, "1D", [close[60], close[120], close[250]], lookahead = barmerge.lookahead_on)
        sgB := na(c3) ? 0 : close > c1 and close > c2 and close > c3 ? 1 : close < c1 and close < c2 and close < c3 ? -1 : 0
    if barstate.isconfirmed
        // running signals: entry = this open for a new one, stop first when one candle touches both
        int i = array.size(sgA) - 1
        while i >= 0
            Sg q = array.get(sgA, i)
            if na(q.en)
                q.en := open
                q.r  := (open - q.sl) * q.d
            bool fin = q.r <= 0
            if not fin
                if q.d == 1 ? low <= q.sl : high >= q.sl
                    for j = q.h to 2
                        array.set(sgN, q.g * 3 - 3 + j, array.get(sgN, q.g * 3 - 3 + j) + 1)
                    fin := true
                else
                    while q.h < 3 and (q.d == 1 ? high >= q.en + (q.h + 1) * q.r : low <= q.en - (q.h + 1) * q.r)
                        int j = q.g * 3 - 3 + q.h
                        array.set(sgN, j, array.get(sgN, j) + 1)
                        array.set(sgW, j, array.get(sgW, j) + 1)
                        q.h += 1
                    fin := q.h == 3
            if fin
                q.te := time
                array.remove(sgA, i)
            i -= 1
        // the leg: from the CHOCH* level to the high (low) since the last break
        int   td = trendDir
        float xt = td == 1 ? mRunHi : mRunLo
        float st = td == 1 ? (na(florS) ? na : florS.price) : na(ceilS) ? na : ceilS.price
        bool  bk = evBosUp or evBosDn or evChoUp or evChoDn
        if td != 0
            if bk or na(sgX) or xt != sgX
                sgX := xt
                sgQ := na
                sgP := false
                sgD := false
                if bk
                    sgC := evChoUp or evChoDn ? "CHOCH" : "BOS"
                sgZ := xt - sgPc / 100 * (xt - st)
            else if (xt - st) * td > 0
                float y  = td == 1 ? low : high
                int   g  = 1 + (sgH == td ? 1 : 0) + (sgB == td ? 1 : 0)
                string nm = (td == 1 ? "BUY " : "SELL ") + str.tostring(g) + "/3"
                sgZ := xt - sgPc / 100 * (xt - st)
                if na(sgQ) or (y - sgQ) * td < 0
                    sgQ := y
                if not sgP and (y - sgZ) * td <= 0
                    sgP := true
                    if sgAl == "Signals + price in the pullback zone" and g >= sgMi and almOk and barstate.isrealtime
                        array.push(almQC, nm + " zone: price pulled back to " + f_sgP(sgZ) + ", waits for the turn - " + tfTxt)
                float sl = (sgSt == "Behind the pullback" ? sgQ : st) - td * 0.1 * sgAt
                if sgP and not sgD and (td == 1 ? sgTu : sgTd) and not na(sl)
                    sgD := true
                    Sg n = Sg.new(td, g, time, close, sl)
                    array.push(sgA, n)
                    if g >= sgMi
                        sgL := n
                        float  r  = close - sl
                        string tg = "SL " + f_sgP(sl) + "\\n1R " + f_sgP(close + r) + "\\n2R " + f_sgP(close + 2 * r) + "\\n3R " + f_sgP(close + 3 * r)
                        if (last_bar_index - bar_index) <= histBars
                            string ar = td == 1 ? (g == 1 ? "△" : "▲") : g == 1 ? "▽" : "▼"
                            string tt = nm + " - pullback after a " + sgC + "\\n\\n" + sgT1 + " structure: " + f_sgV(td, td) + "\\n" + sgT2 + " structure: " + f_sgV(sgH, td) + "\\nDaily trend: " + f_sgV(sgB, td) + "\\n\\nLeg " + f_sgP(st) + " to " + f_sgP(xt) + ", pulled back " + str.tostring((xt - sgQ) / (xt - st) * 100, "#") + "%\\nEntry: next candle's open, about " + f_sgP(close) + "\\n" + tg
                            array.push(sgLb, label.new(bar_index, na, td == 1 ? ar + "\\n" + str.tostring(g) + "/3" : str.tostring(g) + "/3\\n" + ar, yloc = td == 1 ? yloc.belowbar : yloc.abovebar, style = label.style_none, textcolor = color.new(td == 1 ? sgCb : sgCs, g == 1 ? 35 : 0), size = g == 3 ? 26 : g == 2 ? 18 : 14, tooltip = tt))
                            if array.size(sgLb) > 100
                                label.delete(array.shift(sgLb))
                        if sgAl != "Off" and almOk and barstate.isrealtime
                            array.push(almQC, nm + " signal - entry about " + f_sgP(close) + ", " + str.replace_all(tg, "\\n", ", ") + " - " + tfTxt)

if sgOn and barstate.islast
    while array.size(sgLi) > 0
        line.delete(array.pop(sgLi))
        label.delete(array.pop(sgLt))
    if sgLn and not na(sgL)
        // before the entry candle has closed: from the close of the signal candle
        float en = nz(sgL.en, sgL.ca)
        float rr = en - sgL.sl
        int   x2 = nz(sgL.te, time) + 5000 * chS
        if rr * sgL.d > 0
            for j = -1 to 3
                float  p  = en + j * rr
                bool   ht = j > 0 ? sgL.h >= j : j < 0 and not na(sgL.te) and sgL.h < 3
                color  cl = j == -1 ? #F23645 : j == 0 ? color.gray : #089981
                array.push(sgLi, line.new(sgL.t, p, x2, p, xloc = xloc.bar_time, color = cl, style = j == 0 ? line.style_solid : line.style_dashed, width = 1))
                array.push(sgLt, label.new(x2, p, (j == -1 ? "SL " : j == 0 ? (sgL.d == 1 ? "BUY " : "SELL ") + str.tostring(sgL.g) + "/3 entry " : str.tostring(j) + "R ") + f_sgP(p) + (ht ? " hit" : ""), xloc = xloc.bar_time, style = label.style_label_left, color = color(na), textcolor = cl, size = size.small))
    if sgTb != "Off"
        if na(sgT)
            sgT := table.new(sgTb == "Bottom centre" ? position.bottom_center : sgTb == "Middle right" ? position.middle_right : sgTb == "Bottom left" ? position.bottom_left : position.top_center, 2, 7, bgcolor = #1e222d, border_color = color.gray, border_width = 1, frame_color = color.gray, frame_width = 1)
        int    td = trendDir
        int    g  = 1 + (sgH == td ? 1 : 0) + (sgB == td ? 1 : 0)
        string wt = td == 0 ? "no trend yet" : sgD ? "signal given, waits for a new " + (td == 1 ? "high" : "low") : sgP ? "in the zone, waits for the turn" : na(sgZ) ? "-" : "waits for the pullback to " + f_sgP(sgZ)
        array<string> a = array.from("SETUP", "NOW", sgT1 + " / " + sgT2 + " / daily", "REACHED (33% at 2R = even)", "3/3", "2/3", "1/3")
        array<string> b = array.from(td == 0 ? "-" : (td == 1 ? "BUY " : "SELL ") + str.tostring(g) + "/3", wt, f_sgU(td) + " / " + f_sgU(sgH) + " / " + f_sgU(sgB), "1R / 2R / 3R")
        for k = 3 to 1
            string tx = ""
            for j = k * 3 - 3 to k * 3 - 1
                int nn = array.get(sgN, j)
                tx += (nn == 0 ? "-" : str.tostring(100.0 * array.get(sgW, j) / nn, "#") + "%") + (j < k * 3 - 1 ? " / " : "")
            array.push(b, tx + "  (" + str.tostring(array.get(sgN, k * 3 - 3)) + ")")
        for k = 0 to 6
            table.cell(sgT, 0, k, array.get(a, k), text_color = color.silver, text_size = size.small, text_halign = text.align_left)
            table.cell(sgT, 1, k, array.get(b, k), text_color = k == 0 ? (td == 1 ? #00E676 : td == -1 ? #FF5C9A : color.gray) : color.white, text_size = size.small, text_halign = text.align_left)

'''
A='''if barstate.islast
    f_tDraw(tI, 1)'''
rep(A,CODE+A)
o=sys.argv[1] if len(sys.argv)>1 else R+'SMC_Structure_Fractal_FVG_OB_by_EnthraX_v2.1.txt';open(o,'w',encoding='utf-8').write(s);print(o,s.count('\n'))
