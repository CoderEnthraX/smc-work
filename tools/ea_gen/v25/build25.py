import re
S='/home/user/smc-work/SMC_Fractal_Strategy_by_EnthraX_v2.4.txt'
t=open(S).read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
r('// SMC Fractal Strategy by EnthraX - v2.4 (Dec 2026; fix 3: the calculation rebuilt for speed, one request, a time limit): order flow options',
  '// SMC Fractal Strategy by EnthraX - v2.5 (Dec 2026): a setup ends at the next BOS of its CHOCH timeframe (checkbox, ON), the 2nd CHOCH must come from a new swing made after the 1st CHOCH, the trade label shows the signal date and time; v2.4 (fix 3: the calculation rebuilt for speed, one request, a time limit) = order flow options')
r('"SMC Fractal Strategy by EnthraX v2.4", "SMC FS2.4c"','"SMC Fractal Strategy by EnthraX v2.5", "SMC FS2.5"')
r('"SMC Fractal Strategy v2.4c | leg "','"SMC Fractal Strategy v2.5 | leg "')
r('''vwN    = input.int(6, "  - the bounce was within the last N candles", minval = 1, maxval = 50, group = gD)
''','''vwN    = input.int(6, "  - the bounce was within the last N candles", minval = 1, maxval = 50, group = gD)
iEnd   = input.bool(true, "A setup ends at the next BOS of its CHOCH timeframe", group = gD, tooltip = "ON: an order waits only for the leg of its own CHOCH. Example: a 15m CHOCH down gives a sell limit; price does not come back to it and makes a 15m BOS down -> the order is cancelled and that setup is over (a new CHOCH at the POI can start a new one).\\n\\nThe same for the 2nd CHOCH: a BOS on its timeframe ends the entries of the 2nd CHOCH.\\n\\nOFF (as in v2.4): every BOS moves the entry to the newest leg, so an old signal can still trade days later.")
''')
r('''    bool   i1 = false
    array<Zn> gz

// an order''','''    bool   i1 = false
    array<Zn> gz
    // close time of the 1st / 2nd CHOCH candle
    int    tc
    int    tc2

// an order''')
r('''    float  tpP
    bool   vb = false
''','''    float  tpP
    bool   vb = false
    int    ts
''')
r('''    label  lE
    line   lP
''','''    label  lE
    line   lP
    int    ts
''')
r('f_r0(int k, int d, bool sg, float sp, int st, bool in1) =>','f_r0(int k, int d, bool sg, float sp, int st, bool in1, int tc) =>')
r('i1 = in1, gz = gz)','i1 = in1, gz = gz, tc = tc)')
r('f_r0(k, d, sg, sp, st, kind == 4)','f_r0(k, d, sg, sp, st, kind == 4, v.t)')
r('''    // a BOS with a reaction leg renews its entries (kind 3 = a BOS of the internal structure)
    if kind == 1 or kind == 3
        for r in RC
            if r.on and r.d == d
                if k == r.k1 and r.i1 == (kind == 3)
                    r.k2 := -1
                    f_spt(r, 0)
                else if k == r.k2 and kind == 1
                    f_spt(r, 2)
''','''    // a BOS with a reaction leg ends the setup, a BOS of the 2nd CHOCH's timeframe its entries ('A setup ends ...' OFF: it renews them; kind 3 = a BOS of the
    // internal structure)
    if kind == 1 or kind == 3
        for r in RC
            if r.on and r.d == d
                if k == r.k1 and r.i1 == (kind == 3)
                    if iEnd
                        r.rOff()
                    r.k2 := -1
                    f_spt(r, 0)
                else if k == r.k2 and kind == 1
                    if iEnd
                        r.k2 := -1
                    f_spt(r, 2)
''')
r('''    // a CHOCH with the leg: the 2nd CHOCH of a running reaction and / or a new reaction
    if (kind''','''    // a CHOCH with the leg: the 2nd CHOCH of a running reaction (its swing candle opened after the 1st CHOCH) and / or a new reaction
    if (kind''')
r('''and (sg or not iSg2) and st > r.t and f_r2(r, k, sp, st)
                r.k2   := k
''','''and (sg or not iSg2) and st - timeframe.in_seconds(f_tfS(k)) * 1000 >= r.tc and f_r2(r, k, sp, st)
                r.k2   := k
                r.tc2  := v.t
''')
r('''// the trade's boxes and labels: red''','''// signal date and time (India) of a CHOCH entry
f_sTx(int ts) =>
    na(ts) ? "" : " | signal " + str.format_time(ts, "dd MMM HH:mm", IST)

// the trade's boxes and labels: red''')
r('t.lE := label.new(time_close, t.en, t.txt + " " + f_px(t.en),','t.lE := label.new(time_close, t.en, t.txt + " " + f_px(t.en) + f_sTx(t.ts),')
r('t.lE.set_text(t.txt + " " + f_px(t.en) + " | closed " + f_px(xp))','t.lE.set_text(t.txt + " " + f_px(t.en) + f_sTx(t.ts) + " | closed " + f_px(xp))')
r('txt = o.txt, m = fm, p = fp)','txt = o.txt, m = fm, p = fp, ts = o.ts)')
r('''(r.d == 1 ? "BUY " : "SELL ") + TYN.get(bt) + " | " + f_rTx(r))
''','''(r.d == 1 ? "BUY " : "SELL ") + TYN.get(bt) + " | " + f_rTx(r), ts = LVT.get(bt) == 1 ? r.tc : r.tc2)
''')
r('(o.hasP ? " | TP1 " + f_px(o.tpP) : "")','(o.hasP ? " | TP1 " + f_px(o.tpP) : "") + f_sTx(o.ts)')
open('new25.txt','w').write(t); print(len(t),t.isascii())
