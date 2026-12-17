"""Quadratic extensions, rationalization and principal branches on Z80."""
from machine import run,check_bank
import mpmath as mp
import re,ast,operator,random
from fractions import Fraction as F
mp.mp.dps=75
binary={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,
        ast.Div:operator.truediv,ast.Pow:operator.pow}
functions={'IM':mp.im,'RE':mp.re,'CONJ':mp.conj,'SQRT':mp.sqrt,'ABS':abs,'INV':lambda x:1/x}
def numeric(expr):
    def visit(t):
        if isinstance(t,ast.Constant):return mp.mpf(t.value)
        if isinstance(t,ast.Name):
            assert t.id in ('I','i')
            return mp.j
        if isinstance(t,ast.UnaryOp):
            assert type(t.op) in (ast.UAdd,ast.USub)
            return -visit(t.operand) if isinstance(t.op,ast.USub) else visit(t.operand)
        if isinstance(t,ast.Call):
            return functions[t.func.id](visit(t.args[0]))
        return binary[type(t.op)](visit(t.left),visit(t.right))
    return visit(ast.parse(re.sub(r'(?<=\d)(?=[Ii])','*',expr).replace('^','**'),mode='eval').body)
total=simplified=0
def check(s,want=None,req=True):
    global total,simplified
    rows=run(s)
    raw=''.join(rows)
    assert raw.startswith('Y='),(s,raw)
    y=raw[2:].split('X=')[0]
    z=numeric(s)
    assert abs(numeric(y)-z)<mp.mpf('1e-47')*(1+abs(z)),(s,raw,z,numeric(y))
    assert 'D=0I=' in raw,(s,raw)
    if 'X=UNSOLVED' not in raw:
        assert ('X=ALL X' if abs(z)<mp.mpf('1e-60') else 'X=NONE') in raw,(s,raw,z)
        simplified+=1
    elif req:raise AssertionError((s,raw))
    if want is not None:assert y==want,(s,y,want)
    total+=1
for s,want in [('1/(1+SQRT(2)+SQRT(3))','(2+SQRT(2)-SQRT(6))/4'),
   ('SQRT(8)*SQRT(2)','4'),('SQRT(2)^2','2'),('3^(1/2)','SQRT(3)'),('2^3^2','512'),
   ('1.3^(1/2)','SQRT(130)/10'),('SQRT(3-2*SQRT(2))','-1+SQRT(2)'),
   ('SQRT(-3-4I)','1-2*i'),('(2+I)/(1-I)','(1+3*i)/2'),('ABS(3+4I)','5'),
   ('(1+I)^10','32*i'),('IM(1/(2-I))','1/5'),('RE(1/(2-I))','2/5'),
   ('CONJ(3+4I)','3-4*i'),('SQRT(3+4I)','2+i'),('I^-1','-i'),
   ('(3+4I)^(-1/2)','(2-i)/5'),('SQRT(2)-SQRT(2)','0'),('INV(1+I)','(1-i)/2')]:
    # mpmath integer-only input. This one decimal is converted exactly.
    if s.startswith('1.3'): assert run(s)[0]=='Y='+want
    else:check(s,want)
r=random.Random(348203)
for n in range(-99,100):
    check('I^('+str(n)+')',('1','i','-1','-i')[n%4])
for a in range(-6,7):
    for b in range(-6,7):
        check(f'SQRT({a*a-b*b}{2*a*b:+}I)')
        check(f'ABS({a}{b:+}I)')
        if b:check(f'({a}{b:+}I)^(-2)')
for _ in range(110):
    a,b,c,d=[r.randint(-7,7) or 1 for i in range(4)]
    for op in '+-*/':
        check(f'({a}{b:+}I){op}({c}{d:+}I)')
    k=r.randint(2,15)
    check(f'SQRT({a*a+b*b*k}{2*a*b:+}*SQRT({k}))',req=False)
    check(f'SQRT({a}I)*SQRT({c}I)/SQRT({k})')
    check(f'1/({a}+SQRT(2)+SQRT(3))')
    if a%2:check(f'1/({a}+SQRT(2)+SQRT(3)+SQRT(5))',req=False)
for s in ['1/(I^2+1)','INV(SQRT(8)-2*SQRT(2))','1/(RE(I)+IM(2))','0^(-2)','(1+I-1-I)^0']:
    assert run(s)==['!UNDEFINED'],(s,run(s))
print(total,'complex and radical evaluations,',simplified,'reduced to rational combinations of square roots')
check_bank('SURD','(2+I)/(1-I)')
# Nearest permitted rational neighbors are Farey adjacent. Verify them
# against high precision and ensure the two branches stay separated.
lo,hi=F(8544,23225),F(9545,25946)
assert hi.numerator*lo.denominator-lo.numerator*hi.denominator==1
assert hi.denominator+lo.denominator>32767
assert mp.mpf(lo.numerator)/lo.denominator<1/mp.e<mp.mpf(hi.numerator)/hi.denominator
assert run(f'W(-{lo})')[0].startswith('Y=')
assert run(f'W(-{hi})')==['!UNDEFINED']
for s in ['ASIN(2)','ACOS(-4/3)','ATANH(1)','ATANH(-5/4)','ACOSH(1/2)','ACOSH(-32767/3)',
          'LN(-1)','W(-1/2)','CI(0)','EI(0)','TAN(PI/2)','LI2(3/2)']:
    assert run(s)==['!UNDEFINED'],(s,run(s))
for s in ['ASIN(1)','ACOS(-1)','ACOSH(1)','W(0)','W(-1/3)','ATANH(-3/4)','LI2(1)']:
    assert 'D=0' in run(s),(s,run(s))
print('Real-branch domain checks passed at rational endpoints and both W neighbors')
