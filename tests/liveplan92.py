"""Independent 9.2 LCD and physical key reference. Start with H empty.
After the definition, call and derivative, restore the blank slot by
using the standard DEL(H) command. All three slot CRCs must match.
"""
from liveplan90 import plan,ORIGINAL,publicrow,COOKED,KEYS,digest
def demonstrations(step):
    step('enter','basic','D=2X+1')
    step('clear apps right right 6 demo','definein',expr='DEF(H:X:Y:X*Y)')
    step('enter','define','H(X:Y)=X*Y')
    step('clear apps right right 3 demo','callin',expr='H(2:3)')
    step('enter','call','Y=6')
    step('clear apps right right 3 X : Y ) apps 3','diffin',expr='DER(H(X:Y))')
    step('enter','diff','D=Y')
    step('clear apps left 9','erasein',expr='DEL(H)')
    step('enter','erase','CLEARED H')
    step('clear apps right right right','special')
    step('1 demo','halfinput',expr='GAMMA(1/2)')
    step('enter','half','Y=SQRT(PI)')
    step('apps','halfview')
    step('0 clear apps 2 X ^ A * exp - X ) : 0 : inf )','gammain',expr='INT(X^A*EXP(-X):0:INF)')
    step('enter','gamma','INT=GAMMA(A+1)WHERE A+1>0')
    step('apps','gammaview')
    step('0 clear apps 2 X ^ A * ( 1 - X ) ^ apps left left 1 : 0 : 1 )','betain',expr='INT(X^A*(1-X)^B:0:1)')
    step('enter','beta','/GAMMA(A+B+2)WHERE A+1>0WHERE B+1>0')
    step('apps','betaview')
    step('down','betaA')
    step('down','betaB')
    step('0 clear apps 2 X ^ A * ln X ) sq : 0 : 1 )','login',expr='INT(X^A*LN(X)^2:0:1)')
    step('enter','log','INT=2/(A+1)^3')
    step('apps','logview')
    step('0 clear apps 4 X * exp X ) : A )','win',expr='SOLVE(X*EXP(X):A)')
    step('enter','branches','X=WM(A)')
    step('clear apps 4 X * exp X ) : - 1 / 2 del 3 )','cutin',expr='SOLVE(X*EXP(X):-1/3)')
    step('enter','two','X=W(-1/3),WM(-1/3)')
    step('clear apps 2 sin sqrt X ) ) : 0 : 1 )','rootin',expr='INT(SIN(SQRT(X)):0:1)')
    step('enter','root','INT=2*(-COS(1)+SIN(1))')
    step('clear apps 2 sin sqrt X ) ) : A : apps left left 1 )','boundin',expr='INT(SIN(SQRT(X)):A:B)')
    step('enter','bounds','WHERE A>=0WHERE B>=0')
    step('apps','boundview')
    step('0 clear','end',expr='')
def allruns():
    rows,last=plan('E',ORIGINAL)
    active=False
    for r in rows:
        if r['label']=='define':active=True
        if r['label']=='erase':active=False
        if active:
            assert r['slots'][:-72]==ORIGINAL[:-72] and r['slots'][-72:][:8]==b'\x07X:Y:X*Y'
        else:
            assert r['slots']==ORIGINAL
    yield 'E',rows,last
if __name__=='__main__':
    for run,rows,last in allruns():
        print(len(rows),'frames',sum(t['ticks'] for t in rows),'Z80 ticks')
        for r in rows:
            if r['result'] or r['key']=='enter':print(r['i'],r['label'],r['expr'],r['result'][:1],r['ticks'])
