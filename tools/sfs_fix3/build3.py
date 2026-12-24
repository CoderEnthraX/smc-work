import re,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
t=open('new2.txt').read()
P=lambda n: open('p/'+n+'.pine').read()
def rep(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:110]); t=t.replace(a,b)
def cut(a,b,new):
    global t
    assert t.count(a)==1,(t.count(a),a); i=t.index(a); j=t.index(b,i+len(a)); t=t[:i]+new+t[j:]
def get(a,b):
    assert t.count(a)==1,(t.count(a),a); i=t.index(a); j=t.index(b,i+len(a)); return t[i:j]
BAR='// =====================================================================\n'
# ---- header
rep('fix 2: again much less calculation work, smaller candles read only for the newest part of the chart','fix 3: the calculation rebuilt for speed, one request, a time limit')
rep('"SMC FS2.4b"','"SMC FS2.4c"')
rep('calc_on_every_tick = false, process_orders_on_close = false)','calc_on_every_tick = false, process_orders_on_close = false, dynamic_requests = false)')
rep('//   the 1-2 timeframes below it come from intrabar data (request.security_lower_tf).','//   the 1-2 timeframes below it come from smaller candles (request.security_lower_tf), only for the newest part of the chart.')
# ---- inputs
cut('iLtN   = input.int(','\ngB = ',P('inputs_speed'))
# ---- constants, request
cut('int csec = timeframe.in_seconds()\n','if barstate.isfirst\n',P('const'))
cut('// intrabar candles of the timeframes below the chart',BAR+'// TYPES',P('request')+'\n')
# ---- types
old_tier=get('// the internal (iBOS / iCHOCH, inside the main leg)','// the main structure engine of one timeframe; o / h')
cut('// a main structure level (ceiling / floor); sg','    float  rx\n    float  runX\n',P('types_a')+old_tier+P('types_eng'))
rep('    line   h50\n    float  hY\n','    line   h50\n    float  hY\n    // the newest minor swing highs / lows of the leg timeframe (entry A)\n    array<float> mH\n    array<float> mL\n')
# ---- state
cut('f_eNew(int k) =>\n','var int[]   UID = array.from(0)',P('state'))
rep('var Of      OF  = Of.new(','f_ofNew() =>\n    Of.new(')
rep('fV = array.new_float())\n// the POI parts','fV = array.new_float())\nvar Of OF = f_ofNew()\n// the POI parts')
# ---- engine
old_t2=get('// at a new anchor: the first stored swing after it that the close has not passed becomes the level\n','// liquidity of the left leg (candles after S, before X)')
old_t2=old_t2.replace('            if e.k == kG and (inn ? dInn : dInt)\n','            if full and e.k == kG and (inn ? dInn : dInt)\n')
assert 'if full and e.k == kG' in old_t2
assert old_t2.count('f_swpConf(d == 1 ? e.pvHB : e.pvLB, l.swpB)')==1
old_t2=old_t2.replace('f_swpConf(d == 1 ? e.pvHB : e.pvLB, l.swpB)','array.includes(d == 1 ? e.pvHB : e.pvLB, l.swpB)')
cut(BAR+'// MAIN STRUCTURE ENGINE',BAR+'// THE G LEG, LIQUIDITY, RETRACEMENT, REACTIONS',P('engine')+'\n'+P('tiers')+P('tiers1b')+P('tiers2')+'\n'+old_t2+P('liq')+P('engine2')+'\n'+P('zones'))
# ---- the leg and the reactions
rep('            LG.rSt := e.t\n','            LG.rSt := f_bTm(e, e.n)\n')
rep('            LG.lqN := true\n','            LG.lqN := true\n            LG.lqB := f_base(e.n)\n')
cut('// the lowest timeframe candle of a moment: the G candle forming now','// a zone of the leg\'s side reaching its 50% zone','')
cut('f_inLeg(Zn z, int d, float lo, float hi) =>\n','// did the retracement reach','''f_inLeg(Zn z, float lo, float hi) =>
    (iFvg or (iOb and z.ob)) and math.max(z.ne, z.fe) >= lo and math.min(z.ne, z.fe) <= hi

'''+P('zhit'))
cut('// one event in time order\nf_event(','    int ld = LG.d\n    line mk','''// one event in time order
f_event(Ev v) =>
    int   k    = v.k
    int   d    = v.d
    int   kind = v.kind
    bool  sg   = v.sg
    float sp   = v.sp
    int   st   = v.st
''')
rep('f_mark(k, d, kind, sg, t, bp, bt, wk)','f_mark(k, d, kind, sg, v.t, v.bp, v.bt, v.wk)',3)
rep('            LG.rSt := t\n','            LG.rSt := v.t\n')
# zones: the lists of one direction, edges kept in the zone
t=t.replace('f_inLeg(z, d, lo, hi)','f_inLeg(z, lo, hi)').replace('f_inLeg(z, r.d, lo, hi)','f_inLeg(z, lo, hi)')
a=t.index('// THE G LEG, LIQUIDITY, RETRACEMENT, REACTIONS')
u=t[a:]
u=re.sub(r'f_ne\((\w+)\)',r'\1.ne',u); u=re.sub(r'f_fe\((\w+)\)',r'\1.fe',u)
t=t[:a]+u
i=t.index('f_r2(Rc r, int k'); j=t.index('f_spt(Rc r',i)
r2=t[i:j]
x='''                for z in ZT.get(p).z
                    if f_inLeg(z, lo, hi) and z.te < st and (sp - z.ne) * r.d <= 0
                        ok := true
'''
assert r2.count(x)==1 or print(r2)
r2=r2.replace(x,'''                if p < kG and not zAll
                    ok := f_zHit(p, r.d, lo, hi, sp, st)
                else
                    for z in f_zl(p, r.d)
                        if f_inLeg(z, lo, hi) and z.te < st and (sp - z.ne) * r.d <= 0
                            ok := true
''')
t=t[:i]+r2+t[j:]
t=t.replace('for z in ZT.get(p).z','for z in f_zl(p, d)')
assert t.count('ZT.get(kG).z\n')==1 and 'f_ne(' not in t and 'f_fe(' not in t
# ---- order flow: the tap states of both sides
i=t.index('f_tapQ(Cd c) =>'); j=t.index('// one completed candle: zones, the sweep check',i)
b=t[i:j]
b0,b1=b.split('    for z in ZT.get(kG).z\n'); b1,b2=b1.split('    true\n')
assert b2.strip()==''
b=b0+'    for i = 0 to 1\n        for z in f_zl(kG, 1 - 2 * i)\n'+''.join('    '+x+'\n' for x in b1.rstrip('\n').split('\n'))+'    true\n\n'
t=t[:i]+b+t[j:]
# ---- a candle, a moment, the path, the higher and smaller candles
cut('// one completed candle: zones, the sweep check',BAR+'// MONEY: risk, floor',P('comp')+'\n')
# ---- money: worked out only when something changed or is switched on
cut('var float xEqHi = strategy.initial_capital\n','// force close: a force moment',"""// equity (closed trades), the risk of the next trade, the account floor: they change only when a trade closes
var float xEq    = strategy.initial_capital
var float xEqHi  = strategy.initial_capital
var float xRisk  = 0.0
var bool  xFlBlk = false
var int   xNcQ   = -1
if strategy.closedtrades != xNcQ
    xNcQ  := strategy.closedtrades
    xEq   := strategy.initial_capital + strategy.netprofit
    xEqHi := math.max(xEqHi, xEq)
    xRisk := xRkM == "Fixed amount" ? xRkA : xEq * xRkP / 100
    if xFlOn
        float cu = xEq - (strategy.initial_capital - xFlMost + xFlLock / 100 * math.max(0, xEqHi - strategy.initial_capital))
        xFlBlk := cu <= 0
        xRisk  := math.min(xRisk, math.max(0, cu) * xFlPct / 100)
// pause after losses, daily limit (day number in IST = UTC + 5:30)
var int xNc = 0
var int xRun = 0
var int xPause = 0
var bool xPauseToday = false
var bool xPsDay = false
var float xDay0 = strategy.initial_capital
var int xDkL = na
bool xDlBlk = false
if xPsOn or xDlOn
    int xDk = int((time + 19800000) / 86400000)
    if na(xDkL) or xDk != xDkL
        xDkL  := xDk
        xDay0 := xEq
        xPauseToday := false
        int dw = dayofweek(time, IST)
        bool wkd = dw != dayofweek.saturday and dw != dayofweek.sunday
        // a paused day: every day while days are left; only Monday - Friday use up a day
        xPsDay := xPause > 0
        if xPause > 0 and wkd
            xPause -= 1
    // losses in a row (trades that close during a pause are not counted; a trade at exactly 0 changes nothing)
    if xPsOn and strategy.closedtrades > xNc
        for i = xNc to strategy.closedtrades - 1
            float pr = strategy.closedtrades.profit(i)
            if not xPauseToday and not xPsDay
                if pr < 0
                    xRun += 1
                    if xRun >= xPsN
                        xPauseToday := true
                        xPause := xPsD
                        xRun := 0
                else if pr > 0
                    xRun := 0
        xNc := strategy.closedtrades
    xDlBlk := xDlOn and xEq - xDay0 <= -xDlA
""")
cut('if xFcOn and xFcM >= 0 and not na(time_close)\n','var int xFrM = ',"""if xFcOn
    if xFcM >= 0 and not na(time_close)
        int f1 = int((time_close + 19800000) / 86400000) * 86400000 - 19800000 + xFcM * 60000
        int f0 = f1 > time_close ? f1 - 86400000 : f1
        xFc := f0 > (na(xPc) ? time : xPc)
    xPc := time_close
""")
# ---- the main part
cut(BAR+'// THIS CHART CANDLE',BAR+'// ORDERS',P('low')+P('main'))
# ---- orders: only when there is something to do
rep('bool LIVE = bar_index >= last_bar_index\n','bool LIVE = bar_index >= last_bar_index\n// entries held back by the VWAP filter\nvar Od[] CV  = array.new<Od>()\n')
rep('    Eng e = EN.get(kG)\n    array<float> src = d == -1 ? e.msHP : e.msLP\n','    array<float> src = d == -1 ? LG.mH : LG.mL\n')
a=t.index('// 1. trades closed since the last candle, then the fills')
b=t.index(BAR+'// DISPLAY')
u=t[a:b].rstrip('\n')
def r1(x,y,n=1):
    global u
    assert u.count(x)==n,(u.count(x),x[:90]); u=u.replace(x,y)
r1('Od[] CV = array.new<Od>()\n','CV.clear()\n')
r1('bool vwB = not vwOn or (OF.n - OF.bU < vwN and OF.wS == 1)\nbool vwS = not vwOn or (OF.n - OF.bD < vwN and OF.wS == -1)\nbool gPend = EN.get(kG).pend\n','')
u=''.join(('    '+x if x.strip() else x)+'\n' for x in u.split('\n'))
t=t[:a]+"""bool vwB = not vwOn or (OF.n - OF.bU < vwN and OF.wS == 1)
bool vwS = not vwOn or (OF.n - OF.bD < vwN and OF.wS == -1)
bool gPend = run and EN.get(kG).pend
// nothing to do without a reaction, a tap, a waiting order or a trade (entries A and G0 need only the leg)
if run and (RC.size() > 0 or WO.size() > 0 or WK.size() > 0 or TQ.size() > 0 or nOp > 0 or strategy.opentrades > 0 or strategy.closedtrades > xNcF or ((iEA or iEG0) and LG.d != 0) or LIVE)
"""+u+'\n'+t[b:]
# ---- display
rep('TFN.get(kS)','TFN.get(kC)')
rep('SMC Fractal Strategy v2.4 | leg ','SMC Fractal Strategy v2.4c | leg ')
i=t.index('        TB.cell(1, r + 5, nL == 0 ?'); j=t.index('\n',i)
t=t[:i]+"""        TB.cell(1, r + 5, (nL == 0 ? "all timeframes from the chart's candles" : "smaller candles (" + TFN.get(kB) + ") and trades from " + (na(dA0) ? "- none" : str.format_time(dA0, "yyyy-MM-dd", IST))) + " | worked out " + str.tostring(last_bar_index - goB + 1) + " of " + str.tostring(last_bar_index + 1) + " candles in " + str.tostring(nz(ck1, timenow - ck0) / 1000, "#.#") + " s", text_color = goB > 0 ? color.orange : color.gray, text_size = tsz, text_halign = text.align_left)"""+t[j:]
t=t.rstrip('\n')+'\n'+P('clock')
open('new3.txt','w').write(t)
U=set(re.findall(r'\b(f_\w+)\(',re.sub(r'//.*|"[^"]*"','',t)))-set(re.findall(r'^(?:method )?(f_\w+)\(',t,re.M))
assert not U,('not declared',U)
D_=[n for n in re.findall(r'^(?:method )?(\w+)\(.*=>$',t,re.M) if len(re.findall(r'\b'+n+r'\(',t))==1]
print('never called:',D_)
print(len(t.split('\n')),'lines',len(t),'bytes; ascii',all(ord(c)<128 for c in t))
