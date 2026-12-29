# v1.4 = v1.3 + an opposite Major swing replaces the running main trade (at the close that places its order)
S='/home/user/smc-work/Major_Minor_Signals_by_EnthraX_v1.3.txt';D=S.replace('v1.3','v1.4')
s=open(S,encoding='utf-8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
s=s.replace('v1.3','v1.4')
r('2 = target reached, 3 = stopped','2 = target reached, 3 = stopped, 4 = replaced by the next Major swing')
r('''    // 3. a new order: the candle closes through a round number
    if na(mt)
''','''    // 3. a new order: the candle closes through a round number; a swing on the other side also replaces a running trade
    bool fre = na(mt)
    if not fre
        fre := mt.st == 1 and mt.d == zJ.d
    if fre
''')
r('''            if rn or nw.d * (nw.tp - nw.en) > 0
                mt := nw
''','''            if rn or nw.d * (nw.tp - nw.en) > 0
                if not na(mt)
                    aT := "MAIN " + f_sd(mt.d) + " " + who + " " + f_px(mt.en) + " replaced by a new Major swing"
                    mt.st := 4
                    ml := mt
                mt := nw
''')
r('(ml.st == 2 ? "TP HIT" : "SL HIT")','(ml.st == 2 ? "TP HIT" : ml.st == 4 ? "REPLACED (new Major swing)" : "SL HIT")')
r('st == 2 ? "TP HIT" : "SL HIT"\n','st == 2 ? "TP HIT" : st == 4 ? "REPLACED (new Major swing)" : "SL HIT"\n')
r('It does not need the arrow.','It does not need the arrow. A new order after a Major swing on the other side also replaces a trade that is still running.')
open(D,'w',encoding='utf-8').write(s)
