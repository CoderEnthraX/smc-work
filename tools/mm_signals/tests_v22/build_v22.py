# v2.2 from v2.1 (the SEPARATE test line): the v1.11 + v1.12 corrections (their own build scripts) + 'Strong rule' Strict / Medium / Loose
import os
T=os.path.dirname(os.path.abspath(__file__))+'/../';R=T+'../../';s=open(R+'Major_Minor_Signals_by_EnthraX_v2.1.txt',encoding='utf-8').read()
b=open(T+'tests21/build21.py').read();G={'s':s};b=b[b.index('def r('):b.rindex("open(R+'Major")];exec(b,G);s=G['s']
b=open(T+'tests22/build22.py').read();G={'s':s};b=b[b.index('def rep('):b.rindex("open(R+'/Major")].replace("rep('EnthraX v1.11','EnthraX v1.12',3)\n",'');exec(b,G);s=G['s']
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
def cut(a,b,new):
    global s
    assert s.count(a)==1,(s.count(a),a);i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
s=s.replace('EnthraX v2.1','EnthraX v2.2');r('"MM v2.1"','"MM v2.2"');r('switches for main system / trend / strong signals (top)','switches for main system / trend / strong signals + strong rule (top)')
cut('bool   xSt  = input','\nstring G1 = ','''bool   xSt  = input.bool(false, "Strong trend signals", group = G0, tooltip = "The best trend signals (label with the text Strong), also from the candles of YOUR chart. They also need:\\n- Year: a move of at least 0.8 normal years against the close of 250 days ago\\n- Calm: the days of the last 14 days are small against those of the last 250 days\\n- Place: price is on average near the top (SELL: the bottom) of 8 ranges from today to 200 days\\n\\nHow strict Calm and Place are: the setting below.\\n\\nThey come in groups, with long pauses.")
string xSr  = input.string("Strict", "Strong rule", options = ["Strict", "Medium", "Loose"], group = G0, tooltip = "How hard it is to become a Strong signal. Looser = more signals, but fewer of them win.\\n\\nStrict: Calm below 1.00, Place in the top 13% (SELL: bottom 13%)\\nMedium: Calm below 1.20, the same Place\\nLoose: Calm below 1.20, Place in the top 30% (SELL: bottom 30%)\\nThe Year check is the same for all.\\n\\nTested only on GOLD. Reached 1R / 2R / 3R, signals a month:\\n\\n15m (2005 to 2026)\\nStrict 67 / 55 / 46%, 3\\nMedium 65 / 52 / 44%, 4\\nLoose 63 / 50 / 42%, 8\\n\\n5m (only 2022 to 2026, very good years)\\nStrict 65 / 53 / 47%, 8\\nMedium 63 / 52 / 46%, 13\\nLoose 61 / 50 / 44%, 24\\n\\n1m (only 2022 to 2026)\\nStrict 57 / 43 / 36%, 34\\nMedium 57 / 43 / 36%, 52\\nLoose 55 / 40 / 34%, 103\\n\\nThey come in groups: many months have none. In 2026 (to October) Strict had none, on 15m Medium had 29 and Loose 41. In some years Loose was bad: 2016 and 2021 on 15m, fewer than 1 in 10 reached 2R.\\n\\nA normal trend signal that becomes Strong moves from the switch 'Trend signals' to 'Strong trend signals'.")
''')
r('string sDf  = tOk ? "1D" : timeframe.period\n','''string sDf  = tOk ? "1D" : timeframe.period
float  sCa  = xSr == "Strict" ? 1.0 : 1.2                            // strong rule: Calm must be below this
float  sPl  = xSr == "Loose" ? 0.2 : 0.37                            // strong rule: Place at least this (0.37 = top 13%, 0.2 = top 30%)
''')
r('vC < 1 and nS * vS >= 0.37','vC < sCa and nS * vS >= sPl')
r('''"   Place " + str.tostring((vS + 0.5) * 100, "0") + "%"
''','''"   Place " + str.tostring((vS + 0.5) * 100, "0") + "%" + (sg1 ? "\\nStrong rule: " + (vC < 1 and nS * vS >= 0.37 ? "passes Strict" : nS * vS >= 0.37 ? "passes Medium, not Strict" : "passes only Loose") : "")
''')
r('bool   c4 = vC < 1\n','bool   c4 = vC < sCa\n');r('dr * vS >= 0.37','dr * vS >= sPl')
r('" + f_sx(rcS) : "")\n','" + f_sx(rcS) : "") + "\\n\\nStrong rule: " + xSr\n') if s.count('" + f_sx(rcS) : "")\n')==1 else r('f_sx(rcS) : "")\n','f_sx(rcS) : "") + "\\n\\nStrong rule: " + xSr\n')
r('must be below 1.00"','must be below " + str.tostring(sCa, "0.00") + " (Strong rule: " + xSr + ")"')
r('BUY: at least 87%. SELL: at most 13%"','BUY: at least " + str.tostring((0.5 + sPl) * 100, "0") + "%. SELL: at most " + str.tostring((0.5 - sPl) * 100, "0") + "% (Strong rule: " + xSr + ")"')
r('"All strong signals since " +','"All strong signals (rule: " + xSr + ") since " +')
# 3h EURUSD 30 Dec 2026 21:30 IST: the original took a CONT with a stop of 26.0 pips -> limit 30 (true limit between 26.0 and about 65)
r('input.float(25, "CONT: biggest stop','input.float(30, "CONT: biggest stop');r('25 = half of the target. A bigger stop = no CONT. Example: entry 1.14570, SL 1.14433 = 13.7 pips = allowed.','A bigger stop = no CONT. Example: entry 1.06189, SL 1.05929 = 26 pips = allowed.')
assert 'v2.1' not in s and 'v1.1' not in s
open(R+'Major_Minor_Signals_by_EnthraX_v2.2.txt','w',encoding='utf-8').write(s);print(len(s.split('\n')),'lines',s.count('= input.'),'inputs')
