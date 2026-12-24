import sys
def rd(f):
    o=[]
    for l in open(f):
        x=l.split(); o.append((int(x[0]),int(x[1]),x[2],x[3])+tuple(x[5:]))
    return sorted(o)
if __name__=="__main__":
  a,b=rd(sys.argv[1]),rd(sys.argv[2]); sa,sb=set(a),set(b)
  print('strategy',len(a),'EA',len(b),'same',len(sa&sb)); 
  for t in sorted(sa^sb)[:int(sys.argv[3]) if len(sys.argv)>3 else 8]: print('  ','strat' if t in sa else 'EA   ',t)
