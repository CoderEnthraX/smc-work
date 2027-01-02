# v3.1 from v3.0 (user's OK 2 Jan 2027): 4 new add-ons (strong arrow candle, both agree, volume surge, MACD trigger), each with its own switch; every add-on OFF at the start
import os,sys
R=os.path.dirname(os.path.abspath(__file__))+'/../../../';s=open(R+'Major_Minor_Signals_by_EnthraX_v3.0.txt',encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
s=s.replace('EnthraX v3.0','EnthraX v3.1');r('"MM v3.0"','"MM v3.1"');r('v3.0 add-ons: follow','v3.1 add-ons: strong arrow candle, both agree, volume surge, MACD trigger (section NEW), v3.0 add-ons: follow');r('big trend filters (section NEW)','big trend filters')
r('string GN = "NEW IN v3.0 - ADD-ONS (untick what you do not want)"','''string GP = "NEW IN v3.1 - ADD-ONS (all OFF at first)"
bool   pSt  = input.bool(false, "1. Strong arrow candle (sign STRONG)", group = GP, tooltip = "Puts the word STRONG at a Minor arrow candle when all of this is true:\\n\\n1. The big trend agrees (price against its close of 60, 120 and 250 days ago).\\n2. The volume of the candle is at least the average of the 15 candles before it.\\n3. It closes in the last 1/6 of the candle: BUY near its high, SELL near its low.\\n\\nExample BUY: candle from 4000 to 4012 = it must close at 4010 or higher.\\n\\nTest gold 15m, 2004 to 2026: 57% reached 1R, 44% 2R. 30m: 58% and 43%. No help on 1m, 3m and 5m.\\n\\nThe sign uses the early arrow rule (BO number of section 1, average of section 1), so it can also stand alone when add-on 4 or 'Best' moves the arrows. It is never removed, also when it loses.")
bool   pBa  = input.bool(false, "2. Arrow and pullback agree (sign BOTH)", group = GP, tooltip = "Two different methods say the same within 20 candles, and the big trend agrees:\\n\\nA. a Minor arrow with the 'Best' BO distance (3 x ATR to 30m, 2 x ATR to 4h)\\nB. the pullback signal of our market structure indicator: price came back at least 50% of the BOS / CHOCH leg, then the average of the closes turned back\\n\\nThe word BOTH stands at the candle of the second one. It does not matter which one came first.\\n\\nTest gold 5m to 1h: 58% reached 1R, 44% 2R. Only about 440 signals in all these years, so it is not proven. It is never removed.")
bool   pVs  = input.bool(false, "3. Volume surge (sign VOLUME)", group = GP, tooltip = "Puts the word VOLUME at an early Minor arrow when the last 6 candles had at least 1.2 x the volume of the 150 candles before.\\n\\nExample: 150 candles with 1000 on average, the last 6 with 1300 = 1.3 x = VOLUME.\\n\\nA small help on gold 15m (35% reached 2R, without it 34%), 30m (37%) and 1h (39%). The big trend is not checked, only with add-on 7 of v3.0 (arrows only with the big trend). It is never removed.")
bool   pMa  = input.bool(false, "4. Old arrows: MACD instead of the average of the closes", group = GP, tooltip = "ON: an arrow needs the MACD line to cross its average line on the signal candle, instead of the turn of the 14-candle average. The BO price stays as it is.\\n\\nThis CHANGES the old arrows: some go away, others come. OFF brings the old ones back.\\n\\nUse it together with 'Best' in number 6 of the v3.0 add-ons. Test gold 5m to 1h with Best and the big trend: 56% reached 1R, 40% 2R (average of the closes: 54% and 39%). With the original BO distance it did not help.\\n\\nFollow arrows, CONT and the signs STRONG, BOTH and VOLUME keep the average.")
bool   pAl  = input.bool(false, "5. Alert for the signs 1, 2 and 3", group = GP, tooltip = "Create one alert: Condition = this indicator, 'Any alert() function call'. It is sent when the candle closes.")
int    pSv  = input.int(15, "Strong: average volume of the N candles before", minval = 1, maxval = 500, group = GP)
float  pSx  = input.float(1.0, "Strong: volume at least x times that average", minval = 0, maxval = 20, step = 0.1, group = GP)
float  pSc  = input.float(16.7, "Strong: close in the last N % of the candle", minval = 0, maxval = 100, step = 1, group = GP, tooltip = "16.7 = the last 1/6. Smaller = stricter.")
int    pBn  = input.int(20, "Both: at most N candles between them", minval = 0, maxval = 500, group = GP)
float  pBp  = input.float(50, "Both: pullback at least N % of the leg", minval = 1, maxval = 99, step = 1, group = GP)
int    pVn  = input.int(6, "Volume surge: the last N candles", minval = 1, maxval = 200, group = GP)
int    pVm  = input.int(150, "Volume surge: against the N candles before them", minval = 2, maxval = 1000, group = GP)
float  pVx  = input.float(1.2, "Volume surge: at least x times", minval = 0.1, maxval = 20, step = 0.1, group = GP)
int    pMf  = input.int(12, "MACD: fast", minval = 1, maxval = 500, group = GP)
int    pMs  = input.int(26, "MACD: slow", minval = 1, maxval = 1000, group = GP)
int    pMg  = input.int(9, "MACD: average line", minval = 1, maxval = 500, group = GP)
int    pSz  = input.int(13, "Signs: text size", minval = 6, maxval = 60, group = GP)
color  pCb  = input.color(#FFEB3B, "Signs: BUY colour", group = GP)
color  pCs  = input.color(#FF8AD8, "Signs: SELL colour", group = GP)

string GN = "v3.0 - ADD-ONS (all OFF at first)"''')
r('bool   nFo  = input.bool(true,','bool   nFo  = input.bool(false,');r('bool   nAg  = input.bool(true,','bool   nAg  = input.bool(false,')
r('type Rt                     // one trade','''type Sd                     // one side of the structure (d = 1: highs, -1: lows)
    int   d
    float q                 // the swing that is not confirmed yet: price, candle, pullback candles so far, their price
    int   qb
    int   qn = 0
    float qr
    float p                 // the level: price, candle, set in this candle
    int   b
    int   bn
    float w                 // its sweep: price, candle, made by the candle that also broke back, price that confirms it
    int   wb
    bool  wt = false
    float wr
    array<int> cf           // candles of the confirmed swings

type Rt                     // one trade''')
r('bool  avTd = avDn and not avDn[1]      // ... down\n','''bool  avTd = avDn and not avDn[1]      // ... down
// add-on 4: the MACD line crosses its average line
float mcL  = ta.ema(close, pMf) - ta.ema(close, pMs)
float mcS  = ta.ema(mcL, pMg)
bool  mcU  = mcL > mcS
bool  arU  = pMa ? mcU and not mcU[1] and bar_index > 0 : avTu       // the turn that an arrow needs: up
bool  arD  = pMa ? not mcU and mcU[1] : avTd                          // ... down
// signs: volume of the candles before, last candles against the ones before them
float vS1  = ta.sma(volume, pSv)
float vS2  = ta.sma(volume, pVn)
float vS3  = ta.sma(volume, pVm)
float vSp  = vS1[1]
float vSq  = vS3[pVn]
''')
r('// start of the range, counted back','''float boB  = tfS >= 86400 ? iBo : tfS <= 1800 ? 3.0 : 2.0                                                  // the Best distance (sign BOTH)

// start of the range, counted back''')
r('or nFo or nMt\n','or nFo or nMt or pSt or pBa\n')
r('f_zz(Zz z, bool hi, bool lo) =>','f_zz(Zz z, bool hi, bool lo, float x) =>');r('nd * boX * atrP','nd * x * atrP')
for a in('zN, high >= hiN, low <= loN','zJ, high >= hiJ, low <= loJ','zF, high >= hiF, low <= loF','oN, high >= hiN, low <= loN','oJ, high >= hiJ, low <= loJ'):r('f_zz(%s)'%a,'f_zz(%s, boX)'%a)
r('f_go(Zz z) => not z.ok and ((z.d == -1 and avTu and (not iBoOn or close > z.bo)) or (z.d == 1 and avTd and (not iBoOn or close < z.bo)))','f_go(Zz z, bool u, bool v) => not z.ok and ((z.d == -1 and u and (not iBoOn or close > z.bo)) or (z.d == 1 and v and (not iBoOn or close < z.bo)))')
for a in('zN','zJ','oN','oJ'):r('f_go(%s)'%a,'f_go(%s, arU, arD)'%a)
r('''// place of the price x in a range''','''// ---- signs of v3.1: early arrows, arrows with the Best distance, the main structure (BOS / CHOCH) with its pullback signal
var Zz           zE  = Zz.new()
var Zz           zB  = Zz.new()
var array<label> pLb = array.new<label>()
var int          pAd = 0                         // the last Best arrow: side, candle
var int          pAb = na
var int          pUd = 0                         // the last pullback signal: side, candle
var int          pUb = na
var array<float> bxH = array.new<float>()        // highs, lows, colours of the candles
var array<float> bxL = array.new<float>()
var array<int>   bxS = array.new<int>()
var Sd           cH  = Sd.new(1, cf = array.new<int>())
var Sd           cL  = Sd.new(-1, cf = array.new<int>())
var int          xD  = 0                         // the trend
var float        xAh = na                        // highest / lowest price so far
var float        xAl = na
var float        xHi = na                        // high / low since the last break
var float        xLo = na
var float        uX  = na                        // the leg: its extreme, deep enough, its signal is there
var bool         uP  = false
var bool         uG  = false

// highest high / lowest low after candle b0, to the previous candle (inc = to this one): price, candle
f_xt(int b0, bool up, bool inc) =>
    array<float> a = up ? bxH : bxL
    int   sz = a.size()
    int   n  = inc ? sz - 1 : sz - 2
    float p  = na
    int   b  = na
    if n >= 0
        for j = math.max(0, math.min(b0 - bar_index + sz, n)) to n
            float v = a.get(j)
            if na(p) or (up ? v >= p : v <= p)
                p := v
                b := bar_index - sz + 1 + j
    [p, b]

// a side gets a new level
f_lv(Sd s, float p, int b) =>
    s.p  := p
    s.b  := b
    s.bn := bar_index
    s.w  := na
    s.wb := na
    s.wt := false
    s.wr := na
    true

// this candle in the hunt for the next swing (three pullback candles): the confirmed swing (price, candle) or na
f_tk(Sd s) =>
    float p  = na
    int   b  = na
    bool  pb = (close - open) * s.d < 0
    float x  = s.d == 1 ? high : low
    float y  = s.d == 1 ? low : high
    bool  nw = na(s.q) or (x - s.q) * s.d >= 0
    if not nw and pb
        if s.qn == 0
            s.qn := 1
            s.qr := y
        else if (close - s.qr) * s.d < 0
            if s.qn == 2
                p  := s.q
                b  := s.qb
                nw := true
            else
                s.qn := 2
                s.qr := y
    if nw
        s.q  := x
        s.qb := bar_index
        s.qn := pb ? 1 : 0
        s.qr := pb ? y : na
    if not na(b)
        s.cf.push(b)
        if s.cf.size() > 3000
            s.cf.shift()
    [p, b]

// the side without a level takes the confirmed swing (before the first trend: the newest record high / low)
f_ad(Sd s, float p, int b) =>
    if not na(p) and (xD == 0 ? (s.d == 1 ? p >= xAh : p <= xAl) and na(s.w) and (na(s.p) or p != s.p) : na(s.p))
        f_lv(s, p, b)
    true

// a close beyond the level of side s (o = the other side) = BOS / CHOCH, else its sweep. Returns the new trend, 0 = no break
f_br(Sd s, Sd o) =>
    int ev = 0
    if not na(s.p) and bar_index > s.bn
        int   d = s.d
        float x = d == 1 ? high : low
        float y = d == 1 ? low : high
        if (close - s.p) * d > 0
            ev := d
            int j = s.b - bar_index + bxS.size() - 1
            [rp, rb] = f_xt(j >= 0 and bxS.get(math.max(j, 0)) * d < 0 ? s.b - 1 : s.b, d == -1, true)
            if not na(rp)
                f_lv(o, rp, rb)
            s.p := na
            s.w := na
        else
            if (x - s.p) * d > 0 and (na(s.w) or (x - s.w) * d > 0)
                s.w  := x
                s.wb := bar_index
                s.wt := false
            if not na(s.w) and na(s.wr)
                [rf, rfb] = f_xt(s.b, d == -1, false)
                s.wr := rf
            if xD == d and not na(s.w) and not na(s.wr) and (y - s.wr) * d < 0
                if s.wb == bar_index
                    s.wt := true
                if not s.wt or s.cf.includes(s.wb)
                    f_lv(s, s.w, s.b)
    ev

// a sign at this closed candle
f_sign(int d, string tx, string why, float sl, string who) =>
    float rk = d * (close - sl)
    if rk > 0
        string tH = tx + " " + f_sd(d) + " (" + tfT + " candle " + f_tm(time) + ")\\n" + why + "\\nEntry: open of the next candle, about " + f_px(close) + "   SL " + f_px(sl) + "\\n1R " + f_px(close + d * rk) + "   2R " + f_px(close + d * rk * 2) + "   3R " + f_px(close + d * rk * 3)
        // free lines: our arrow and a follow arrow stand between the candle and the sign
        bool   nF = false
        if nFo and fg.size() > 0
            nF := fg.last().d == d and fg.last().b >= bar_index - 2
        string g0 = xSys ? "\\n\\n\\n\\n\\n" : ""
        string g1 = g0 + (nF ? "\\n\\n\\n" : "")
        string t2 = str.replace_all(tx, " + ", "\\n")
        pLb.push(label.new(time, d == 1 ? low : high, d == 1 ? g1 + t2 : t2 + g1, xloc = xloc.bar_time, yloc = d == 1 ? yloc.belowbar : yloc.abovebar, color = color.new(#000000, 100), style = d == 1 ? label.style_label_up : label.style_label_down, textcolor = d == 1 ? pCb : pCs, size = pSz, tooltip = tH, text_formatting = text.format_bold))
        if pLb.size() > math.max(4, math.min(60, lbF - 170))
            label.delete(pLb.shift())
        if pAl
            alert(tx + " " + f_sd(d) + " " + who + " | close " + f_px(close) + " | SL " + f_px(sl) + " | 1R " + f_px(close + d * rk) + " | 2R " + f_px(close + d * rk * 2) + " | 3R " + f_px(close + d * rk * 3), alert.freq_once_per_bar_close)
    rk

// place of the price x in a range''')
r('''    // main trade: 1. a new Major swing can arm''','''    // v3.1: signs STRONG, VOLUME and BOTH. They only add labels
    if pSt or pVs or pBa
        int    sD = 0                                                   // side of the sign
        string sX = ""
        string sW = ""
        float  sS = na                                                  // its stop
        if pSt or pVs
            f_zz(zE, high >= hiN, low <= loN, iBo)
            if f_go(zE, avTu, avTd)
                zE.ok := true
                int  d  = -zE.d
                bool oS = pSt and tNw == d and high > low and volume >= pSx * vSp and (d == 1 ? high - close : close - low) <= (high - low) * pSc / 100 + syminfo.mintick * 0.001
                bool oV = pVs and (not xAf or tNw == d) and vSq > 0 and vS2 >= pVx * vSq
                if oS or oV
                    sD := d
                    sS := zE.p
                    sX := (oS ? "STRONG" : "") + (oS and oV ? " + " : "") + (oV ? "VOLUME" : "")
                    sW := (oS ? "Volume " + str.tostring(volume / vSp, "0.0") + " x normal, close near the " + (d == 1 ? "high" : "low") + ", the big trend agrees" : "") + (oS and oV ? "\\n" : "") + (oV ? "The last " + str.tostring(pVn) + " candles had " + str.tostring(vS2 / vSq, "0.0") + " x the volume of the " + str.tostring(pVm) + " before" : "")
        if pBa
            // the main structure
            bxH.push(high)
            bxL.push(low)
            bxS.push(close > open ? 1 : close < open ? -1 : 0)
            if bxH.size() > 5000
                bxH.shift()
                bxL.shift()
                bxS.shift()
            xAh := na(xAh) ? high : math.max(xAh, high)
            xAl := na(xAl) ? low : math.min(xAl, low)
            [hp, hb] = f_tk(cH)
            [lp, lb] = f_tk(cL)
            f_ad(cH, hp, hb)
            f_ad(cL, lp, lb)
            int v1 = f_br(cH, cL)
            xD := v1 != 0 ? v1 : xD
            int v2 = f_br(cL, cH)
            xD := v2 != 0 ? v2 : xD
            bool bk = v1 != 0 or v2 != 0
            xHi := bk or na(xHi) ? high : math.max(xHi, high)
            xLo := bk or na(xLo) ? low : math.min(xLo, low)
            // the pullback into the leg, then the average turns back with the trend
            int uS = 0
            float ux = xD == 1 ? xHi : xLo
            float us = xD == 1 ? cL.p : cH.p
            if xD != 0
                if bk or na(uX) or ux != uX
                    uX := ux
                    uP := false
                    uG := false
                else if (ux - us) * xD > 0
                    if ((xD == 1 ? low : high) - (ux - pBp / 100 * (ux - us))) * xD <= 0
                        uP := true
                    if uP and not uG and (xD == 1 ? avTu : avTd)
                        uG  := true
                        uS  := xD
                        pUd := uS
                        pUb := bar_index
            // the arrow with the Best distance
            int aS = 0
            f_zz(zB, high >= hiN, low <= loN, boB)
            if f_go(zB, avTu, avTd)
                zB.ok := true
                aS  := -zB.d
                pAd := aS
                pAb := bar_index
            int  d  = aS != 0 and pUd == aS and bar_index - nz(pUb, -9999) <= pBn ? aS : uS != 0 and pAd == uS and bar_index - nz(pAb, -9999) <= pBn ? uS : 0
            if d != 0 and tNw == d
                int ag = aS == d ? bar_index - pUb : bar_index - pAb
                sS := sD == d ? sS : aS == d ? zB.p : us - d * 0.1 * atr
                sX := (sD == d ? sX + " + " : "") + "BOTH"
                sW := (sD == d ? sW + "\\n" : "") + (aS == d ? "Arrow now, pullback signal " : "Pullback signal now, arrow ") + str.tostring(ag) + " candles ago, the big trend agrees"
                sD := d
        if sD != 0
            f_sign(sD, sX, sW, sS, who)
    // main trade: 1. a new Major swing can arm''')
r('(with add-on 7 many','(with add-on 7 of v3.0 many')
o=sys.argv[1] if len(sys.argv)>1 else R+'Major_Minor_Signals_by_EnthraX_v3.1.txt';open(o,'w',encoding='utf-8').write(s)
