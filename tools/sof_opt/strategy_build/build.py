R='/home/user/smc-work/'
L=open(R+'SMC_OrderFlow_by_EnthraX_v1.0.txt').read().split('\n')
assert L[2].startswith('indicator(')
L[1]=("// SMC OrderFlow Strategy by EnthraX - v1.0 (Dec 2026): the strategy of 'SMC OrderFlow by EnthraX v1.0' (same signals: CONT / PB / HTF PB, "
      "SMC structure + Fractal FVG / OB points + order flow) - market entry at the next open, stop / TP from the signal box, risk sizing, "
      "loss recovery Rule C + hard cap, account floor, loss pause, daily loss limit, time exits, TheConnector messages (never closeall).")
L[2]=('strategy("SMC OrderFlow Strategy by EnthraX v1.0", "SMC OF S", overlay = true, max_labels_count = 500, max_lines_count = 500, '
      'max_boxes_count = 500, dynamic_requests = true, initial_capital = 10000, currency = currency.USD, default_qty_type = strategy.fixed, '
      'default_qty_value = 1, commission_type = strategy.commission.cash_per_contract, commission_value = 0.13, margin_long = 0, margin_short = 0, '
      'pyramiding = 1, calc_on_every_tick = false, process_orders_on_close = false)')
ins=open('inputs.pine').read().rstrip('\n').split('\n')+['']
L=L[:4]+ins+L[4:]
L=[s for s in L if not s.startswith('alertcondition(')]
n=sum('"v1.0", text_color' in s for s in L); assert n==1
L=[s.replace('table.cell(tb, 0, r, "SMC OF",','table.cell(tb, 0, r, "SMC OF S",') for s in L]
while L and L[-1]=='': L.pop()
L+=open('orders.pine').read().rstrip('\n').split('\n')
txt='\n'.join(L)+'\n'
assert all(ord(c)<128 for c in txt)
open('SMC_OrderFlow_Strategy_by_EnthraX_v1.0.txt','w').write(txt)
print(len(L))
