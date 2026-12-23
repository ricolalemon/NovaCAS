"""Independent checks on the displayed results of the Z80 integration engine."""
import re
from itertools import product

import mpmath as mp
import sympy as sp

from machine import run
from nova9_ui import Calc, command, path
from symbolic96 import compile_math, formula, output
from wave97 import replay


CASES = """
INT(2*X*(1-EXP(-X^2))*EXP(EXP(X^2)))
INT(2*X*(1-2*EXP(-X^2))*EXP(EXP(X^2)))
INT(EXP(EXP(X))*(EXP(2*X)+(X-1)*EXP(X)-1)/(X+EXP(X))^2)
INT(((2*X^2+1)*LN(X)-1)*EXP(X^2)/LN(X)^2)
INT((1-A*COS(X))/(1-2*A*COS(X)+A^2):0:PI)
INT(LN(1-2*A*COS(X)+A^2):0:PI)
INT(SIN(A*LN(TAN(X)))^2/LN(TAN(X))^2/SIN(2*X):0:PI/2)
INT(COS(LN(TAN(X))^2+A*LN(TAN(X)))/SIN(2*X):0:PI/2)
INT(SIN(LN(TAN(X))^3+A*LN(TAN(X)))/SIN(2*X)^B:0:PI/2)
INT(SIN(LN(TAN(X))^2)/ABS(LN(TAN(X)))^A/SIN(2*X):0:PI/2)
INT(SIN(LN(SIN(X)))/(1+TAN(X/2)^A):0:PI)
INT(SIN(LN(SIN(X)))*LN(1+COS(X)):0:PI)
INT(X^(A-1)*ABS(SIN(LN(X))):0:1)
INT(SIN(LN(ABS(SIN(LN(X))))):0:1)
INT(X^(A-1)*SIN(LN(ABS(SIN(LN(X))))):0:1)
""".strip().splitlines()
COND = 'CONDITIONAL CONVERGENCE'
DIV = 'INT=DIVERGES'
x = sp.Symbol('x', positive=True)
names = {'X': x, 'EXP': sp.exp, 'LN': sp.log, 'EI': sp.Ei, 'SIN': sp.sin, 'COS': sp.cos}


def exact(src, reverse=False):
    target = sp.sympify(src[4:-1], locals=names)
    result = sp.sympify(formula(src, 'I'), locals=names)
    assert sp.simplify(sp.diff(result, x)-target) == 0, (src, result)
    if reverse:
        derived = sp.sympify(formula('DER('+src+')', 'D'), locals=names)
        assert sp.simplify(derived-target) == 0, (src, derived)


def primitives():
    for src in CASES[:4]:
        exact(src, True)
    assert 'EI(' not in output(CASES[0]) and '-EI(' in output(CASES[1])
    assert 'WHERE X+EXP(X)<>0' in output(CASES[2])
    assert 'WHERE X>0WHERE LN(X)<>0' in output(CASES[3])
    assert output('SIMP(X^(A-1)/X^(A-1))') == 'Y=1WHERE X>0'
    # Vary U=x^j, D=ln(x), G=x^n and the multiplicity of the pole.
    count = 0
    for j,n,s in product((1,2,3),(1,2),(1,2)):
        src = f'INT(X^{j-1}*(({n}*X^{n}+{j})*LN(X)-{s})*EXP(X^{n})/LN(X)^{s+1})'
        exact(src)
        count += 1
    for n,c in product((2,3,4),(1,2,3)):
        src = f'INT({n}*X^{n-1}*(1-{c}*EXP(-X^{n}))*EXP(EXP(X^{n})))'
        exact(src)
        count += 1
    for src in ['INT(EXP(X^2)*(2*X^2*LN(X)-1)/X/LN(X)^2)',
                'INT((EXP(2*X)+2-EXP(-2*X))*EXP(2*EXP(X)))',
                'INT((EXP(2*X)-EXP(-X))*EXP(2*EXP(X)))']:
        exact(src)
        count += 1
    for src in ['INT((1-EXP(-LN(X)))*EXP(EXP(LN(X)))/X)',
                'INT((1-1/X)*EXP(X)/X)',
                'INT((1-1/SIN(X))*COS(X)*EXP(SIN(X))/SIN(X))',
                'INT(EXP(2*X)*(3/X+1/X^2+X^2))',
                'INT(EXP(X)*((X^2+2*X+1)*LN(X)-X-1/X)/LN(X)^2)',
                'INT(EXP(X)*((X^2+3*X+1)*LN(X)-X-1)/LN(X)^2)']:
        exact(src)
        count += 1
    assert output('INT((1-EXP(-LN(X)))*EXP(EXP(LN(X)))/X)').endswith('WHERE X>0')
    assert output('INT((1-1/X)*EXP(X)/X)').endswith('WHERE X<>0')
    # The same denominator alone does not certify a primitive.
    miss = output(CASES[3].replace('LN(X)-1','LN(X)-2'))
    assert 'I=X*EXP(X^2)/LN(X)' not in miss and 'NO ELEMENTARY' not in miss
    print('Exact derivatives', count+4, 'on-device reverse checks', 4, flush=True)


def substitute(index, symbol, value):
    return re.sub(r'(?<![A-Z])'+symbol+r'(?![A-Z])', '('+str(value)+')', CASES[index-1])


def branches():
    assert output(CASES[8]) == 'INT=0 IF B<=1ABSOLUTE IF B<1CONDITIONAL IF B=1DIVERGES IF B>1'
    assert output(CASES[9]).endswith(
        'IF -1<Z<1 AND Z<>0INT=PI/4 IF Z=0ABSOLUTE IF -1<Z<0'
        'CONDITIONAL IF 0<=Z<1DIVERGES IF Z<=-1 OR Z>=1Z=(-A+1)/2')
    for index in (13,15):
        assert output(CASES[index-1]).endswith('IF A>0DIVERGES OTHERWISE')
    for a,y in [(-1,'PI/2'),(1,'PI/2'),('1/2','PI'),(2,'0')]:
        assert output(substitute(5,'A',a)) == 'INT='+y
    for a in (-1,1):
        assert output(substitute(6,'A',a)) == 'INT=0'
    assert output(substitute(7,'A',0)) == 'INT=0'
    for n in (3,5,7):
        for b,y in [(0,'INT=0'),(1,'INT=0'+COND),(2,DIV)]:
            src = substitute(9,'B',b).replace('^3',f'^{n}')
            assert output(src) == y, (src, output(src))
    for a in [-2,-1,3,4]:
        assert output(substitute(10,'A',a)) == DIV
    assert output(substitute(10,'A',1)) == 'INT=PI/4'+COND
    assert output(substitute(10,'A',2)) == 'INT=SQRT(2)*SQRT(PI)/2'
    for a in (-1,0,2):
        assert output(substitute(11,'A',a)) == output(CASES[10])
    for i in (13,15):
        for a in (-1,0):
            assert output(substitute(i,'A',a)) == DIV
    assert output('INT((1-2*COS(X))/(1+COS(X)):0:PI)') == DIV
    assert output('INT(LN(1+COS(X)):0:PI)') == 'INT=PI*LN(1/2)'
    # Avoid transferring a full-interval identity to a different arc,
    # or projecting away an extra domain restriction.
    for src in [CASES[8].replace('PI/2','PI'), CASES[9].replace('PI/2','PI/3'),
                CASES[12].replace(':0:', '*(X-1/2)/(X-1/2):0:'),
                CASES[10].replace('1+TAN','1-TAN')]:
        assert output(src) in ('NO ANTIDERIVATIVE','CHECK INTERVAL','INT=CHECK INTERVAL'), (src,output(src))
    print('Parameter boundaries, independent convergence and interval exclusions passed', flush=True)


def value(src, **params):
    text = formula(src, 'INT')
    if 'Z=' in text:
        text, definition = text.rsplit('Z=', 1)
        params['Z'] = compile_math(definition, **params)(0)
    text = re.split('IF |CONDITIONAL|ABSOLUTE', text)[0].strip()
    return compile_math(text, **params)(0)


def quadrature():
    p,i,exp,cos,sin,log = mp.pi,mp.j,mp.exp,mp.cos,mp.sin,mp.log
    errors = []

    def check(src, ref, **params):
        actual = value(src, **params)
        err = abs(actual-ref)
        assert err < mp.mpf('1e-26'), (src, params, actual, ref, err)
        errors.append(err)

    for a in map(mp.mpf, ('-.6','1','-1','2')):
        def den(t):
            if a < 0:
                return (1+a)**2-4*a*cos(t/2)**2
            return (1-a)**2+4*a*sin(t/2)**2
        check(CASES[4],mp.quad(lambda t: mp.mpf('.5')+(1-a*a)/(2*den(t)),[0,p/2,p]), A=a)
        check(CASES[5],mp.quad(lambda t: log(den(t)),[0,p/2,p]), A=a)
    check('INT((4+COS(2*X))/(5+3*COS(2*X)):0:PI/2)',
          mp.quad(lambda t:(4+cos(2*t))/(5+3*cos(2*t)),[0,p/2]))
    for a in (-2,1):
        check(CASES[6],mp.quad(lambda t:(sin(a*t)/t)**2,[0,p])+1/(2*p)
              -mp.quadosc(lambda t:cos(2*a*t)/(2*t*t),[p,mp.inf],omega=2*abs(a)),A=a)
        # Complete the square, rotate the line and integrate the Gaussian.
        ref = mp.re(exp(i*(p-a*a)/4)*mp.quad(lambda t:exp(-t*t),[0,mp.inf]))
        check(CASES[7],ref,A=a)
        check(CASES[7].replace(':0:PI/2',':PI/2:0'),-ref,A=a)
        check(CASES[7].replace('SIN(2*X)','SIN(X)/COS(X)'),2*ref,A=a)
    check('INT(SIN(A*LN(TAN(X)))*SIN(B*LN(TAN(X)))/LN(TAN(X))^2/SIN(2*X):0:PI/2)',-p/2,A=-1,B=2)
    for a in map(mp.mpf,('-.5','1','2.5')):
        z = (1-a)/2
        ref = mp.quadosc(lambda t:sin(t)*t**(z-1)/2,[p,mp.inf],omega=1)
        ref += mp.quad(lambda t:2*t**(4*z-1)*sin(t**4),[0,p**mp.mpf('.25')])
        if a == 1:
            check(substitute(10,'A',1),ref)
        else:
            check(CASES[9],ref,A=a)
    for a in (mp.mpf('-2.5'),0,4):
        check(CASES[10],mp.quad(lambda t:sin(log(sin(t)))/(1+mp.tan(t/2)**a),[0,p/2,p]),A=a)
    check(CASES[11],mp.quad(lambda t:sin(log(sin(t)))*log(2*cos(t/2)**2),[0,p/2,p]))
    check('INT(COS(2*LN(SIN(X))+3)*LN(1-COS(X)):0:PI)',
          mp.quad(lambda t:cos(2*log(sin(t))+3)*log(2*sin(t/2)**2),[0,p/2,p]))
    # Integrate on one period without calling any gamma or beta functions.
    def period(a,w,d=1):
        return mp.quad(lambda t:exp(-a*t)*w(sin(d*t)),[0,p/(2*d),p/d])/(1-exp(-p*a/d))
    for a in [1,mp.mpf(1)/3,2,4]:
        check(CASES[12],period(a,lambda s:s),A=a)
        ref = period(a,lambda s:sin(log(s)))
        check(CASES[14],ref,A=a)
        if a == 1:
            check(CASES[13],ref)
    check('INT(X^2*ABS(SIN(2*LN(X)))^3:0:1)',period(3,lambda s:s**3,2))
    check('INT(X^2*ABS(SIN(LN(X)))^2*COS(3*LN(ABS(SIN(LN(X))))):0:1)',
          period(3,lambda s:s**2*cos(3*log(s))))
    print('Numerical checks',len(errors),'max absolute error',mp.nstr(max(errors),6),flush=True)


def keypad():
    replay([dict(src=s,rows=run(s)) for s in CASES])
    for index in (7,10,12,13,14,15):
        c = Calc()
        src = CASES[index-1]
        command(c,src)
        path(c,'ans','6')
        assert (c.expr == src) == (index not in (7,14)), index
    print('Keypad replays',len(CASES),'Ans checks',6)


if __name__ == '__main__':
    primitives()
    branches()
    with mp.workdps(46):
        quadrature()
    keypad()
