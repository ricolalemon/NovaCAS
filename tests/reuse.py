"""End-to-end on-device sequences on the assembled Z80; assert the
result pages stay intact after failed or cancelled recall."""
from ui import Calc,KEYS
from machine import L,extract,run
import mpmath as mp
from kernelcheck import formula
def page(c):return c.m.memory[L['HELPOPEN']]
def scan(c):
    expr=c.expr
    c.press('enter')
    assert extract(c.m)==run(expr),(expr,extract(c.m),run(expr))
    return c
def recall(c,key,new):
    before=c.expr
    c.press('ans')
    assert page(c)==2
    c.press(str(key))
    assert not page(c) and c.expr==new and not c.m.memory[L['EDITING']],(before,new,c.expr,page(c))
    assert c.m.memory[L['CURSOR']]==len(new)
    return c
def reject(c,key):
    before=c.expr,c.display,extract(c.m)
    c.press('ans').press(str(key))
    assert page(c)==5,(before[0],c.expr,key)
    c.press('enter')
    assert before==(c.expr,c.display,extract(c.m)),(before[0],c.expr)
def bnd(c):
    assert not c.done
    assert c.m.memory[L['SAVEDAPD']]==0
    assert c.m.memory[0x89f8]&4==0
    assert c.m.sp==0xfefc
c=Calc(apd=0)
scan(c)
reject(c,4)
recall(c,2,'2X+1')
scan(c)
recall(c,3,'X^2+X')
c.press('del',True)
assert c.expr=='X^2+'
c.press('X',True)
scan(c)
recall(c,1,'X^2+X')
scan(c.press('clear').press('sin').type('X)'))
recall(c,2,'COS(X)')
scan(c)
recall(c,3,'SIN(X)')
scan(c.press('clear').type('1/(1+X^2)'))
recall(c,3,'ATAN(X)')
scan(c)
assert 'D=1/(1+X^2)' in extract(c.m)
scan(c.press('clear').type('::').press('sin').type('X):0:').press('pi'))
recall(c,6,'2')
scan(c.press('clear').type('2^(-X)-X'))
recall(c,4,'W(LN(2))/LN(2)')
scan(c)
scan(c.press('clear').type('X^X'))
reject(c,3)
reject(c,4)
scan(c.press('clear').type('2^2048'))
reject(c,1)
for i,name in enumerate('ASIN ACOS ATAN ABS W ERF SINH COSH TANH ASINH ACOSH ATANH ERFI EI SI CI FRESNELS FRESNELC PI SIGN CL2 LI2 I RE IM CONJ'.split()):
    c.press('clear').press('catalog')
    for _ in range(i//9):c.press('right')
    c.press(str(1+i%9))
    if name not in ('PI','I'):c.type('X)')
    expect=name+('(X)' if name not in ('PI','I') else '')
    assert c.expr==expect,(i,c.expr,expect)
    scan(c)
    bnd(c)
for i,(op,tail) in enumerate([('SUM','X:1:4)'),('PROD','X:1:4)'),('APART','1/(X^2-1))'),('GCD','X^2:X)'),('LCM','X^2:X)'),('DIV','X^2:X)'),('DIFF','X^3:1:3)'),('TAY','1/(1-X):8)'),('SUB','X^2:3)')],1):
    c.press('clear').press('catalog').press('left').press(str(i)).type(tail)
    assert c.expr==op+'('+tail,(op,c.expr)
    scan(c)
    if op in ('DIFF','SUB'):recall(c,1,'27' if op=='DIFF' else '9')
    bnd(c)
for key in ('asin','acos','atan'):
    c.press('clear').type('1+X').press('left').press(key)
    assert c.expr=='1+'+key.upper()+'(X'
    c.press('right').press(')')
    scan(c)
c.press('clear').type('1'*67).press('atan')
assert page(c)==5 and c.expr=='1'*67
c.press('enter').press('catalog').press('left')
assert page(c)==8
c.press('left')
assert page(c)==7
c.press('left')
assert page(c)==6
c.press('1')
assert c.expr=='1'*67+'PI'
c.press('del',True)
assert c.expr=='1'*67+'P'
bnd(c)
c.press('mode')
assert c.done
print('Ans recall, intact failed recalls, all 26 functions and 9 commands, insertion, raw DEL and APD verified')
for k in range(-36,37):
    for f,fn in [('SIN',mp.sin),('COS',mp.cos),('TAN',mp.tan)]:
        s=f'{f}({k}*PI/12)'
        v=''.join(run(s)).split('X=')[0]
        if f=='TAN' and (k-6)%12==0:
            assert v=='!UNDEFINED',(s,v)
        else:
            assert v.startswith('Y=') and all(n not in v for n in ('TAN','SIN','COS')),(s,v)
            assert abs(formula(v[2:])(0)-fn(k*mp.pi/12))<mp.mpf('1e-49'),(s,v)
for s,v in [('ACOS(1/2)','PI/3'),('ASIN(1/2)','PI/6'),('ATAN(1)','PI/4'),('ABS(-3/4)','3/4'),
            ('SIGN(-5)','-1'),('SIN(PI/12)','(SQRT(6)-SQRT(2))/4'),('W(0)','0'),('PI+PI/3','4*PI/3')]:
    assert run(s)[0]=='Y='+v,(s,run(s))
print('All 219 PI/12 angle checks and eight constant forms verified')
