"""Real-key regression of the 9.1 display and transfer commands.
The expected frames are independent of any connected calculator.
"""
from liveplan90 import plan,ORIGINAL,publicrow,COOKED,KEYS,digest
def demonstrations(step):
    step('enter','basic','D=2X+1')
    step('clear apps 2 exp - A * X sq ) : - inf : inf )','gaussin',expr='INT(EXP(-A*X^2):-INF:INF)')
    step('apps enter','gaussview')
    step('0 enter','gauss','WHERE A>0')
    step('apps','gaussfrac')
    step('down','antiview')
    step('down','guard')
    step('0 clear apps 2 sin X ^ 3 ) / X : 0 : inf )','siin',expr='INT(SIN(X^3)/X:0:INF)')
    step('apps enter','siview')
    step('0 enter','si','INT=PI/6')
    step('apps','sifrac')
    step('0 clear apps 4 2 ^ ( - X ) : X )','winput',expr='SOLVE(2^(-X):X)')
    step('enter','lambert','X=W(LN(2))/LN(2)')
    step('clear apps 8 1 / X : 0 )','polein',expr='LIM(1/X:0)')
    step('enter','pole','LEFT=-INFRIGHT=+INF')
    step('clear apps 2 sin sqrt X ) ) : 0 : 1 )','rootin',expr='INT(SIN(SQRT(X)):0:1)')
    step('enter','root','INT=2*(')
    step('clear apps 2 X ^ 4 * exp A * X sq + apps left left 1 * X ) )','quarticin',expr='INT(X^4*EXP(A*X^2+B*X))')
    step('apps enter','quarticview')
    step('0 enter','quartic','ERFI(')
    step('end','quarticend','WHERE A>0')
    step('clear','end',expr='')
def allruns():
    rows,last=plan('D',ORIGINAL)
    assert all(r['slots']==ORIGINAL for r in rows)
    yield 'D',rows,last
if __name__=='__main__':
    for run,rows,last in allruns():
        print(len(rows),'frames',sum(t['ticks'] for t in rows),'Z80 ticks')
        for r in rows:
            if r['result'] or r['key']=='enter':print(r['i'],r['label'],r['expr'],r['result'][:1],r['ticks'])
