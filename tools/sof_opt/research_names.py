import replay as RP
ITEMS = [('of', j) for j in range(15) if j != 10] + [('P', j) for j in range(6)] + [('x', k) for k in ('dpPt', 'haPt', 'sgPt', 'ctPt', 'pbPt', 'hpPt')]
NM = {('of', j): n for j, n in enumerate(['Volume spike', 'Absorption', 'Exhaustion', 'Strong delta', 'Delta divergence', 'Stopping volume', 'Effort vs result',
      'No supply / demand', 'Delta flip', 'Imbalance stacking', 'Footprint', 'MFI divergence', 'OBV divergence', 'RSI divergence', 'HTF bias'])}
NM.update({('P', j): n for j, n in enumerate(['Chart order block', 'Chart FVG', 'HTF zone', 'Swing sweep', 'Day/week/month sweep', 'Equal highs/lows sweep'])})
NM.update({('x', 'dpPt'): 'Deep (pullback line)', ('x', 'haPt'): 'HTF trend agrees', ('x', 'sgPt'): 'Strong leg', ('x', 'ctPt'): 'CONT type',
           ('x', 'pbPt'): 'PB type', ('x', 'hpPt'): 'HTF PB type'})
def get(P, it):
    t, j = it
    return P[RP.OFP[j]] if t == 'of' else P['P'][j] if t == 'P' else P[j]
