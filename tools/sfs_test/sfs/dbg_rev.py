import sys; sys.path.insert(0, '.')
import cmp_ind as C, sfsrun as S, ofrun as O, indep as I, ref as R
ov = dict(iHtf='1h', iMtf='5m', iWit=False, xRev=True, iTgL='Middle leg', iTgM='Whichever comes first', iRR=2.0, iSgM=False, iSg1=False, iSg2=False)
n0 = O.find_index(60, '2022-06-01'); n = 50910
env, d, br = S.make(60, n0, n, ov)
g = env.g
log = []
def hook(env_, i, fills):
    if i >= 50880:
        log.append((i, fills, list(br.calls), [(t.eid, t.d, t.q, t.px) for t in br.open], len(br.closed), [ (o) for o in g['loId']], g['R'].trades, g['R'].uid))
S.run(env, d, br, n, hook)
for x in log: print(x)
