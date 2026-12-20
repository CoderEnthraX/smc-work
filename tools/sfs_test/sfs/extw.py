# weighted external elements per function (TradingView CE10116: limit 254; int / float / bool count 2, others 1)
import re, sys
sys.path.insert(0, 'ob'); sys.path.insert(0, 'm6')
from tok import strip
import extf
ID = re.compile(r'(?<![\w.])([A-Za-z_]\w*)(?!\w)')
STRX = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'')
def run(path):
    src = [strip(l) for l in open(path, encoding='utf-8').read().split('\n')]
    w = {}
    for l in src:
        if not l.strip() or l[0].isspace(): continue
        m = re.match(r'^(?:var\s+|varip\s+)?(?:([A-Za-z_][\w.]*(?:<[^>]*>)?(?:\[\])?)\s+)?([A-Za-z_]\w*)\s*=[^=>](.*)$', l)
        if not m or m.group(2) in ('if', 'for', 'while', 'switch'): continue
        ty, nm, rhs = m.group(1), m.group(2), m.group(3)
        if ty in ('int', 'float', 'bool'): wt = 2
        elif ty: wt = 1
        elif re.match(r'\s*input\.(bool|int|float)\b', rhs): wt = 2
        elif re.match(r'\s*input\.', rhs): wt = 1
        elif re.match(r'\s*"', rhs): wt = 1
        else: wt = 2
        w[nm] = wt
    # reuse extf's parse for functions / uses
    funcs = {}; cur = None
    for l in src:
        if not l.strip(): continue
        if not l[0].isspace():
            m = re.match(r'^(?:method\s+)?([A-Za-z_]\w*)\s*\((.*)\)\s*=>(.*)$', l)
            if m: cur = m.group(1); funcs[cur] = {'params': m.group(2), 'body': [m.group(3)]}; continue
            cur = None
        elif cur: funcs[cur]['body'].append(l)
    memo = {}
    def uses(f, stack=()):
        if f in memo: return memo[f]
        if f in stack: return set()
        body = STRX.sub(' ', ' '.join(funcs[f]['body']))
        names = set(ID.findall(body))
        params = set(re.findall(r'([A-Za-z_]\w*)\s*(?:,|$)', funcs[f]['params']))
        out = {n for n in names if n in w and n not in params}
        for n in names:
            if n in funcs and n != f: out |= uses(n, stack + (f,))
        memo[f] = out
        return out
    rows = []
    for f, d in funcs.items():
        ps = [p.strip() for p in re.split(r',(?![^<]*>)', d['params']) if p.strip()]
        pw = sum(2 if p.split()[0] in ('int', 'float', 'bool') else 1 for p in ps)
        u = uses(f)
        rows.append((sum(w[n] for n in u) + pw, f, len(u), pw))
    rows.sort(reverse=True)
    for r in rows[:8]: print('%4d  %-12s globals %3d  params %2d' % r)
run(sys.argv[1])
