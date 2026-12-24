# the trading part of SMC_OB_FVG_Strategy_v1.0.txt (kill zone boxes, multi-timeframe table, EMA, drawings left out)
def src():
    L=open('/home/user/smc-work/SMC_OB_FVG_Strategy_v1.0.txt').read().split('\n'); g=lambda s:next(i for i,l in enumerate(L) if l.startswith(s)); t=lambda a,b:L[a:b]
    a=g('float _cs = timeframe.in_seconds'); b=g('string _tzA = kaTz'); c=g('bool inA = sesVisible'); d=g('// ================================================================ ORDER BLOCK STRATEGY'); e=g('var table obTbl = na')
    s='\n'.join(L[:a]+L[b:c]+L[d:e])
    # f_obTable / f_taCell only draw
    i=s.index('f_taCell(table t'); j=s.index('// ---------------------------------------------------------------- every candle (strategies'); s=s[:i]+s[j:]
    import re
    def body(name,new):
        nonlocal s
        m=re.search(r'^(?:method )?%s\(.*?=>.*\n(?:(?:    .*)?\n)*'%re.escape(name),s,re.M); assert m,name
        h=m.group().split('\n')[0]
        s=s[:m.start()]+('' if new is None else h+'\n'+new+'\n\n')+s[m.end():]
    # drawing only
    for n in('styleOf','f_addLn','f_addLb','f_cutOld','f_cutAll','hAlignOf','f_intPrune','f_intClear'): body(n,None)
    body('repos','    true'); body('drop','    true'); body('freeze','    s.done := true'); body('mkSLine','    SLine.new(na, na, b, p, sid, bar_index, false, na, na, na, na, na, false, false)')
    for n in('f_idmMark','f_intMark','f_intStrong','f_obDraw','f_obEnd','f_obMsg'): body(n,'    ""' if n=='f_obMsg' else '    true')
    s=re.sub(r'^( *)if (showStr|showPiv|showSweep) .*\n(?:\1 +.*\n)+',lambda m:'',s,flags=re.M); s=re.sub(r'^( *)if showPiv\n(?:\1 +.*\n)+','',s,flags=re.M)
    s=s.replace('if not onClose or barstate.isconfirmed','if true')
    s=s.replace('''    if whOn
        string sym''','''    if false
        string sym''')
    s=re.sub(r'^(?:bool )?(?:k[alnc]On|intUse|[a-z]+) *= .*(?:mstB|intDefOn).*\n','',s,flags=re.M); s=re.sub(r'(bool drawOk = ).*',r'\1false',s)
    s=re.sub(r'^( *)if obShow .*\n(?:\1 +.*\n)+','',s,flags=re.M)
    s=s.replace('int   slots = rkMax - nOpen','int   slots = rkMax - nOpen - f_obOwn()').replace('f_obOrders() =>','''f_obOwn() =>
    int n = 0
    int m = strategy.opentrades
    if m > 0
        for i = 0 to m - 1
            if str.startswith(strategy.opentrades.entry_id(i), "R")
                n += 1
    n

f_obOrders() =>''')
    return s
if __name__=='__main__': open('ob_src.txt','w').write(src())
