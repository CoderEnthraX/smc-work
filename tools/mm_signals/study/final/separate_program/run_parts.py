import sys;sys.path.insert(0,'/tmp/claude-0/s/626716654269/scratchpad/indep2/work')
import rule_a as A
import runpy
A.FILES.update(gold_p1=3840,gold_p2=3840,gold_p3=3840,gold_p4=3840,gold_p5=3840)
sys.argv=['rule3_a.py']+sys.argv[1:]
runpy.run_path('/tmp/claude-0/s/626716654269/scratchpad/indep2/work/rule3_a.py',run_name='__main__')
