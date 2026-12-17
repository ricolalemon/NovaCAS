"""Independent comparisons of the printed derivative, substitution and jet commands."""
from fractions import Fraction as Q
from math import factorial,comb
import random,re
import mpmath as mp
from kernelcheck import formula,functions
from quartics import expand
from machine import run, check_bank

mp.mp.dps=68
functions.update(W=mp.lambertw,SINH=mp.sinh,COSH=mp.cosh,TANH=mp.tanh,
                 ASINH=mp.asinh,ACOSH=mp.acosh,ATANH=mp.atanh)
problems=[]
def result(s):
    out=''.join(run(s))
    assert out.startswith('Y='),(s,out)
    # Separate the new domain line from the expression sent to mpmath.
    # Check the exact exclusions independently of the two numeric samples.
    expr,sep,domain=out[2:].partition('WHERE ')
    if s.startswith('DIFF(ABS(X):') or s.startswith('DIFF(LN(ABS(X-3)):'):
        assert sep and domain==('X<>0' if s.startswith('DIFF(ABS') else 'X-3<>0'),(s,out)
    else:
        assert not sep,(s,out)
    return expand(expr)
def report(s,e):
    problems.append((s,str(e)))
    if len(problems)<18:print('FAIL',s,str(e)[:140])
def near(a,b):
    assert abs(a-b)<mp.mpf('1e-43')*(1+abs(b)),(a,b)
def at_args(s,x,y,a):
    q=re.sub(r'\bY\b',f'({y})',s)
    q=re.sub(r'\bA\b',f'({a})',q)
    return formula(q)(x)
def symbolic():
    count=0
    unary='SIN COS TAN LN EXP SQRT ATAN ASIN ACOS ABS SINH COSH TANH ASINH ATANH ERF ERFI SI CI EI W LI2 FRESNELS FRESNELC'.split()
    cases=[f+'(X)' for f in unary]+['ACOSH(2+X)','X^X','(X+1)^(1/3)','1/X','LN(ABS(X-3))',
        'EXP(SIN(X))','LN(1+X^2)','X*COS(X)','(X+1)^X','X^(1+X^2)','(1-X)/(1+X)^2',
        '1/(X^2+1)','TAN(X^2)','LN(1+SIN(X))','(1+X)^(-2)','X/(X+2)^3','1/((X+2)^3+1)',
        '(1+X^2)^(-3/2)','(X+1)/(X^2+3)^2','(1/X+X)*EXP(X)','3/(4+X^2)^2','SIN(1+X^3)']
    tests=[(s,n) for s in cases for n in (1,2,3)]
    tests+=[(f,n) for n in range(4,10) for f in ['LN(2+X)','1/(1-2*X)','(1+X)^(1/2)','SIN(2*X)','COS(X)','EXP(X/2)','(3*X+1)^12']]
    for f,n in tests:
        s=f'DIFF({f}:{n})'
        try:
            out=result(s)
            for p in ('0.232','0.612'):
                x=mp.mpf(p)
                near(formula(out)(x),mp.diff(formula(f),x,n))
            count+=1
        except Exception as e:report(s,e)
    for f in ['X^2*Y^3*A','SIN(X*Y)*EXP(A)','(X+Y+A)^4','(X-Y)/(A+Y)','A^X*Y','X^Y','LN(1+A*X*Y)','X/(A+X*Y)','(X^2+Y^2+A^2)^2','ATAN(X+Y+A)']:
        for ops in ['X','Y','A','X:Y','A:X','Y:2','A:3','X:Y:A','Y:A:Y']:
            s=f'DIFF({f}:{ops})'
            try:
                out=result(s)
                xyz=tuple(map(mp.mpf,('0.42','0.82','1.27')))
                # mpmath differentiates all arguments, with no formula rewriting.
                n=tuple(int(ops[-1])*(ops[0]==v) if ops[-1].isdigit() else ops.count(v) for v in 'XYA')
                ref=mp.diff(lambda x,y,a: at_args(f,x,y,a),xyz,n)
                near(at_args(out,*xyz),ref)
                count+=1
            except Exception as e:report(s,e)
    print(count,'symbolic and mixed derivatives at independent high-precision points')

def substitutions():
    rng=random.Random(213)
    count=0
    for f in ['X+Y+A','A^2+X*Y','SIN(X*Y)+A','LN(1+X*X+A^2)','(Y-A)/(1+X^2)','X^2*Y^3*A','SQRT(X^2+Y^2+A^2)','ATAN(X+Y+A)','EXP(-X*Y)+A^X']:
        for v in 'XYA':
            for val in ('1/2','2*X+Y','SQRT(3)','SIN(X)','PI/6','X^2+A'):
                s=f'SUB({f}:{v}:{val})'
                try:
                    out=result(s)
                    args=[mp.mpf(rng.randint(2,16))/10 for _ in range(3)]
                    changed=args.copy()
                    changed['XYA'.index(v)]=at_args(val,*args)
                    near(at_args(out,*args),at_args(f,*changed))
                    count+=1
                except Exception as e:report(s,e)
    for n in range(2,9):
        for a in range(-4,5):
            if a==0 or a<0 and n%2==0 or abs(a)**n>32767:continue
            s=f'SUB(X^(-1/{n}):{a**n})'
            try:
                assert Q(result(s))==Q(1,a),(s,result(s))
                count+=1
            except Exception as e:report(s,e)
    print(count,'symbolic substitutions, self references and exact rational roots')

def jet(f,n,point=None):
    s='TAY('+f+':'+str(n)+(':'+str(point) if point is not None else '')+')'
    text=''.join(run(s))
    assert text.startswith('T=X'),(s,text)
    shift,body=text.split('P=')
    tail='+O(T'+('^'+str(n+1) if n else '')+')'
    assert body.endswith(tail),(s,text)
    body=re.sub(r'(\d+)!',lambda m:str(factorial(int(m[1]))),body[:-len(tail)])
    return shift[2:],body

def numeric_jets():
    count=0
    # Exact identities at arbitrary rational offsets via polynomial/rational
    # coefficient matching. For a quotient, multiply through by the denominator.
    rng=random.Random(292)
    for _ in range(108):
        a,b,c,d,e=[rng.randint(-2,2) for i in range(5)]
        p=rng.randint(-2,2)
        if not 1+d*p+e*p*p:p=0
        f=f'({a}{b:+}*X{c:+}*X^2)/(1{d:+}*X{e:+}*X^2)'
        n=rng.randint(3,6)
        try:
            shift,body=jet(f,n,p)
            coeffs=[]
            q=1+d*p+e*p*p
            for k in range(n+1):
                r=Q([a+b*p+c*p*p,b+2*c*p,c][k] if k<3 else 0)
                if k:r-=(d+2*e*p)*coeffs[-1]
                if k>1:r-=e*coeffs[-2]
                coeffs.append(r/q)
            for x in (mp.mpf('0.123'),mp.mpf('-1.205')):
                t=formula(shift)(x)
                near(t,x-p)
                near(formula(body.replace('T','X'))(t),sum(t**k*z.numerator/z.denominator for k,z in enumerate(coeffs)))
            count+=1
        except Exception as err:report(f'TAY({f}:{n}:{p})',err)
    for f in ['SIN(X)','COS(X)','TAN(X)','SINH(X)','COSH(X)','TANH(X)','EXP(X)','W(X)','SI(X)','ASIN(X)','ASINH(X)','ATAN(X)','ATANH(X)','LI2(X)','LN(1+X)','LN(1-X)','SQRT(1+X)','(1+X)^(1/3)','EXP(SIN(X))','SIN(X)/(1+X)','LN(1+SIN(X))','ATAN(X*X)','SIN(X+X^2)','(1+X^2)^(-3)','(1-X)/(1+X+X^2)','(X^2+2*X+1)^2','COS(X)+SQRT(1+X)','INV(1-X)','SINH(X)/(1+X^2)','TAN(X+X^2)','EXP(X)*COS(X)','(1+X)/(1-X)^2']:
        for n in (1,3,5,6):
            try:
                _,body=jet(f,n)
                ref=mp.taylor(formula(f),0,n)
                for x in map(mp.mpf,('0.124','-0.242','1.03')):
                    near(formula(re.sub(r'\bT\b','X',body))(x),mp.polyval(ref[::-1],x))
                count+=1
            except Exception as err:report(f'TAY({f}:{n})',err)
    for f,n,point in [('COS(X)',6,'PI/4'),('SIN(X)',6,'PI/3'),('EXP(X)',6,'-1'),('LN(X)',6,'2'),('SQRT(X)',5,'4'),('1/X',7,'2'),('EXP(X^2)',4,'1'),('COS(X)+1/(1-X)',10,'0')]:
        try:
            shift,body=jet(f,n,point)
            p=formula(point)(mp.mpf(0))
            ref=mp.taylor(formula(f),p,n)
            for x in map(mp.mpf,('0.124','-0.242','1.03')):
                near(formula(shift)(x+p),x)
                near(formula(re.sub(r'\bT\b','X',body))(x),mp.polyval(ref[::-1],x))
            count+=1
        except Exception as err:report(f'TAY({f}:{n}:{point})',err)
    print(count,'Taylor polynomials checked against independent coefficients and evaluations')

def integer_jets():
    total=0
    for f,n,ref in [('SIN(X)',31,lambda k:Q(0) if not k%2 else Q((-1)**(k//2),factorial(k))),
                    ('EXP(X)',32,lambda k:Q(1,factorial(k))),
                    ('ATAN(X)',31,lambda k:Q(0) if not k%2 else Q((-1)**(k//2),k)),
                    ('LI2(X)',32,lambda k:Q(1,k*k) if k else Q(0)),
                    ('LN(1-X)',32,lambda k:Q(-1,k) if k else Q(0)),
                    ('1/(1+X^2)',32,lambda k:Q((-1)**(k//2)) if not k%2 else Q(0)),
                    ('(1-X)^(-3)',30,lambda k:Q(comb(k+2,2))),
                    ('1/(1-X-X^2)',32,lambda k:Q(sum(comb(k-j,j) for j in range(k//2+1))))]:
        try:
            _,body=jet(f,n)
            # Parse every power exactly, with no floating comparison.
            co=[Q(0) for _ in range(n+1)]
            for sign,num,t,i,d in re.findall(r'([+-]?)(\d*)\*?(T?)(?:\^(\d+))?(?:/(\d+))?',body):
                if not t and not num and not sign:continue
                co[int(i) if i else int(bool(t))]+=Q(int(num or 1)*(-1 if sign=='-' else 1),int(d or 1))
            assert co==[ref(k) for k in range(n+1)],(f,body,co[:5])
            total+=len(co)
        except Exception as err:report(f'TAY({f}:{n})',err)
    for n in range(1,33):
        for f,y in [(f'X^{n}',factorial(n)),('1/(1-X)',factorial(n)),('1/(1+X^2)',0 if n%2 else (-1)**(n//2)*factorial(n)),('LN(1-X)',-factorial(n-1)),('1/(1-2*X)',(2**n)*factorial(n)),('1/X',Q((-1)**n*factorial(n),11**(n+1))),('LI2(X)',Q(factorial(n),n*n))]:
            s=f'DIFF({f}:{n}:{11 if f=="1/X" else 0})'
            try:
                assert Q(result(s))==y,(s,y,result(s))
                total+=1
            except Exception as err:report(s,err)
    print(total,'exact high-order coefficients and point derivatives')

def guards():
    invalid=['DIFF(X:-1)','TAY(X:33)','DIFF(X:4/3)','DIFF(X:X:Y:3)','TAY(X:2:X)','DIFF(X:2:INF)','SUB(X:1:2)','SUB(X)','DIFF(X:2:0:Y)','TAY(X:Y)','APART(X:1:INF)']
    for s in invalid:assert run(s)[0].startswith('!'),(s,run(s))
    for s in ('DIFF(ABS(X):1:0)','DIFF(SIGN(X):3:0)'):
        assert run(s)==['UNDEFINED IN REALS'],(s,run(s))
    undef=['DIFF(1/X:3:0)','TAY(1/(X-1):5:1)','SUB((X^2-1)/(X-1):1)','SUB(X^(-1/2):-1)','TAY(SQRT(X):0)','TAY(X^(5/2):2)','TAY(ASIN(X):2:1)','SUB(1/X:0)','TAY(TAN(X):2:PI/2)','DIFF(LN(X):1:-1)']
    for s in undef:assert run(s)[0] in ('UNDEFINED','CHECK REGULAR POINT'),(s,run(s))
    for bank,s in [('OPERATORS','DIFF(X^7:3)'),('HDCALC','DIFF(SIN(X):2)'),('HDVIEW','SUB(X:1)'),('FORMAL','TAY(1/(1-X):6)'),('WIDEQ','DIFF(X^9:9:0)'),('WIDEQ','TAY(1/X:9:11)')]:check_bank(bank,s)
    print(len(invalid)+len(undef),'syntax/regularity checks and 18 damaged module trials')
if __name__=='__main__':
    symbolic()
    substitutions()
    numeric_jets()
    integer_jets()
    guards()
    assert not problems,problems[:2]
