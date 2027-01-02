from grid import *
def verdict(r):
    g=r['hR']>r['hno']+.02 and r['parts']>=5
    if g and r['luck']<=.05 and r['R']>.03 and r['hR']>.03:return 'GOOD'
    if g and r['luck']<=.05:return 'HELPS, STILL WEAK'
    if g and r['luck']<=.25 and r['R']>.03 and r['hR']>0:return 'MAYBE'
    return 'NOT PROVEN'
if __name__=='__main__':
    for s in(60,180,300,900,1800,3600,7200,10800,14400):
        for r in pickle.load(open(SP+'fin%d.pk'%s,'rb')):
            v=verdict(r)
            if v!='NOT PROVEN':print('%3dm %-18s%-11s%-26s n%2d m%3d x%.1f base %+.2f -> %5d %.1f/mo %.0f/%.0f/%.0f %+.2f rest %+.2f luck %.2f hid %+.2f/%+.2f hour t%.1f fx%d/%d '%(s//60,v,r['k'],r['nm'],r['n'],r['m'],r['l'],r['base'][3],r['c'],r['mo'],*r['w'],r['R'],r['Rno'],r['luck'],r['hR'],r['hno'],r['thour'],*r['fx']),' '.join('%+.2f'%x for x in r['bR']))
