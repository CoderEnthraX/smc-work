# v1.11 -> v1.12: the CONT stop limit is measured from the real entry (open of the next candle), not from the close before it
import os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..');s=open(R+'/Major_Minor_Signals_by_EnthraX_v1.11.txt',encoding='utf-8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
rep('EnthraX v1.11','EnthraX v1.12',3)
rep('"Entry to SL, measured from the close of the candle before the entry. 25 = half of the target. A bigger stop = no CONT."','"Entry (the open of the next candle) to SL. 25 = half of the target. A bigger stop = no CONT. Example: entry 1.14570, SL 1.14433 = 13.7 pips = allowed."')
rep('''if coD != 0
    mt  := Trd.new(coD''','''if coD != 0
    if iCoX == 0 or coD * (open - coS) <= iCoX * pipA + syminfo.mintick * 0.001          // the stop is measured from the real entry
        mt := Trd.new(coD''')
rep('''        bool  c2 = iCoX == 0 or sB * (close - cW) + iSl * pipA <= iCoX * pipA + syminfo.mintick * 0.001
''','')
rep('if c1 and c2 and sB','if c1 and sB')
rep('" | entry at the open of the next candle, now "','" | entry at the open of the next candle" + (iCoX == 0 ? "" : " (if the stop is at most " + str.tostring(iCoX) + " pips)") + ", now "')
open(R+'/Major_Minor_Signals_by_EnthraX_v1.12.txt','w',encoding='utf-8').write(s);print(len(s.split('\n')),'lines')
