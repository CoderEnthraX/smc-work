# after_runs.py - the last checks, 4 at a time: live drawing (live_v2.py), force close (fcchk2.py), how often it trades
# (rates2.py). Output: live_v2.log, fc2.log, rates2.log (one block / JSON line per run).
import subprocess, json, sys, os
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
ALL = dict(iEA=True, iEB=True, iEC=True, iED=True, iEE=True, iEF=True, iEG0=True, iEG1=True, iEG2=True)
J = []
for cs, date, n, ov in [
    (900, '2024-05-06', 6000, dict(ALL, iSg1=False, iSg2=False, iMulti=True, iBeOn=True, iPcOn=True, iTrOn=True)),
    (900, '2025-01-06', 6000, {}),
    (300, '2025-03-03', 8000, dict(ALL, iSg1=False)),
    (60, '2025-03-03', 20000, dict(ALL, iSg1=False, iLegTf='15m', iPcOn=True)),
    (3600, '2023-06-05', 3000, dict(ALL, iLegTf='4h')),
    (14400, '2021-03-01', 2500, dict(ALL)),
    (86400, '2021-01-11', 1200, dict(ALL, iSg1=False)),
    (900, '2021-01-04', 135890, dict(ALL, iSg1=False, iSg2=False, iMulti=True)),
]:
    J.append(('live_v2.log', ['python3', 'live_v2.py', str(cs), date, str(n), json.dumps(ov)]))
J.append(('fc2.log', ['python3', 'fcchk2.py', '900', '2021-01-04', '135890', json.dumps(dict(ALL, iSg1=False, iSg2=False, xFcOn=True, xFcT='02:10', xFriOn=True, xFriT='15:50'))]))
J.append(('fc2.log', ['python3', 'fcchk2.py', '60', '2024-04-01', '150000', json.dumps(dict(ALL, iSg1=False, iLegTf='15m', xFcOn=True, xFcT='03:00', xFriOn=True))]))
for l in open(os.path.join(HERE, 'rates2_list.sh')):
    if l.startswith('python3 rates2.py'):
        import shlex
        J.append(('rates2.log', shlex.split(l)))


def go(job):
    log, argv = job
    r = subprocess.run(argv, cwd=HERE, capture_output=True, text=True)
    out = (r.stdout.strip() + ('\n' + r.stderr.strip()[-1500:] if r.returncode else '')).strip()
    with open(os.path.join(HERE, log), 'a') as f:
        f.write(('# ' + ' '.join(argv[1:]) + '\n' if log == 'fc2.log' else '') + out + '\n')
    return log, r.returncode


if __name__ == '__main__':
    for lg in ('live_v2.log', 'fc2.log', 'rates2.log'):
        open(os.path.join(HERE, lg), 'w').close()
    with ThreadPoolExecutor(int(os.environ.get('NP', '4'))) as ex:
        for log, rc in ex.map(go, J):
            print(log, rc, flush=True)
    print('ALL DONE')
