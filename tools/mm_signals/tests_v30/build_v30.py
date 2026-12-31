# v3.0 from v2.2 (user's OK 31 Dec 2026): new section of add-ons, each with its own switch; all of them OFF = v2.2
import os
R=os.path.dirname(os.path.abspath(__file__))+'/../../../';s=open(R+'Major_Minor_Signals_by_EnthraX_v2.2.txt',encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
s=s.replace('EnthraX v2.2','EnthraX v3.0');r('"MM v2.2"','"MM v3.0"');r('extra features (section 7, all OFF)','v3.0 add-ons: follow arrows, BO per timeframe, big trend filters (section NEW), extra features (section 7, all OFF)')
i=s.index('bool   xAf  = input.bool(');j=s.index('\n',i);xaf=s[i:j+1];s=s[:i]+s[j+1:]
r('string G1 = "1. Signals"','''string GN = "NEW IN v3.0 - ADD-ONS (untick what you do not want)"
bool   nFo  = input.bool(true, "1. Follow arrows: BUY while price rises, SELL while it falls", group = GN, tooltip = "Extra arrows WITH the move. The old arrows stay.\\n\\n1. Price makes a new high of the last 120 candles = it rises (new low = it falls).\\n2. It dips from that high by at least 2 x ATR.\\n3. The average of the closes turns up again = BUY arrow (falling: a bounce, then the average turns down = SELL arrow).\\n\\nOne arrow for each new high / low, made when the candle closes. It is never removed, also when it loses.\\n\\nExample gold 4h: price falls, bounces, turns down again at 4165 = SELL. SL 4229 (highest price of the last 50 candles), 1R = 4101.\\n\\nThe shape shows the big trend (price against its close of 60, 120 and 250 days ago):\\nfilled = the big trend agrees\\npale = no clear big trend\\nempty = against the big trend\\n\\nTest gold 15m, big trend agrees: 51% reached 1R, 37% 2R, 30% 3R. Most of it comes from the rise of gold.")
bool   nAg  = input.bool(true, "2. Follow arrows: also against the big trend (empty arrows)", group = GN, tooltip = "OFF hides the empty arrows. They were the weak ones: on gold 15m they lost money in the test.")
bool   nLi  = input.bool(false, "3. Follow arrows: entry, SL, 1R, 2R and 3R lines of the newest one", group = GN, tooltip = "Entry = the open of the candle after the arrow. The lines go away 20 candles after the SL or 3R was reached.")
bool   nSc  = input.bool(false, "4. Follow arrows: scoreboard row in the table", group = GN, tooltip = "All follow arrows since the first candle of the chart and how many reached 1R, 2R and 3R before the stop. When one candle touches both, the stop counts. No spread, no commission.")
bool   nAl  = input.bool(false, "5. Follow arrows: alert", group = GN, tooltip = "Create one alert: Condition = this indicator, 'Any alert() function call'. It is sent when the candle closes.")
string nBo  = input.string("Off (original)", "6. Old arrows: BO distance for each timeframe", options = ["Off (original)", "Best", "Earlier"], group = GN, tooltip = "How far price must come back before an old arrow (Minor / Major) comes.\\n\\nOff (original): the number of section 1 (1.0 x ATR).\\nBest: 3 x ATR on 1m to 30m, 2 x ATR on 1h to 4h. In the test on gold it won most often, but there are fewer arrows and they come later.\\nEarlier: 2 x ATR on 1m to 4h.\\n1D and higher: always the number of section 1.\\n\\nThis changes the old arrows, so they are no longer the same as in the original.")
'''+xaf.replace('"11. Arrows: only with the big trend"','"7. Old arrows: only with the big trend"').replace('group = G7','group = GN')+'''bool   nMt  = input.bool(false, "8. Main trade: not against the big trend", group = GN, tooltip = "ON: no waiting order against the big trend, and a waiting order goes away when the big trend turns against it. A running trade stays. CONT trades do not change.\\n\\nTest gold 15m 2021-2026: against the big trend 34% of the main trades reached 2R, the others 41%. Almost half of the trades go away.")
int    nFn  = input.int(120, "Follow arrows: new high / low of the last N candles", minval = 10, maxval = 1000, group = GN, tooltip = "Bigger = slower, fewer arrows. In the 4h fall of autumn 2026 the first SELL came with 120 on 21 September, with 360 only on 29 October.")
float  nFx  = input.float(2.0, "Follow arrows: smallest dip / bounce (x ATR)", minval = 0, maxval = 20, step = 0.5, group = GN, tooltip = "Measured from the high (low). Example: ATR 5, setting 2 = the dip must be at least 10.")
int    nFs  = input.int(50, "Follow arrows: SL = low / high of the last N candles", minval = 2, maxval = 500, group = GN)
int    nFz  = input.int(26, "Follow arrows: size", minval = 8, maxval = 80, group = GN)
color  nCb  = input.color(#A6FF00, "Follow BUY colour", group = GN)
color  nCs  = input.color(#FF9800, "Follow SELL colour", group = GN)

string G1 = "1. Signals"''')
r('or xAf or (xEw and xEt)','or xAf or (xEw and xEt) or nFo or nMt')
r('float atrP = atr[1]\n','''float atrP = atr[1]
float hiF  = ta.highest(high, nFn)                                    // follow arrows
float loF  = ta.lowest(low, nFn)
float slF1 = ta.lowest(low, nFs)
float slF2 = ta.highest(high, nFs)
''')
r('''string xTz = syminfo.timezone
''','''string xTz = syminfo.timezone
float boX  = nBo == "Off (original)" or tfS >= 86400 ? iBo : nBo == "Best" and tfS <= 1800 ? 3.0 : 2.0      // BO distance (x ATR)
''')
r('nd * iBo * atrP','nd * boX * atrP')
r('(with setting 11 many','(with add-on 7 many')
r('''var Rc rcA = Rc.new(q = array.new<Rt>())         // all arrows
''','''var Rc rcA = Rc.new(q = array.new<Rt>())         // all arrows
var Rc rcF = Rc.new(q = array.new<Rt>())         // follow arrows

// ---- follow arrows
var Zz           zF  = Zz.new()                  // the newest high / low of nFn candles
var bool         fDn = true                      // its arrow is there
var float        fEx = na                        // far end of the dip / bounce after it
var float        fAt = na                        // ATR of the candle before it
var array<Tg>    fg  = array.new<Tg>()
var array<label> fLb = array.new<label>()
var int          nTr = 0                         // big trend at the last closed candle
''')
r('''    if xMc
        f_run(rcM)
''','''    if nFo
        f_run(rcF)
    if xMc
        f_run(rcM)
''')
r('''    if eN == 3
        nBad +=''','''    if eN == 3
        nBad +=''')
# the arrow itself: after the old arrows of this candle
r('''    // main trade: 1. a new Major swing can arm''','''    // follow arrows: a new high / low, a dip / bounce of nFx x ATR, then the average turns back
    nTr := tNw
    if nFo
        int eF = f_zz(zF, high >= hiF, low <= loF)
        if eF > 0
            fDn := false
            fEx := na
            fAt := atrP
        else if zF.d != 0 and not fDn
            fEx := zF.d == 1 ? math.min(nz(fEx, low), low) : math.max(nz(fEx, high), high)
            if zF.d * (zF.p - fEx) >= nFx * fAt and (zF.d == 1 ? avTu : avTd)
                fDn := true
                int   fd = zF.d
                float fs = fd == 1 ? slF1 : slF2
                float fk = fd * (close - fs)
                if (tNw != -fd or nAg) and fk > 0
                    Rt fq = Rt.new(fd, na, fs)
                    rcF.q.push(fq)
                    fg.push(Tg.new(fd, false, time, fq, bar_index))
                    if fg.size() > 5
                        fg.shift()
                    string fT = "Follow " + f_sd(fd)
                    string fB = na(k25) ? "not enough days on the chart" : tNw == fd ? "agrees" : tNw == 0 ? "not clear" : "AGAINST this arrow"
                    string fH = fT + " (" + tfT + " candle " + f_tm(time) + ")\\nBig trend: " + fB + "\\nEntry: open of the next candle, about " + f_px(close) + "   SL " + f_px(fs) + "\\n1R " + f_px(close + fd * fk) + "   2R " + f_px(close + fd * fk * 2) + "   3R " + f_px(close + fd * fk * 3)
                    // an old arrow of the same side stands near: more space
                    bool fO = false
                    if sArr and sg.size() > 0
                        fO := sg.last().d == fd and sg.last().b >= bar_index - 3
                    string fC = tNw == -fd ? (fd == 1 ? "△" : "▽") : fd == 1 ? "▲" : "▼"
                    color  fL = color.new(fd == 1 ? nCb : nCs, tNw == 0 ? 55 : 0)
                    fLb.push(label.new(time, fd == 1 ? low : high, not fO ? fC : fd == 1 ? "\\n\\n" + fC : fC + "\\n\\n", xloc = xloc.bar_time, yloc = fd == 1 ? yloc.belowbar : yloc.abovebar, color = color.new(#000000, 100), style = fd == 1 ? label.style_label_up : label.style_label_down, textcolor = fL, size = nFz, tooltip = fH))
                    if fLb.size() > math.max(8, math.min(60, lbF - 110))
                        label.delete(fLb.shift())
                    if nAl
                        alert("FOLLOW " + f_sd(fd) + " " + who + " | close " + f_px(close) + " | SL " + f_px(fs) + " | 1R " + f_px(close + fd * fk) + " | 2R " + f_px(close + fd * fk * 2) + " | 3R " + f_px(close + fd * fk * 3) + " | big trend: " + fB, alert.freq_once_per_bar_close)
    // main trade: 1. a new Major swing can arm''')
r('''        else if mt.st == 0
            mt.tp := f_tp(''','''        else if mt.st == 0 and nMt and tNw == -mt.d
            aT := "WAIT " + f_sd(mt.d) + " " + who + " " + f_px(mt.en) + " cancelled: the big trend is against it"
            mt := na
        else if mt.st == 0
            mt.tp := f_tp(''')
r('''        if not na(lv)
            Trd nw''','''        if nMt and tNw == -(rn ? suD : sB)                              // add-on 8: no order against the big trend
            lv := na
        if not na(lv)
            Trd nw''')
r('and not suU and not f_old(suB, nC + 1)      //','and not suU and not f_old(suB, nC + 1) and not (nMt and nTr == -suD)      //')
r('''            xTw.push(f_row(#3DB8FF, #3DB8FF, line.style_dotted, 1))
''','''            xTw.push(f_row(#3DB8FF, #3DB8FF, line.style_dotted, 1))
var array<Row> xFw = array.new<Row>()            // follow arrow: entry, SL, 1R, 2R, 3R
if barstate.isfirst and nFo and nLi
    xFw.push(f_row(#FFD180, #FFD180, line.style_solid, 1))
    xFw.push(f_row(#FF9A6B, #FF9A6B, line.style_dashed, 1))
    for i = 1 to 3
        xFw.push(f_row(#FFD180, #FFD180, line.style_dotted, 1))
''')
r('''    if not iCmp
        rEn.lb.set_textcolor(''','''    if xFw.size() > 0 and fg.size() > 0
        Tg    q  = fg.last()
        Rt    u  = q.r
        float en = na(u.en) ? (op ? open : close) : u.en                // the entry candle is still open / not there yet
        float rk = u.d * (en - u.sl)
        bool  fn = not na(u.b)
        bool  ux = u.x or (op and not fn and u.d * ((u.d == 1 ? low : high) - u.sl) <= 0)
        float ug = op and not fn and not ux and rk > 0 ? u.d * ((u.d == 1 ? high : low) - en) / rk + 0.000000001 : 0.0
        bool  on = rk > 0 and (not fn or bar_index - nz(u.b) <= 20)
        string tH = "Follow " + f_sd(u.d) + "   candle " + f_tm(q.t) + "\\nEntry " + f_px(en) + "   SL " + f_px(u.sl) + (ux ? "\\nThe stop was reached" : fn ? "\\n3R was reached" : "\\nThe trade runs")
        for [i, w] in xFw
            int    j = i - 1
            float  p = i == 0 ? en : i == 1 ? u.sl : en + u.d * rk * j
            string x = i == 0 ? "Follow " + f_sd(u.d) + " " : i == 1 ? "Follow SL " : "Follow " + str.tostring(j) + "R "
            bool   z = i == 1 ? ux : i > 1 and (u.k >= j or ug >= j)
            f_put(al, w, on, p, q.t, tR, x + f_px(p) + (z ? " hit" : ""), tH)
    if not iCmp
        rEn.lb.set_textcolor(''')
r('position.bottom_right, 3, 15)','position.bottom_right, 3, 16)')
r('''            table.merge_cells(tb, 0, 14, 2, 14)
''','''            table.merge_cells(tb, 0, 14, 2, 14)
        if nFo and nSc
            table.merge_cells(tb, 0, 15, 2, 15)
''')
s=s.rstrip('\n')+'''
        if nFo and nSc
            f_cell(0, 15, f_sc("Follow", rcF), #C2C5CD, #111015, text.align_left, (nAg ? "All follow arrows since " : "All follow arrows that are not against the big trend since ") + f_tm(tAll) + ", " + str.tostring(rcF.q.size()) + " still followed\\n" + f_sx(rcF))
'''
open(R+'Major_Minor_Signals_by_EnthraX_v3.0.txt','w',encoding='utf-8').write(s)
