# local names that hide a global one or an outer local one
import re,sys
def run(f):
    L=open(f,encoding='utf-8').read().split('\n');pat=re.compile(r'^\s*(?:var |varip )?(?:(?:int|float|bool|string|color|label|line|box|table|array<\w+>|[A-Z]\w+)\s+)([A-Za-z_]\w*)\s*=(?!=|>)')
    G=set();out=set()
    for l in L:
        if l[:1]!=' ':
            m=pat.match(l)
            if m:G.add(m.group(1))
            m=re.match(r'^\[(.*?)\] *=',l)
            if m:G|={x.strip() for x in m.group(1).split(',')}
    st=[]
    for n,l in enumerate(L,1):
        if not l.strip() or l.strip().startswith('//'):continue
        ind=len(l)-len(l.lstrip());st=[x for x in st if x[0]<=ind and (ind>0 or 0)]
        names=[]
        if ind==0:
            st=[];m=re.match(r'^(\w+)\((.*)\) =>',l)
            if m:names=[a.split()[-1] for a in m.group(2).split(',') if a.strip()];ind0=4
        else:
            m=pat.match(l);ind0=ind
            if m:names=[m.group(1)]
            m=re.match(r'^\s*for (?:\[(.*?)\]|(\w+))',l)
            if m:names=[x.strip() for x in (m.group(1) or m.group(2)).split(',')];ind0=ind+4
        for q in names:
            if q in G or any(q==x[1] for x in st):out.add((q,l.strip()[:60]))
            st.append((ind0,q))
    return out
a,b=run(sys.argv[1]),run(sys.argv[2]);print('new shadowing:',sorted(a-b),'| old:',len(b))
