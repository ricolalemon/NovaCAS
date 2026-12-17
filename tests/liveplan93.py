"""9.3 full-device, ordinary-key demonstrations. No stored slots touched."""
from liveplan90 import plan,ORIGINAL,publicrow,COOKED,KEYS,digest
def demonstrations(step):
    step('clear apps 4 ( X - A ) * exp X ) : - X * ( X - A ) )','factorin',expr='SOLVE((X-A)*EXP(X):-X*(X-A))')
    step('enter','factor','X=A,-W(1)')
    step('clear apps 4 ( X - A ) * ( X - apps left left 1 ) : 0 )','pairin',expr='SOLVE((X-A)*(X-B):0)')
    step('enter','pair','X=A,B')
    step('clear apps 2 apps 2 ln X + Y ) : Y : 0 : X ) : X : 0 : A )','nestedin',expr='INT(INT(LN(X+Y):Y:0:X):X:0:A)')
    step('apps enter','nestedpreview')
    step('0 enter','nested','WHERE A>0')
    step('apps down down','condition')
    step('0 clear apps 2 ln X ) + ln 1 - X ) : 0 : 1 )','logsin',expr='INT(LN(X)+LN(1-X):0:1)')
    step('enter','logs','INT=-2')
    step('clear apps 3 apps right right right 1 X ) : 2 )','gamin',expr='DER(GAMMA(X):2)')
    step('enter','gamma','PSI(X:1)')
    step('apps','gamma2d')
    step('0 clear apps 2 apps right right right 9 X : 3 ) )','psiin',expr='INT(PSI(X:3))')
    step('enter','psi','I=PSI(X:2)+C')
    step('clear apps right right right','special')
    step('trace','kumhelp',expr='KUM(')
    step('demo','kumin',expr='KUM(2:3:X)')
    step('enter','kum','I=2*KUM(1:2:X)+C')
    step('apps down down','kumdiff')
    step('down','kumprim')
    step('0 clear apps 2 exp X ^ 3 ) : A : Y )','cubein',expr='INT(EXP(X^3):A:Y)')
    step('enter','cube','KUM(1/3:4/3:Y^3)')
    step('apps','cubeview')
    step('down','cubef')
    step('0 clear apps 3 apps 2 exp X ^ 3 ) ) )','backin',expr='DER(INT(EXP(X^3)))')
    step('enter','back','D=EXP(X^3)')
    step('clear','end',expr='')
def allruns():
    rows,last=plan('F',ORIGINAL)
    assert all(r['slots']==ORIGINAL for r in rows)
    yield 'F',rows,last
if __name__=='__main__':
    for run,rows,last in allruns():
        print(len(rows),'frames',sum(t['ticks'] for t in rows),'Z80 ticks')
        for r in rows:
            if r['label'][-1].isdigit() and not r['result']:continue
            print(r['i'],r['label'],r['expr'],r['result'][:1],r['ticks'])
