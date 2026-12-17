"""Independent one-sided references, cancellation orders and domain tests."""
from fractions import Fraction as Q
from math import factorial
from machine import run,check_bank,extract
from ui import Calc

checks={}
bad=[]
def check(f,ans,left=None,right=None):
    if f in checks:
        assert checks[f]==(ans,left,right)
        return
    checks[f]=ans,left,right
    rows=run(f,'SERIES')
    expected=['LIM='+str(ans)]
    if f[-3:]!='INF':
        expected+=['LEFT='+str(ans if left is None else left),'RIGHT='+str(ans if right is None else right)]
    if not rows[0].startswith('AT=') or rows[1:]!=expected:
        bad.append((f,rows,expected))

P,N,NA,DNE,LEFT,RIGHT,OSC='+INF','-INF','NO DOMAIN','DNE','LEFT ONLY','RIGHT ONLY','OSCILLATES'
for f,value in {
    'X^2/(1-COS(X)):0':2,'(X-SIN(X))/X^3:0':Q(1,6),'(1-COS(2X))/X^2:0':2,
    '(TAN(X)-SIN(X))/X^3:0':Q(1,2),'(LN(1+X)-X)/X^2:0':Q(-1,2),
    '(EXP(X)-1-X-X^2/2)/X^3:0':Q(1,6),'(SIN(X)-X+X^3/6)/X^5:0':Q(1,120),
    '(SIN(X)-X+X^3/6-X^5/120)/X^7:0':Q(-1,factorial(7)),
    '(EXP(X)-1-X-X^2/2-X^3/6)/X^4:0':Q(1,24),
    'SIN(1/X):0':OSC,'X*COS(1/X):0':0,'1/X^10:0':P,
    'SIN(PI*X)/X:0':'PI','COS(X)/(X-PI/2):PI/2':-1,'SIN(PI*X)/(X-1):1':'-PI',
    'SIN(X):PI/6':Q(1,2),'COS(X):PI/4':'SQRT(2)/2','ATAN(X):1':'PI/4',
    'EXP(X):1':'EXP(1)','SQRT(2+X):0':'SQRT(2)','LN(ABS(X)):0':N,
    '1/(X-X):1':NA,'(X-X)/(X-X):0':NA,'(X-X)/X:0':0,'ASIN(X):2':NA,
    '1/(X^2+1):INF':0,'X^3/EXP(X):INF':0,'X+LN(X):INF':P,
    'X^(1/X):INF':1,'X^X:INF':P,'(1+1/X)^X:INF':'EXP(1)',
    '(1+2/X)^(3X):INF':'EXP(6)','(1-X^2)^(1/X^2):0':'EXP(-1)',
    'SIN(X):INF':OSC,'COS(X):-INF':OSC,'TANH(X):INF':1,'TANH(X):-INF':-1,
    'EXP(1/X^2):0':P,'EXP(-1/X^2):0':0,'X-X:INF':0,'ASINH(X):-INF':N,
    'ATAN(X):INF':'PI/2','ATAN(X):-INF':'-PI/2','(X^3+1)^(1/3)-X:INF':0,
}.items():check(f,value)
for f,v in {
    'ABS(X)/X:0':(DNE,-1,1),'SIGN(X):0':(DNE,-1,1),'1/X:0':(DNE,N,P),
    'EXP(1/X):0':(DNE,0,P),'ATAN(1/X):0':(DNE,'-PI/2','PI/2'),
    'ACOS(X):1':(LEFT,0,NA),'ACOS(X):-1':(RIGHT,NA,'PI'),
    'ACOSH(X):1':(RIGHT,NA,0),'SQRT(1-X^2):1':(LEFT,0,NA),
    'ASIN(X):1':(LEFT,'PI/2',NA),'ASIN(X):-1':(RIGHT,NA,'-PI/2'),
    'ATANH(X):1':(LEFT,P,NA),'ATANH(X):-1':(RIGHT,NA,N),
    'LN(X):0':(RIGHT,NA,N),'X*LN(X):0':(RIGHT,NA,0),
    '1/LN(X):0':(RIGHT,NA,0),'X^X:0':(RIGHT,NA,1),'1/SQRT(X):0':(RIGHT,NA,P),
    'EXP(LN(X)*X):0':(RIGHT,NA,1)
}.items():check(f,*v)
for i in range(-7,8):
    if i:
        check(f'SIN({i}*X)/X:0',i)
        check(f'(1+{i}*X)^(1/X):0',f'EXP({i})')
        check(f'SQRT(X^2+{i}*X)-X:INF',Q(i,2))
        check(f'SQRT(X^2+{i}*X)+X:-INF',Q(-i,2))
    check(f'TAN(X):{2*i+1}*PI/2',DNE,P,N)
    check(f'1/(X-({i})):({i})',DNE,N,P)
    for k in range(1,8):
        check(f'({i}*X^{k}+3)/(5*X^{k}-2):INF',Q(i,5))
        check(f'(X-({i}))^{k}/(X-({i}))^{k}:{i}',1)
        check(f'1/(X-({i}))^{k}:{i}',*( (DNE,N,P) if k%2 else (P,) ))
for n in range(2,21):
    if n%2:
        check(f'X^(1/{n}):0',0)
        check(f'X^(-1/{n}):0',DNE,N,P)
        check(f'(X^(1/{n})+1)/(X+1):-1',Q(1,n))
    else:
        check(f'X^(1/{n}):0',RIGHT,NA,0)
        check(f'X^(-1/{n}):0',RIGHT,NA,P)
    check(f'((1+X)^(1/{n})-1)/X:0',Q(1,n))
    check(f'LN(X)^2/X^{n}:INF',0)
    check(f'{n}^X:INF',P)
    check(f'(1/{n})^X:INF',0)
    check(f'X^{n}*SIN(1/X):0',0)
    check(f'SIN(X^{n})/X^{n}:0',1)
for f in ['SIN','TAN','ASIN','ATAN','SINH','TANH','ASINH','ATANH','W']:
    for k in range(1,6):check(f'{f}({k}X)/X:0',k)
for i in range(1,7):
    for j in range(1,7):
        check(f'SIN({i}X)/SIN({j}X):0',Q(i,j))
        check(f'(1-COS({i}X))/(1-COS({j}X)):0',Q(i*i,j*j))
        check(f'(X-{i}/{j})/(X-{i}/{j}):{i}/{j}',1)
print(len(checks),'independent explicit limit checks. Mismatches',len(bad))
for e in bad[:22]:print(e)
assert not bad
for f in ['X:X','X:PI+1','X:1/0','Y:0','A:1','X:1:2','X:','0/0:0','1/0:1','I:0']:
    rows=run(f,'SERIES')
    assert rows[1] in ('LIM=CHECK SYNTAX','LIM=UNDEFINED','LIM=UNSOLVED'),(f,rows)
for bank,f in [('LIMPARSE','1/X:0'),('LIMPREP','ATAN(1/X):0'),('LIMJET','X^X:0'),('I','SIN(X):PI/6'),('K','SIN(X):PI/6')]:
    check_bank(bank,f,'SERIES')
c=Calc()
for k,pt,neighbor in [('pi','PI/2','3*PI/2'),('inf','INF','-INF'),('1','1/2','3/2')]:
    c.press('clear').type('X:').press(k)
    if k!='inf':c.type('/2')
    entered=c.expr
    for key,at in [('stat',pt),('right',neighbor),('left',pt),('right',neighbor),('trace',pt)]:
        assert extract(c.press(key).m)[0]=='AT='+at and c.expr==entered
    c.press('enter')
    assert c.expr==entered
print('10 guards, 15 archive corruptions, 15 keypad and point-shift checks passed.')
