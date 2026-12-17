"""Match retained 5.0 and new 6.0 TI-84 Plus frames and check the formulas independently."""
from pathlib import Path
import re
import sympy as sp
from ui import Calc,extract
from guides import line
from legacy9 import annotated
from kernelcheck import verify

folder=Path(__file__).resolve().parents[1]/'hardware'
x,k,s=sp.symbols('X K S',real=True)
env=dict(X=x,K=k,S=s,PI=sp.pi,C=0,SIN=sp.sin,COS=sp.cos,TAN=sp.tan,EXP=sp.exp,
         LN=sp.log,SQRT=sp.sqrt,ASIN=sp.asin,ACOS=sp.acos,ATAN=sp.atan,
         SI=sp.Si,EI=sp.Ei,PHI=sp.lerchphi,i=sp.I,RE=sp.Function('RealPart'))
def parse(formula):
    return sp.sympify(re.sub(r'(?<=\d)X', '*X',formula.replace('^','**')),locals=env)

def check_identity(f, primitive, name):
    # Exact differentiation on the real open intervals of definition.
    F=parse(primitive)
    if name!='tan':
        assert sp.simplify(sp.diff(F,x)-f)==0, (name,primitive)
        return
    # Differentiate the complex primitive before taking its real part.
    # Only a real multiplier commutes with this projection.
    (real,)=F.atoms(env['RE'])
    scale=sp.cancel(F/real)
    assert scale.is_real and not scale.has(env['RE'])
    d=sp.diff(scale*real.args[0], x)
    # Phi(z,0,p) is the continuation of the geometric series, z != 1.
    d=d.replace(lambda z:z.func==sp.lerchphi and z.args[1]==0, lambda z:1/(1-z.args[0]))
    # For real log(2*x+1) off the poles d = tan(log(2*x+1)) + i.
    assert sp.simplify((sp.cancel(d)-f-sp.I).rewrite(sp.exp))==0, (name,primitive)

def zero(expr):
    z=complex(expr.evalf(45))
    assert abs(z)<1.e-20,(expr,z)
changed = {'logs','sqrt','branch','tan'}
def frame(name):
    edition='60' if name in changed else '50'
    data=bytearray((folder/(name+edition+'.bin')).read_bytes())
    assert data[16:65:12]==bytes([31,127,31,95 if edition=='60' else 223,31])
    data[16:65:12]=bytes([31,95,31,95,31])  # Only the title digit changes.
    if name=='del':
        assert data[432:492]==line('Y= DEMO   <> MOVE')
        data[432:492]=line('2ND ENTER LAST   <> MOVE')
    return annotated(data)

def evaluate(calc,name):
    data=frame(name)
    assert len(data)==768 and data==calc.display,name
    lines=extract(calc.m)
    assert len(lines)<=8
    rows=[]
    for line in lines:
        if len(rows)<4 and line.startswith('YXDI'[len(rows)]+'='):
            rows.append(line[2:])
        else:rows[-1]+=' '*((-(len(rows[-1])+2))%24)+line
    y,roots,d,primitive=rows
    f=parse(calc.expr)
    expressions=[parse(y)-f,parse(d)-sp.diff(f,x)]
    assert primitive.endswith('+C')
    if name in changed:
        check_identity(f, primitive, name)
        verify(calc.expr, primitive, ('1.2','1.7','2.7'))
    else:
        expressions.append(sp.diff(parse(primitive),x)-f)
    for expr in expressions:
        for v in [sp.Rational(6,5),sp.Rational(17,10),sp.Rational(27,10)]:
            zero(expr.subs(x,v))
    # Sample positive and negative periods where allowed. These tests do
    # not claim that finite substitutions can prove all roots were found.
    samples=[]
    if name=='scale':
        a,b=roots.split(' OR ')
        assert a=='0' and b.endswith(' S=±1 IF (2*K+1)*PI/2-1>=0')
        r=parse(b.split(' ')[0])
        samples=[sp.S(0)]+[r.subs({s:sign,k:i}) for sign in [-1,1] for i in [0,1,2]]
    elif name=='nested':
        # cos(sin(x)) never vanishes for real x. Its extra conditional
        # branch is empty, since |(2k+1)pi/2| is at least pi/2 > 1.
        a,b=roots.split(' OR ')
        assert a.endswith(' IF ABS((2*K+1)*PI/2)<=1')
        samples=[parse(b).subs(k,i) for i in [-1,0,1]]
    else:
        if name=='branch':
            roots,guard=roots.split(' IF ')
            assert guard=='K*PI+(-1)^K*ASIN(1/2)>0'
        r=parse(roots)
        periods=[0,1,2] if name=='branch' else [-1,0,1]
        samples=[r.subs(k,i) for i in periods] if r.has(k) else [r]
    for v in samples:
        assert abs(complex(v.evalf(45)).imag)<1.e-25
        zero(f.subs(x,v))
    return len(samples),int(primitive!='UNSOLVED')

c=Calc()
counts=[]
def sinlog():
    for _ in range(64):
        c.press('demo')
        if c.expr=='SIN(LN(X))':
            return c
    raise AssertionError('demo not found')
for i,name in enumerate(['sinlog','coslog','chain','scale','over','logs','sqrt','branch','tan','nested']):
    (sinlog() if not i else c.press('demo')).press('enter')
    counts.append(evaluate(c,name))
sinlog().press('right').type('-1/3').press('enter')
counts.append(evaluate(c,'third'))
c.press('del')
assert c.expr=='SIN(LN(X))-1/' and c.display==frame('del')
c.press('2').press('enter')
counts.append(evaluate(c,'half'))
print(len(counts),'TI-84 Plus result frames and derivatives,',sum(n[0] for n in counts),
      'root substitutions,',sum(n[1] for n in counts),'primitives, 4 exact derivative identities and DEL verified')
