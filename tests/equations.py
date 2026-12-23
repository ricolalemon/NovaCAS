"""Independent domains and real roots for equations with one affine inner function."""
from machine import L,ROOT,END,new,run,check_bank,extract
from ui import Calc
import re,random
import sympy as sp
from math import pi
from fractions import Fraction
from collections import Counter
def check_angles():
    lab={k:int(s,16) for k,s in re.findall(r'^(\w+) = \$([0-9A-F]+)',(ROOT/'build/operators.lab').read_text(),re.M)}
    m=new()
    b=(ROOT/'build/operators.bin').read_bytes()
    m.memory[L['MATHSLOT']:L['MATHSLOT']+len(b)]=b
    n=0
    # 12 exact decimal places suffice in this range. Use upper and
    # lower bounds, and require both to decide every edge identically.
    def test(p,q):
        nonlocal n
        assert 0<=p<65536 and 1<=q<32768
        m.pc=lab['EIUNDERPI']
        m.sp=0xff00
        m.memory[0xff00:0xff02]=END.to_bytes(2,'little')
        m.hl=p;m.de=q
        for _ in range(4):
            m.run()
            if m.pc==END:break
        assert m.pc==END and m.sp==0xff02
        assert bool(m.f&1)==(10**12*p<3141592653589*q)==(10**12*p<3141592653590*q),(p,q)
        n+=1
    for q in range(1,32768):
        for p in {min(65535,int(pi*q)),min(65535,int(pi*q)+1),2*int(pi*q/2),2*int(pi*q/2)+2,0,65534}:
            if p<65536:test(p,q)
    print(n,'exact comparisons with pi for all denominator sizes and nearest represented values')
got=Counter()
funcs={'SINH':sp.asinh,'ASINH':sp.sinh,'COSH':sp.acosh,'ACOSH':sp.cosh,'TANH':sp.atanh,
       'ATANH':sp.tanh,'ASIN':sp.sin,'ACOS':sp.cos,'ATAN':sp.tan,'ABS':lambda n:n,
       'LOGABS':sp.exp,'W':lambda n:n*sp.exp(n)}
def expected(f,v):
    if ((f=='ASIN' or f=='ATAN') and abs(v)>sp.pi/2 or f=='ACOS' and (v<0 or v>sp.pi)
       or f=='COSH' and v<1 or f in ('ABS','ACOSH') and v<0 or f=='TANH' and abs(v)>=1
       or f=='W' and v< -1):return []
    x=funcs[f](v)
    return [x,-x] if f in ('LOGABS','ABS','COSH') and x!=0 else [x]
names={k.upper():getattr(sp,k) for k in ['sin','cos','tan','sinh','cosh','tanh','asinh','acosh','atanh','exp']}
def check(f,v,a,b,style):
    inner=f'{a}X{b:+}'
    u=f'LN(ABS({inner}))' if f=='LOGABS' else f'{f}({inner})'
    v=sp.Rational(v.numerator,v.denominator)
    choices=[f'EQ({u}:{v})',f'EQ({v}:{u})',f'2*{u}-2*({v})',f'({v})-{u}',f'({u})/3-({v})/3',f'4+({u})-({v}+4)',f'EQ((2*({u})+4)/2:{v}+2)']
    expr=choices[style]
    out=''.join(run(expr))
    assert 'X=' in out and 'D=' in out,(expr,out)
    roots=out.split('X=',1)[1].split('D=',1)[0]
    true=[(r-b)/a for r in expected(f,v)]
    values=[] if roots=='NONE' else [sp.sympify(r.replace('^','**'),locals=names) for r in roots.split(',')]
    assert len(true)==len(values),(expr,out,true)
    for root in values:
        index=next((i for i,x in enumerate(true) if root==x or abs(sp.N(root-x,38))<sp.Rational(1,10**26)),None)
        assert index is not None,(expr,root,true)
        true.pop(index)
    got[(f,len(values))]+=1
def check_equations():
    rng=random.Random(842591)
    for f in funcs:
        for i in range(66):
            v=([Fraction(j,2) for j in range(-7,8)]+[Fraction(j,k) for j,k in [(3,2),(-3,2),(1,3),(-1,3),(0,1),(1,1),(-1,1)]])[i%22]
            check(f,v,rng.choice([-4,-3,-2,-1,1,2,3]),rng.randrange(-4,5),rng.randrange(7))
    print(sum(got.values()),'single-function equations checked',dict(Counter({n:sum(got[f,n] for f in funcs) for n in [0,1,2]})))
    for f in ('ACOS','ASIN','ATAN'):
        for k in [1,2]:
            for p,q in [(355,113),(333,106),(22,7),(31415,10000),(31416,10000),(103,33)]:
                for sign in (1,-1):check(f,Fraction(p*sign,q*k),1,0,0)
    cases={'EQ(SIN(X):1/2)':'X=K*PI+(-1)^K*ASIN(1/2)','EQ(EXP(-X):X)':'X=W(1)','EQ(2^(-X):X)':'X=W(LN(2))/LN(2)',
           'EQ(SQRT(X):2)':'X=4','EQ(SIN(X))':'X=K*PI','EQ(TAN(LN(2X+1)):1)':'X=(EXP(K*PI+ATAN(1))-1)/2',
           'EQ(AX+Y:1)':'A!=0','EQ((X^2-1)/(X-1):X+1)':'X=(-INF,1)U(1,INF)','EQ(X^2:4)':'X=[-2,-2]U[2,2]',
           'EQ(W(X):-1)':'X=(-1)*EXP(-1)','EQ(COSH(X):-32760)':'X=NONE','EQ(ATAN(X):355/226)':'X=NONE',
           'EQ(ABS(X):0)':'X=0','EQ(COSH(X):1)':'X=0','EQ(1/COSH(X):1/2)':'X=ACOSH(2),-ACOSH(2)',
           'EQ(ACOS(X):0)':'X=1','EQ(ASIN(X):0)':'X=0','EQ(ACOSH(X):0)':'X=1'}
    for s,want in cases.items():
        out=''.join(run(s))
        assert want in out,(s,want,out)
    # The former misses now have exact answers. Check the full domain,
    # not just the presence of an X= line.
    assert run('EQ(ABS(X):X)')==['X=ALL IN DOMAIN','WHERE X>=0']
    assert run('EQ(1/ABS(X):0)')==['X=NONE IN REALS','WHERE X<>0']
    assert run('EQ(ABS(X)^2:3)')==['X=SQRT(3),-SQRT(3)']
    for s in ['EQ(COSH(X):COSH(2X))','EQ(SINH(0*X):1)','EQ(ASIN(X/0):1)',
              'NE(COSH(X):2)','LT(ASIN(X):1)','EQ(X:1:2)','EQ(1/(X-X):1)']:
        out=''.join(run(s))
        assert 'X=UNSOLVED' in out or 'X=' not in out,(s,out)
    for f in ('OPERATORS','TELESCOPE','XCALC'):check_bank(f,'EQ(ABS(2X+1):3)')
    c=Calc().press('clear')
    for i in range(3):
        c.press('clear').press('catalog').press('left').press('left').press('8').press('catalog').press('4').type('2X+1):3)').press('enter')
        assert c.expr=='EQ(ABS(2X+1):3)' and extract(c.m)==run(c.expr)
        c.press('clear').press('catalog').press('left').press('1').type('X:1:3)').press('enter')
        assert extract(c.m)==['Y=6']
    print('Principal intervals, rational holes, unsolved cases, keypad reuse and damaged payloads verified.')
if __name__=='__main__':
    check_equations()
    check_angles()
