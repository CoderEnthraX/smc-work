# combo.py cs  -> trades of the chosen settings for that chart (simple 2R + research 2R pick), saved to combo_<cs>.pkl
import sys, json, numpy as np, pickle, search as S, replay as RP
cs = int(sys.argv[1]); ev = S.Ev(cs, 'base')
rob = pickle.load(open('robust_%d.pkl' % cs, 'rb')); res = pickle.load(open('research_%d.pkl' % cs, 'rb'))
out = {}
for s in rob.get('simple', []):
    P = json.loads(json.dumps(dict(RP.DEF))); P['kz'] = 'none'; P.update(R=s['R'], bf=s['bf'], scMin=s['scMin'], ofMin=s['ofMin'])
    x = ev.run(P)
    if x: tr, g = x; out['simple %sR' % s['R']] = dict(t=ev.r['T'][tr['I']] + cs, g=g, d=tr['D'], held=tr['held'], P=P)
for b in res['best']:
    x = ev.run(b['P'])
    if x: tr, g = x; out['tuned %sR bf%s' % (b['R'], b['bf'])] = dict(t=ev.r['T'][tr['I']] + cs, g=g, d=tr['D'], held=tr['held'], P=b['P'])
pickle.dump(out, open('combo_%d.pkl' % cs, 'wb')); print(cs, {k: len(v['g']) for k, v in out.items()})
